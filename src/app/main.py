from __future__ import annotations

import json
import os
import argparse
from pathlib import Path

from dotenv import load_dotenv

from src.app.frontend import PipelineStage, run_pipeline


class _TerminalAudioUpload:
    def __init__(self, audio_path: Path) -> None:
        self.name = audio_path.name
        self._content = audio_path.read_bytes()

    def getvalue(self) -> bytes:
        return self._content


def _print_stage(stage: PipelineStage) -> None:
    print(
        f"\n=== {stage.name} "
        f"({stage.elapsed_ms:.1f} ms processing, "
        f"{stage.api_elapsed_ms:.1f} ms Gemini API, "
        f"{stage.attempts} attempt(s)) ==="
    )
    print(json.dumps(stage.result, indent=2, ensure_ascii=False))


def _print_retry(
    stage_name: str,
    attempt: int,
    maximum_attempts: int,
    error: str,
) -> None:
    print(
        f"[retry] {stage_name}: temporary model error on attempt "
        f"{attempt - 1}/{maximum_attempts}; "
        f"retrying attempt {attempt}/{maximum_attempts}"
    )
    print(f"[retry] Error: {error}")


def _write_status(status_file: Path, event: dict[str, object]) -> None:
    with status_file.open("a", encoding="utf-8") as output:
        output.write(json.dumps(event, ensure_ascii=False) + "\n")
        output.flush()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio-path")
    parser.add_argument("--status-file")
    arguments = parser.parse_args()

    load_dotenv()
    audio_path_value = arguments.audio_path or os.getenv(
        "TEST_AUDIO_FILE_PATH"
    )
    if not audio_path_value:
        raise RuntimeError("TEST_AUDIO_FILE_PATH is not configured")

    audio_path = Path(audio_path_value)
    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {audio_path}")

    status_file = (
        Path(arguments.status_file)
        if arguments.status_file
        else None
    )
    if status_file:
        status_file.parent.mkdir(parents=True, exist_ok=True)
        status_file.write_text("", encoding="utf-8")

    def write_stage(stage: PipelineStage) -> None:
        _print_stage(stage)
        if status_file:
            _write_status(
                status_file,
                {
                    "event": "stage",
                    "name": stage.name,
                    "elapsed_ms": stage.elapsed_ms,
                    "api_elapsed_ms": stage.api_elapsed_ms,
                    "attempts": stage.attempts,
                    "result": stage.result,
                },
            )

    def write_retry(
        stage_name: str,
        attempt: int,
        maximum_attempts: int,
        error: str,
    ) -> None:
        _print_retry(stage_name, attempt, maximum_attempts, error)
        if status_file:
            _write_status(
                status_file,
                {
                    "event": "retry",
                    "name": stage_name,
                    "attempt": attempt,
                    "maximum_attempts": maximum_attempts,
                    "error": error,
                },
            )

    def write_stage_start(stage_name: str) -> None:
        if status_file:
            _write_status(
                status_file,
                {
                    "event": "stage_start",
                    "name": stage_name,
                },
            )

    print(f"Running complete pipeline for: {audio_path.name}")
    try:
        run_pipeline(
            _TerminalAudioUpload(audio_path),
            stage_callback=write_stage,
            stage_start_callback=write_stage_start,
            retry_callback=write_retry,
        )
    except Exception as error:
        print(f"\n=== Pipeline failed after retries ===\n{error}")
        if status_file:
            _write_status(
                status_file,
                {
                    "event": "error",
                    "error": str(error),
                },
            )
        raise SystemExit(1) from error

    if status_file:
        _write_status(status_file, {"event": "done"})
    print("\n=== Pipeline complete ===")


if __name__ == "__main__":
    main()
