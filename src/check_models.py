import os
from pathlib import Path

from dotenv import load_dotenv
from gigachat import GigaChat

from config import CERT, DEFAULT_MODEL

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

try:
    with GigaChat(
        credentials=os.getenv("GIGACHAT_CREDENTIALS"),
        scope=os.getenv("GIGACHAT_SCOPE"),
        model=os.getenv("GIGACHAT_MODEL", DEFAULT_MODEL),
        ca_bundle_file=str(CERT),
    ) as client:
        print(client.get_models())
except Exception as error:
    print("Ошибка:", type(error).__name__)
