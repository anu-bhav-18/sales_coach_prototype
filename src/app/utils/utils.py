from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
import json
import os



def get_console():
    console =Console()
    return console

console = get_console()


def print_rich_text(text:str,title:str,color:str):
    global console
    if console:
        console =get_console()

    console.print(
    Panel(
        Markdown(text),
        title=title,
        expand=True,
        border_style=color,
        padding=(1,2)

    )
)

def print_json_text(json_text,title,color):
    text = json.loads(json_text)
    print_rich_text(text,title,color)

def print_list_string(texts,title,color):
    global console

    if console:
        console = get_console()

    for text in texts:
            print_rich_text(text,title,color)
    
def save_json_text(json_text,file_name):
    with open(file_name,"w",encoding="utf8") as fp:
        fp.write(json_text)


def get_json_text(filename):
    if not os.path.exists(filename):
        raise RuntimeError("File path does not exists.")
    text =""
    with open(filename,"r") as fp:
        text = fp.read()
    return text
    



