import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from gigachat import GigaChat
from prompts import SYSTEM_PROMPT
from gigachat.models import ChatMessage
from tools import run_agent
from rag import message_text
from config import CERT, DB as KNOWLEDGE_DB, DEFAULT_MODEL
from store import build as build_knowledge

for var in ["HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy",
            "https_proxy", "all_proxy", "SOCKS_PROXY", "socks_proxy"]:
    os.environ[var] = ""

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8",
)

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
key = os.getenv("GIGACHAT_CREDENTIALS")
scope = os.getenv("GIGACHAT_SCOPE")
model_name = os.getenv("GIGACHAT_MODEL", DEFAULT_MODEL)
if not key:
    print("Нет ключа. Создайте файл .env с GIGACHAT_CREDENTIALS")
    raise SystemExit(1)

if not KNOWLEDGE_DB.exists():
    print("Собираю базу знаний...")
    build_knowledge()

system_msg = ChatMessage(role="system", content=SYSTEM_PROMPT)
messages = [system_msg]
max_pairs = 3

print("=== ИИ-агент: Деловая переписка ===")
print("Модель:", model_name)
print("Пишите запрос или уточнение к предыдущему ответу")
print("Команды: выход | очистить | история | справка")
print()
logging.info("Агент запущен")

cert = CERT
client_kwargs = dict(
    credentials=key,
    scope=scope,
    model=model_name,
    timeout=60,
)
if cert.exists():
    client_kwargs["ca_bundle_file"] = str(cert)

with GigaChat(**client_kwargs) as client:
    while True:
        text = input("Вы: ").strip()
        cmd = text.lower()

        if cmd == "выход":
            print("До свидания")
            logging.info("Выход")
            break

        if text == "":
            print("Введите текст запроса")
            logging.warning("Пустой ввод")
            continue

        if cmd == "очистить":
            messages = [system_msg]
            print("История очищена")
            logging.info("История очищена")
            continue

        if cmd == "история":
            print("Сообщений:", len(messages))
            for m in messages:
                preview = message_text(m).replace("\n", " ")[:80]
                print(f"- {m.role}: {preview}")
            continue

        if cmd == "справка":
            print("Примеры: составь письмо руководителю о сдаче отчёта")
            print("Примеры: из 1000 потратил 300, сколько осталось")
            print("Команды: выход очистить история справка")
            continue

        try:
            tool, answer, sources = run_agent(client, text, messages[1:])
            print()
            print("Инструмент:", tool)
            print(answer)
            print("Найденные источники:", sources)
            print()
            logging.info("Успех: %s", tool)
            messages.append(ChatMessage(role="user", content=text))
            messages.append(ChatMessage(role="assistant", content=answer))
            limit = 1 + 2 * max_pairs
            if len(messages) > limit:
                messages = [system_msg] + messages[1:][-(2 * max_pairs):]
            with open("chat_history.txt", "a", encoding="utf-8") as f:
                f.write("Пользователь: " + text + "\n")
                f.write("Инструмент: " + tool + "\n")
                f.write("Агент: " + answer + "\n\n")
        except Exception as error:
            logging.error("Сбой: %s", type(error).__name__)
            print("Ошибка запроса. Проверьте настройки и сеть.")
            continue
