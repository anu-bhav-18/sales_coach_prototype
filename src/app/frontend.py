from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.app.schemas.model_schema import (
    ai_recommedation_schema,
    audio_file_anaylser_schema,
    business_goal_schema,
    conversation_details_schema,
    gap_and_evalution_schema,
    superviser_agent_schema,
)
from src.app.services.google_model import generate_text, generate_text_audio
from src.app.utils.utils2 import (
    build_prompt_ai_recommendation,
    build_prompt_audio_transcription,
    build_prompt_business_gola,
    build_prompt_conversional_summary,
    build_prompt_gaps_evalution,
    build_prompt_superviser_agent,
)


@dataclass
class PipelineStage:
    name: str
    elapsed_ms: float
    result: dict[str, Any]
    api_elapsed_ms: float = 0.0
    attempts: int = 1


@dataclass
class PipelineResult:
    stages: list[PipelineStage]

    def result_for(self, stage_name: str) -> dict[str, Any]:
        for stage in self.stages:
            if stage.name == stage_name:
                return stage.result
        raise KeyError(stage_name)


def _parse_json_response(response: str, stage_name: str) -> dict[str, Any]:
    try:
        parsed = json.loads(response)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{stage_name} returned invalid JSON: {exc}") from exc

    if not isinstance(parsed, dict):
        raise ValueError(f"{stage_name} returned a JSON value that is not an object")
    return parsed


class _TimedModelError(Exception):
    def __init__(self, error: Exception, elapsed_ms: float) -> None:
        super().__init__(str(error))
        self.error = error
        self.elapsed_ms = elapsed_ms


def _timed_model_call(call: Callable[[], str]) -> tuple[str, float]:
    started = time.perf_counter_ns()
    try:
        response = call()
    except Exception as error:
        elapsed_ms = (time.perf_counter_ns() - started) / 1_000_000
        raise _TimedModelError(error, elapsed_ms) from error
    elapsed_ms = (time.perf_counter_ns() - started) / 1_000_000
    return response, elapsed_ms


def _is_transient_model_error(error: Exception) -> bool:
    status_code = getattr(error, "status_code", None)
    error_code = getattr(error, "code", None)
    error_text = str(error).lower()
    transient_codes = {429, 500, 502, 503, 504}
    code_values = {status_code, error_code}

    if any(code in transient_codes for code in code_values):
        return True

    transient_text = (
        "service_unavailable",
        "high demand",
        "temporarily unavailable",
        "overloaded",
        "internalservererror",
        "error code: 503",
    )
    return any(text in error_text for text in transient_text)


def _run_timed_stage(
    name: str,
    operation: Callable[[], tuple[dict[str, Any], float]],
    progress_callback: Callable[[str, float], None] | None,
    retry_callback: Callable[[str, int, int, str], None] | None = None,
    max_attempts: int = 4,
) -> PipelineStage:
    started = time.perf_counter_ns()
    attempts = 1
    api_elapsed_ms = 0.0
    while True:
        try:
            result, attempt_api_elapsed_ms = operation()
            api_elapsed_ms += attempt_api_elapsed_ms
            break
        except _TimedModelError as timed_error:
            api_elapsed_ms += timed_error.elapsed_ms
            error = timed_error.error
            if (
                attempts >= max_attempts
                or not _is_transient_model_error(error)
            ):
                raise error

            retry_delay = 2 ** (attempts - 1)
            if retry_callback:
                retry_callback(
                    name,
                    attempts + 1,
                    max_attempts,
                    str(error),
                )
            time.sleep(retry_delay)
            attempts += 1
        except Exception:
            raise

    elapsed_ms = (time.perf_counter_ns() - started) / 1_000_000
    if progress_callback:
        progress_callback(name, elapsed_ms)
    return PipelineStage(
        name=name,
        elapsed_ms=elapsed_ms,
        result=result,
        api_elapsed_ms=api_elapsed_ms,
        attempts=attempts,
    )


def run_audio_file(
    audio_path: Path,
    progress_callback: Callable[[str, float], None] | None = None,
    retry_callback: Callable[[str, int, int, str], None] | None = None,
) -> PipelineStage:
    def operation() -> tuple[dict[str, Any], float]:
        response, api_elapsed_ms = _timed_model_call(
            lambda: generate_text_audio(
                build_prompt_audio_transcription(),
                str(audio_path),
                audio_file_anaylser_schema,
            )
        )
        return (
            _parse_json_response(response, "Audio analysis"),
            api_elapsed_ms,
        )

    return _run_timed_stage(
        "Audio analysis",
        operation,
        progress_callback,
        retry_callback,
    )


