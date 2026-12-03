import json
import math
from rag import ask, rag_answer

RULES = ('Выбери инструмент. Если явно просят '
         'посчитать остаток бюджета и даны оба числа, '
         'верни {"tool":"remaining","a":1000,"b":300} '
         'с числами пользователя. Иначе {"tool":"search"}. '
         'Только JSON без Markdown.')


def remaining(a, b):
    return round(a - b, 2)


def parse_call(raw):
    """Разбирает ответ модели. Если JSON не получился, возвращает None."""
    text = (raw or "").strip()
    if text.startswith("```"):
        text = text.strip("`").strip()
        if text.lower().startswith("json"):
            text = text[4:].strip()
    try:
        call = json.loads(text)
        return call if isinstance(call, dict) else None
    except Exception:
        pass
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            call = json.loads(text[start:end + 1])
            return call if isinstance(call, dict) else None
        except Exception:
            return None
    return None


def choose_tool(client, question, history=None):
    """Выбор инструмента. При любом сбое безопасно уходим в поиск по базе."""
    try:
        call = parse_call(ask(client, RULES, question, history))
    except Exception:
        return {"tool": "search"}
    if not call or call.get("tool") not in ("search", "remaining"):
        return {"tool": "search"}
    return call


def run_agent(client, question, history=None):
    call = choose_tool(client, question, history)
    if call.get("tool") == "remaining":
        a, b = call.get("a"), call.get("b")
        if any(type(x) not in (int, float) or not math.isfinite(x)
               or not 0 <= x <= 1e9 for x in (a, b)):
            raise ValueError("Некорректные числа")
        return "remaining", str(remaining(a, b)), []
    answer, sources = rag_answer(client, question, history)
    return "search", answer, sources
