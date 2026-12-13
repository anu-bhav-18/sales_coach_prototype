# Sales Coach AI Pipeline

Sales Coach is a Python project that analyzes a sales call recording with
Google Gemini and produces structured sales coaching insights.

The project has two interfaces:

- A Streamlit web interface for selecting an audio file from the device.
- A terminal interface for running the pipeline with an audio path from
  `.env`.

## Pipeline

The pipeline runs these stages in order:

1. **Audio analysis** - Transcribes and analyzes the call recording.
2. **Business goal** - Evaluates the conversation against sales goals.
3. **Conversational summary** - Extracts questions, products, stock,
   pricing, objections, commitments, and follow-up details.
4. **Gap performance** - Identifies goal gaps and improvement areas.
5. **AI recommendation** - Produces strengths, coaching recommendations,
   and a next-visit action plan.
6. **Supervisor agent** - Produces supervisor-level performance reporting.

Each stage displays or prints:

- The complete stage response
- Processing duration in milliseconds
- Gemini API call duration
- Number of API attempts
- Retry details when a temporary model error occurs

## Requirements

- Windows 10/11 or another supported Python environment
- Python 3.10 or newer
- A Google Gemini API key
- An internet connection
- An audio file in one of these formats:
  - `.m4a`
  - `.mp3`
  - `.wav`
  - `.ogg`
  - `.aac`
  - `.flac`
  - `.webm`

## Installation

Open PowerShell in the project root and run:

```powershell
python -m pip install -r requirements.txt
```

The `requirements.txt` file includes the Python packages used by the project,
including Streamlit, Google Gen AI, python-dotenv, and Rich.

## Configure `.env`

Create a file named `.env` in the project root:

```env
GEMINI_API_KEY=your_google_gemini_api_key
GEMINI_MODEL_NAME=gemini-3.8-flash
TEST_AUDIO_FILE_PATH=C:\Users\Admin\PycharmProjects\sales_coach\test_data\Mock call recordings\Mock_Call_01.m4a
```

### Environment variables

| Variable | Required | Description |
| --- | --- | --- |
| `GEMINI_API_KEY` | Yes | Your Google Gemini API key. |
| `GEMINI_MODEL_NAME` | Yes | Gemini model identifier used by the project. |
| `TEST_AUDIO_FILE_PATH` | Terminal only | Full path to the audio file used by `main.py`. |

### Default model name

The recommended default model name is:

```text
gemini-3.8-flash
```

The model name must match a model available to your Gemini API account. If
Google changes model availability, update `GEMINI_MODEL_NAME` to a supported
model identifier.

### Add your API key

Replace:

```text
your_google_gemini_api_key
```

with your actual Gemini API key.

Do not commit `.env` to source control. It contains credentials.

### Audio path

For terminal use, `TEST_AUDIO_FILE_PATH` must be the full path to an existing
audio file. Example:

```env
TEST_AUDIO_FILE_PATH=C:\Users\Admin\PycharmProjects\sales_coach\test_data\Mock call recordings\Mock_Call_01.m4a
```

The path must use Windows backslashes when running on Windows.

## Run the Streamlit web interface

From the project root:

```powershell
python -m streamlit run src/app/frontend.py
```

Then open the URL shown by Streamlit, normally:

```text
http://localhost:8501
```

In the browser:

1. Select an audio file using **Select an audio file**.
2. Click **Run complete pipeline**.
3. Watch the current stage and retry status.
4. Completed sections appear while later stages continue processing.
5. After completion, review the formatted tabs and timing table.

The web interface does not use `TEST_AUDIO_FILE_PATH`. It uses the file selected
in the browser.

## Run from the terminal

From the project root:

```powershell
python -m src.app.main
```

The terminal interface reads `TEST_AUDIO_FILE_PATH` from `.env`.

As each stage completes, it prints:

- Stage name
- Processing time in milliseconds
- Gemini API call time
- Number of attempts
- Complete JSON response

The terminal also prints temporary model errors and retry attempts.

## Retry behavior

The project automatically retries temporary Gemini service errors, including:

- HTTP 429
- HTTP 500
- HTTP 502
- HTTP 503
- HTTP 504
- Model high-demand or temporarily unavailable messages

Each stage allows up to four attempts:

1. Initial attempt
2. Retry after 1 second
3. Retry after 2 seconds
4. Retry after 4 seconds

If all attempts fail, the pipeline stops and reports the final error.

## Timing meanings

### Processing delay

Processing delay is the complete duration of one pipeline section. It includes:

- Prompt creation
- JSON serialization
- Gemini API call
- Audio upload for the audio-analysis section
- JSON response parsing
- Failed API attempts
- Retry waiting time

It does not include:

- Earlier pipeline sections
- Streamlit result rendering
- The temporary file setup before the section starts

### Gemini API call delay

Gemini API call delay measures only the actual call to:

- `generate_text_audio()` for audio analysis
- `generate_text()` for the remaining stages

It includes all failed and successful API attempts for that stage.

Durations are shown in milliseconds and converted to seconds or minutes when
appropriate.

## Project structure

```text
sales_coach/
|-- .env
|-- README.md
|-- requirements.txt
|-- src/
|   `-- app/
|       |-- frontend.py
|       |-- main.py
|       |-- core/
|       |-- data/
|       |-- db/
|       |-- models/
|       |-- schemas/
|       |-- services/
|       `-- utils/
`-- test_data/
    `-- Mock call recordings/
```

## Troubleshooting

### `GEMINI_API_KEY` is missing

Check that `.env` exists in the project root and contains:

```env
GEMINI_API_KEY=your_google_gemini_api_key
```

### `GEMINI_MODEL_NAME` is missing

Add:

```env
GEMINI_MODEL_NAME=gemini-3.8-flash
```

### `TEST_AUDIO_FILE_PATH` is missing

For terminal use, add the full path to an existing audio file:

```env
TEST_AUDIO_FILE_PATH=C:\full\path\to\audio.m4a
```

### Model is unavailable or returns a 503 error

The project retries temporary 503 errors. If the model remains unavailable:

1. Check the model name in `.env`.
2. Confirm the model is available to your Gemini account.
3. Try again later.
4. Update `GEMINI_MODEL_NAME` to a supported model if required.

### The web page remains at one stage

Refresh the browser page and run the pipeline again. Also check the terminal
where Streamlit was started for Python errors.

### Import errors

Run:

```powershell
python -m pip install -r requirements.txt
```

Then run the command from the project root so `src.app` imports resolve
correctly.

## Security

- Never share your Gemini API key.
- Never commit `.env`.
- Rotate the key if it has been exposed.
- Keep uploaded audio files private.