def run_business_goal(
    conversation: dict[str, Any],
    progress_callback: Callable[[str, float], None] | None = None,
    retry_callback: Callable[[str, int, int, str], None] | None = None,
) -> PipelineStage:
    def operation() -> tuple[dict[str, Any], float]:
        response, api_elapsed_ms = _timed_model_call(
            lambda: generate_text(
                build_prompt_business_gola(
                    json.dumps(conversation, ensure_ascii=False)
                ),
                business_goal_schema,
            )
        )
        return (
            _parse_json_response(response, "Business goal"),
            api_elapsed_ms,
        )

    return _run_timed_stage(
        "Business goal",
        operation,
        progress_callback,
        retry_callback,
    )


def run_conversational_summary(
    conversation: dict[str, Any],
    progress_callback: Callable[[str, float], None] | None = None,
    retry_callback: Callable[[str, int, int, str], None] | None = None,
) -> PipelineStage:
    def operation() -> tuple[dict[str, Any], float]:
        response, api_elapsed_ms = _timed_model_call(
            lambda: generate_text(
                build_prompt_conversional_summary(
                    json.dumps(conversation, ensure_ascii=False)
                ),
                conversation_details_schema,
            )
        )
        return (
            _parse_json_response(response, "Conversational summary"),
            api_elapsed_ms,
        )

    return _run_timed_stage(
        "Conversational summary",
        operation,
        progress_callback,
        retry_callback,
    )


def run_gaps_performance(
    conversation: dict[str, Any],
    goal_result: dict[str, Any],
    progress_callback: Callable[[str, float], None] | None = None,
    retry_callback: Callable[[str, int, int, str], None] | None = None,
) -> PipelineStage:
    def operation() -> tuple[dict[str, Any], float]:
        response, api_elapsed_ms = _timed_model_call(
            lambda: generate_text(
                build_prompt_gaps_evalution(
                    conversation=json.dumps(
                        conversation, ensure_ascii=False
                    ),
                    goal_result=json.dumps(
                        goal_result, ensure_ascii=False
                    ),
                ),
                gap_and_evalution_schema,
            )
        )
        return (
            _parse_json_response(response, "Gap performance"),
            api_elapsed_ms,
        )

    return _run_timed_stage(
        "Gap performance",
        operation,
        progress_callback,
        retry_callback,
    )


def run_ai_recommendation(
    conversation: dict[str, Any],
    goal_result: dict[str, Any],
    performance: dict[str, Any],
    progress_callback: Callable[[str, float], None] | None = None,
    retry_callback: Callable[[str, int, int, str], None] | None = None,
) -> PipelineStage:
    def operation() -> tuple[dict[str, Any], float]:
        response, api_elapsed_ms = _timed_model_call(
            lambda: generate_text(
                build_prompt_ai_recommendation(
                    conversation=json.dumps(
                        conversation, ensure_ascii=False
                    ),
                    goal_achive=json.dumps(
                        goal_result, ensure_ascii=False
                    ),
                    performance=json.dumps(
                        performance, ensure_ascii=False
                    ),
                ),
                ai_recommedation_schema,
            )
        )
        return (
            _parse_json_response(response, "AI recommendation"),
            api_elapsed_ms,
        )

    return _run_timed_stage(
        "AI recommendation",
        operation,
        progress_callback,
        retry_callback,
    )


def run_superviser_agent(
    conversation: dict[str, Any],
    goal_result: dict[str, Any],
    performance: dict[str, Any],
    recommendation: dict[str, Any],
    progress_callback: Callable[[str, float], None] | None = None,
    retry_callback: Callable[[str, int, int, str], None] | None = None,
) -> PipelineStage:
    def operation() -> tuple[dict[str, Any], float]:
        response, api_elapsed_ms = _timed_model_call(
            lambda: generate_text(
                build_prompt_superviser_agent(
                    conversation=json.dumps(
                        conversation, ensure_ascii=False
                    ),
                    goal_achive=json.dumps(
                        goal_result, ensure_ascii=False
                    ),
                    performance=json.dumps(
                        performance, ensure_ascii=False
                    ),
                    recommendation=json.dumps(
                        recommendation, ensure_ascii=False
                    ),
                ),
                superviser_agent_schema,
            )
        )
        return (
            _parse_json_response(response, "Supervisor agent"),
            api_elapsed_ms,
        )

    return _run_timed_stage(
        "Supervisor agent",
        operation,
        progress_callback,
        retry_callback,
    )


