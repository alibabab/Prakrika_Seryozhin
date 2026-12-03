import os
from dotenv import load_dotenv
from gigachat import GigaChat

load_dotenv()
try:
    with GigaChat(
        credentials=os.getenv("GIGACHAT_CREDENTIALS"),
        scope=os.getenv("GIGACHAT_SCOPE"),
        ca_bundle_file="certs/russian_trusted_root_ca_pem.crt"
    ) as client:
        print(client.get_models())
except Exception as error:
    print("Ошибка:", type(error).__name__)
