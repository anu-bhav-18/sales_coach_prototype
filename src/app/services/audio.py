import os
from dotenv import load_dotenv
from src.app.services.google_model import generate_text_audio 
from src.app.utils.utils2 import build_prompt_audio_transcription
from src.app.utils.utils import save_json_text ,print_rich_text
from src.app.schemas.model_schema import audio_file_anaylser_schema

load_dotenv()

AUDIO_FILE_PATH = os.getenv("TEST_AUDIO_FILE_PATH")

def preprocess(audio):
    pass

def run_audio_file():
    prompt =build_prompt_audio_transcription()

    response = generate_text_audio(prompt,AUDIO_FILE_PATH,audio_file_anaylser_schema)

    output_path = r"C:\Users\Admin\PycharmProjects\sales_coach\src\app\data" + str(AUDIO_FILE_PATH.split("\\")[-1].split(".")[0]) +".json"
    save_json_text(response,output_path)

    print_rich_text(response,"Audio File Summary BY AI","green")