def run_pipeline(
    uploaded_audio: Any,
    progress_callback: Callable[[str, float], None] | None = None,
    stage_callback: Callable[[PipelineStage], None] | None = None,
    stage_start_callback: Callable[[str], None] | None = None,
    retry_callback: Callable[[str, int, int, str], None] | None = None,
) -> PipelineResult:
    with tempfile.TemporaryDirectory(prefix="sales_coach_") as temp_directory:
        audio_path = Path(temp_directory) / Path(uploaded_audio.name).name
        audio_path.write_bytes(uploaded_audio.getvalue())

        stages: list[PipelineStage] = []

        def add_stage(stage: PipelineStage) -> None:
            stages.append(stage)
            if stage_callback:
                stage_callback(stage)

        def start_stage(stage_name: str) -> None:
            if stage_start_callback:
                stage_start_callback(stage_name)

        start_stage("Audio analysis")
        add_stage(
            run_audio_file(
                audio_path,
                progress_callback,
                retry_callback,
            )
        )
        conversation = stages[-1].result

        start_stage("Business goal")
        add_stage(
            run_business_goal(
                conversation,
                progress_callback,
                retry_callback,
            )
        )
        goal_result = stages[-1].result

        start_stage("Conversational summary")
        add_stage(
            run_conversational_summary(
                conversation,
                progress_callback,
                retry_callback,
            )
        )

        start_stage("Gap performance")
        add_stage(
            run_gaps_performance(
                conversation,
                goal_result,
                progress_callback,
                retry_callback,
            )
        )
        performance = stages[-1].result

        start_stage("AI recommendation")
        add_stage(
            run_ai_recommendation(
                conversation,
                goal_result,
                performance,
                progress_callback,
                retry_callback,
            )
        )
        recommendation = stages[-1].result

        start_stage("Supervisor agent")
        add_stage(
            run_superviser_agent(
                conversation,
                goal_result,
                performance,
                recommendation,
                progress_callback,
                retry_callback,
            )
        )

    return PipelineResult(stages=stages)


def _stage_header(stage: PipelineStage) -> None:
    st.markdown(f"### {stage.name}")
    processing, api_call, attempts = st.columns(3)
    processing.metric(
        "Processing delay",
        _format_duration(stage.elapsed_ms),
        help=f"{stage.elapsed_ms:.1f} ms",
    )
    api_call.metric(
        "Gemini API call delay",
        _format_duration(stage.api_elapsed_ms),
        help=f"{stage.api_elapsed_ms:.1f} ms",
    )
    attempts.metric("API attempts", stage.attempts)


def _format_duration(elapsed_ms: float) -> str:
    if elapsed_ms < 1_000:
        return f"{elapsed_ms:.1f} ms"

    elapsed_seconds = elapsed_ms / 1_000
    if elapsed_seconds < 60:
        return f"{elapsed_seconds:.2f} sec ({elapsed_ms:.1f} ms)"

    elapsed_minutes = elapsed_seconds / 60
    remaining_seconds = elapsed_seconds % 60
    return (
        f"{elapsed_minutes:.2f} min "
        f"({remaining_seconds:.2f} sec / {elapsed_ms:.1f} ms)"
    )


def _render_evidence(evidence: list[dict[str, Any]]) -> None:
    if not evidence:
        st.caption("No evidence provided.")
        return
    for item in evidence:
        timestamp = item.get("timestamp", "")
        speaker = item.get("speaker_name", "")
        text = item.get("text") or item.get("description", "")
        st.markdown(f"**{timestamp}** · {speaker}")
        st.write(text)


def _render_audio(stage: PipelineStage) -> None:
    _stage_header(stage)
    result = stage.result
    st.markdown("#### Transcript summary")
    st.write(result.get("summary", ""))

    segments = result.get("segments", [])
    if segments:
        st.markdown("#### Transcript segments")
        st.dataframe(
            segments,
            column_order=[
                "timestamp",
                "speaker",
                "content",
                "emotion",
                "language",
                "translation",
            ],
            hide_index=True,
            use_container_width=True,
        )


