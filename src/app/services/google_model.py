from google import genai
import os
import dotenv

dotenv.load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME")



def get_client():
    client = genai.Client(api_key=GEMINI_API_KEY)
    return client

client = get_client()

def upload_file(file_path:str):
    global client

    if not os.path.exists(file_path):
        raise RuntimeWarning("No Such file exists.")
    
    if client:
        client = get_client()
        
    
    return client.files.upload(file= str(file_path))
    

def generate_text_audio(prompt,audio_path,response_schema):

    global client
    file_path = upload_file(audio_path)

    if client:
        client = get_client()

    intraction = client.interactions.create(
        model=GEMINI_MODEL_NAME,
        input=[
            {
                "type":"text",
                "text":prompt
            },
            {
                "type":"audio",
                "uri":file_path.uri,
                "mime_type":file_path.mime_type
            }
        
        ],
        response_format={
            "type":"text",
            "mime_type":"application/json",
            "schema":response_schema
        }
    )
    

    return intraction.output_text


def generate_text(prompt,response_schema):

    global client
    if client:
        client = get_client()
    intraction = client.interactions.create(
        model=GEMINI_MODEL_NAME,
        input=[
            {
                "type":"text",
                "text":prompt
            },
        
        ],
        response_format={
            "type":"text",
            "mime_type":"application/json",
            "schema":response_schema
        },
    )

    return intraction.output_text