def _render_business_goal(stage: PipelineStage) -> None:
    _stage_header(stage)
    activities = stage.result.get("activities", [])
    if not activities:
        st.caption("No activities returned.")
        return

    for activity in activities:
        with st.container(border=True):
            st.markdown(f"#### {activity.get('activity', 'Activity')}")
            left, middle, right = st.columns(3)
            left.write(f"**Status:** {activity.get('status', '')}")
            middle.write(
                f"**Discussed:** {'Yes' if activity.get('isDiscussed') else 'No'}"
            )
            right.metric("Score", f"{activity.get('score', 0):g}")
            st.write(activity.get("evaluation", ""))
            evidence = activity.get("evidence", [])
            if evidence:
                st.markdown("**Evidence**")
                _render_evidence(evidence)


def _render_conversational_summary(stage: PipelineStage) -> None:
    _stage_header(stage)
    result = stage.result
    section_specs = [
        ("Questions & responses", "questions_and_response"),
        ("Products & brands", "product_and_brand_ref"),
        ("Competitors", "competitor_mentions"),
        ("Stock", "stock_information"),
        ("Price & schemes", "price_and_scheme_dis"),
        ("Objections", "retailer_objections"),
        ("Commitments", "commitments"),
        ("Follow-up", "follow_up"),
    ]
    tabs = st.tabs([label for label, _ in section_specs])
    for tab, (_, key) in zip(tabs, section_specs):
        with tab:
            rows = result.get(key, [])
            if rows:
                st.dataframe(
                    rows, hide_index=True, use_container_width=True
                )
            else:
                st.caption("No records found.")


def _render_gap_performance(stage: PipelineStage) -> None:
    _stage_header(stage)
    result = stage.result
    st.markdown("#### Overall assessment")
    st.write(result.get("overall_assessment", ""))

    evaluations = result.get("goal_evaluations", [])
    if evaluations:
        st.markdown("#### Goal evaluations")
        for evaluation in evaluations:
            with st.container(border=True):
                st.markdown(
                    f"##### {evaluation.get('goal_name', 'Goal')} "
                    f"({evaluation.get('goal_id', '')})"
                )
                left, middle, right = st.columns(3)
                left.write(f"**Status:** {evaluation.get('status', '')}")
                middle.write(
                    f"**Applicable:** "
                    f"{'Yes' if evaluation.get('is_applicable') else 'No'}"
                )
                right.metric("Score", f"{evaluation.get('score', 0):g}")
                st.write(evaluation.get("achievement_summary", ""))
                missing = evaluation.get("missing_information", [])
                if missing:
                    st.markdown("**Missing information**")
                    st.write(", ".join(missing))
                st.markdown("**Improvement required**")
                st.write(evaluation.get("improvement_required", ""))
                evidence = evaluation.get("evidence", [])
                if evidence:
                    st.markdown("**Evidence**")
                    _render_evidence(evidence)

    gaps = result.get("high_priority_gaps", [])
    if gaps:
        st.markdown("#### High-priority gaps")
        st.dataframe(
            gaps,
            column_order=[
                "priority",
                "goal_id",
                "gap",
                "business_impact",
            ],
            hide_index=True,
            use_container_width=True,
        )


def _render_ai_recommendation(stage: PipelineStage) -> None:
    _stage_header(stage)
    result = stage.result
    st.markdown("#### Coaching summary")
    st.write(result.get("coaching_summary", ""))

    strengths = result.get("strengths", [])
    if strengths:
        st.markdown("#### Strengths")
        for strength in strengths:
            with st.container(border=True):
                st.markdown(f"**{strength.get('strength', '')}**")
                st.write(strength.get("explanation", ""))
                _render_evidence(strength.get("evidence", []))

    improvement_areas = result.get("improvement_areas", [])
    if improvement_areas:
        st.markdown("#### Improvement areas")
        for area in improvement_areas:
            with st.container(border=True):
                st.markdown(
                    f"**{area.get('area', 'Improvement area')}** "
                    f"· {area.get('priority', '')}"
                )
                st.write(area.get("identified_weakness", ""))
                st.markdown("**Why it matters**")
                st.write(area.get("why_it_matters", ""))
                st.markdown("**Recommendation**")
                st.write(area.get("recommendation", ""))
                st.markdown("**Suggested question**")
                st.write(area.get("suggested_question", ""))
                st.markdown("**Expected outcome**")
                st.write(area.get("expected_outcome", ""))
                _render_evidence(area.get("evidence", []))

    action_plan = result.get("next_visit_action_plan", [])
    if action_plan:
        st.markdown("#### Next visit action plan")
        st.dataframe(
            action_plan,
            column_order=[
                "priority",
                "action",
                "related_goal_id",
                "success_criteria",
            ],
            hide_index=True,
            use_container_width=True,
        )


def _render_supervisor(stage: PipelineStage) -> None:
    _stage_header(stage)
    result = stage.result
    overview = result.get("performance_overview", {})

    st.markdown("#### Performance overview")
    left, middle, right = st.columns(3)
    left.write(f"**Period:** {result.get('analysis_period', '')}")
    middle.write(
        f"**Data sufficiency:** {result.get('data_sufficiency', '')}"
    )
    right.write(f"**Trend:** {overview.get('performance_trend', '')}")
    st.write(overview.get("overall_summary", ""))
    st.write(overview.get("trend_explanation", ""))
    st.caption(
        f"Strongest: {overview.get('strongest_area', '')} · "
        f"Weakest: {overview.get('weakest_area', '')}"
    )

    table_specs = [
        ("Follow-up tracking", "follow_up_tracking"),
        ("Recurring performance gaps", "recurring_performance_gaps"),
        ("Performance trends", "performance_trends"),
        ("Supervisor alerts", "supervisor_alerts"),
        ("Supervisor recommendations", "supervisor_recommendations"),
    ]
    tabs = st.tabs([label for label, _ in table_specs])
    for tab, (_, key) in zip(tabs, table_specs):
        with tab:
            rows = result.get(key, [])
            if rows:
                st.dataframe(
                    rows, hide_index=True, use_container_width=True
                )
            else:
                st.caption("No records found.")


def _render_raw_json(result: PipelineResult) -> None:
    for stage in result.stages:
        with st.expander(f"{stage.name} raw JSON"):
            st.json(stage.result)


def _render_results(result: PipelineResult) -> None:
    st.markdown("## Pipeline results")
    timings = [
        {
            "Stage": stage.name,
            "Processing delay": _format_duration(stage.elapsed_ms),
            "Processing delay (ms)": round(stage.elapsed_ms, 1),
            "Gemini API call delay": _format_duration(
                stage.api_elapsed_ms
            ),
            "Gemini API call delay (ms)": round(
                stage.api_elapsed_ms, 1
            ),
            "API attempts": stage.attempts,
        }
        for stage in result.stages
    ]
    st.dataframe(timings, hide_index=True, use_container_width=True)

    tab_names = [
        "Audio",
        "Business goal",
        "Conversation",
        "Gap performance",
        "AI recommendation",
        "Supervisor",
    ]
    tabs = st.tabs(tab_names)
    renderers = [
        _render_audio,
        _render_business_goal,
        _render_conversational_summary,
        _render_gap_performance,
        _render_ai_recommendation,
        _render_supervisor,
    ]
    for tab, renderer, stage in zip(tabs, renderers, result.stages):
        with tab:
            renderer(stage)

    _render_raw_json(result)


def _renderer_for_stage(stage: PipelineStage) -> Callable[[PipelineStage], None]:
    renderers = {
        "Audio analysis": _render_audio,
        "Business goal": _render_business_goal,
        "Conversational summary": _render_conversational_summary,
        "Gap performance": _render_gap_performance,
        "AI recommendation": _render_ai_recommendation,
        "Supervisor agent": _render_supervisor,
    }
    return renderers[stage.name]


@st.fragment(run_every=0.5)
def _render_live_pipeline() -> None:
    pipeline_state = st.session_state.get("pipeline_state")
    if pipeline_state is None:
        return
    if "status_file" not in pipeline_state:
        st.session_state.pop("pipeline_state", None)
        st.rerun()
        return

    status_file = pipeline_state["status_file"]
    if status_file.exists():
        status_text = status_file.read_text(encoding="utf-8")
        lines = status_text.splitlines()
        if status_text and not status_text.endswith("\n"):
            lines = lines[:-1]
        for line in lines[pipeline_state["status_line_count"] :]:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue

            event_type = event.get("event")
            if event_type == "stage":
                pipeline_state["stages"].append(
                    PipelineStage(
                        name=event["name"],
                        elapsed_ms=float(event["elapsed_ms"]),
                        result=event["result"],
                        api_elapsed_ms=float(event["api_elapsed_ms"]),
                        attempts=int(event["attempts"]),
                    )
                )
                pipeline_state["progress"] = (
                    f"{event['name']} complete · "
                    f"{float(event['elapsed_ms']):.1f} ms"
                )
            elif event_type == "retry":
                pipeline_state["progress"] = (
                    f"{event['name']} temporary model error; "
                    f"retrying attempt {event['attempt']}/"
                    f"{event['maximum_attempts']}"
                )
            elif event_type == "stage_start":
                pipeline_state["current_stage"] = event["name"]
                pipeline_state["progress"] = (
                    f"Processing {event['name']}..."
                )
            elif event_type == "done":
                pipeline_state["done"] = True
                pipeline_state["progress"] = "Pipeline complete"
            elif event_type == "error":
                pipeline_state["done"] = True
                pipeline_state["error"] = event["error"]
                pipeline_state["progress"] = "Pipeline failed"

        pipeline_state["status_line_count"] = len(lines)

    process = pipeline_state["process"]
    if process.poll() is not None and not pipeline_state["done"]:
        if pipeline_state["error"] is None:
            log_file = pipeline_state["log_file"]
            log_output = (
                log_file.read_text(
                    encoding="utf-8",
                    errors="replace",
                )
                if log_file.exists()
                else ""
            )
            pipeline_state["error"] = (
                log_output.strip() or "Pipeline process exited unexpectedly"
            )
        pipeline_state["done"] = True
        pipeline_state["progress"] = "Pipeline failed"

    if pipeline_state["error"] is not None:
        if not pipeline_state["rerun_after_done"]:
            pipeline_state["rerun_after_done"] = True
            st.rerun()
        st.error(f"Pipeline failed: {pipeline_state['error']}")
        return

    if pipeline_state["done"]:
        if not pipeline_state["rerun_after_done"]:
            pipeline_state["rerun_after_done"] = True
            st.rerun()
        result = PipelineResult(stages=pipeline_state["stages"])
        st.session_state["pipeline_result"] = result
        _render_results(result)
        return

    st.markdown("## Live pipeline results")
    st.caption(
        "Completed sections appear here while the remaining stages "
        "process in the background."
    )
    st.progress(
        len(pipeline_state["stages"]) / 6,
        text=pipeline_state["progress"],
    )
    if pipeline_state["current_stage"]:
        st.info(
            f"Currently processing: "
            f"{pipeline_state['current_stage']}"
        )

    for stage in pipeline_state["stages"]:
        with st.container(border=True):
            _renderer_for_stage(stage)(stage)


def main() -> None:
    st.set_page_config(
        page_title="Sales Coach Pipeline",
        page_icon="🎧",
        layout="wide",
    )
    st.title("Sales Coach AI Pipeline")
    st.write(
        "Upload a call recording to run audio analysis, business goal "
        "evaluation, conversation intelligence, gap analysis, coaching "
        "recommendations, and supervisor reporting."
    )

    uploaded_audio = st.file_uploader(
        "Select an audio file",
        type=["m4a", "mp3", "wav", "ogg", "aac", "flac", "webm"],
        help="The selected file is uploaded to the configured Gemini model.",
    )

    pipeline_state = st.session_state.get("pipeline_state")
    pipeline_running = (
        pipeline_state is not None and not pipeline_state["done"]
    )
    run_button = st.button(
        "Run complete pipeline",
        type="primary",
        disabled=uploaded_audio is None or pipeline_running,
        use_container_width=True,
    )

    if run_button:
        uploaded_name = uploaded_audio.name
        uploaded_bytes = uploaded_audio.getvalue()
        work_directory = tempfile.TemporaryDirectory(
            prefix="sales_coach_web_"
        )
        work_path = Path(work_directory.name)
        audio_path = work_path / Path(uploaded_name).name
        audio_path.write_bytes(uploaded_bytes)
        status_file = work_path / "status.jsonl"
        log_file = work_path / "process.log"
        status_file.write_text("", encoding="utf-8")

        with log_file.open("wb") as log_output:
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "src.app.main",
                    "--audio-path",
                    str(audio_path),
                    "--status-file",
                    str(status_file),
                ],
                cwd=str(PROJECT_ROOT),
                stdout=log_output,
                stderr=subprocess.STDOUT,
            )

        st.session_state["pipeline_state"] = {
            "process": process,
            "status_file": status_file,
            "log_file": log_file,
            "work_directory": work_directory,
            "status_line_count": 0,
            "stages": [],
            "current_stage": "Audio analysis",
            "progress": "Processing Audio analysis...",
            "done": False,
            "error": None,
            "result": None,
            "rerun_after_done": False,
        }
        st.session_state.pop("pipeline_result", None)

    if "pipeline_state" in st.session_state:
        _render_live_pipeline()
    elif "pipeline_result" in st.session_state:
        _render_results(st.session_state["pipeline_result"])


if __name__ == "__main__":
    main()
