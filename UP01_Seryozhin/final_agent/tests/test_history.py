import unittest
from types import SimpleNamespace

from gigachat.models import ChatMessage

from rag import ask, clean_history, message_text, search_with_history


class FakeChat:
    def __init__(self, answer):
        self.answer = answer
        self.requests = []

    def create(self, request):
        self.requests.append(request)
        return SimpleNamespace(
            messages=[SimpleNamespace(content=[SimpleNamespace(text=self.answer)])]
        )


class FakeClient:
    def __init__(self, answer="ответ"):
        self.chat = FakeChat(answer)


class HistoryTest(unittest.TestCase):
    def test_history_is_passed_to_model(self):
        client = FakeClient()
        history = [
            ChatMessage(role="user", content="Составь письмо руководителю"),
            ChatMessage(role="assistant", content="Уважаемый Иван Петрович!"),
        ]
        answer = ask(client, "системная инструкция", "Сделай его короче", history)
        self.assertEqual(answer, "ответ")
        sent = client.chat.requests[0].messages
        self.assertEqual(
            [(m.role, message_text(m)) for m in sent],
            [
                ("system", "системная инструкция"),
                ("user", "Составь письмо руководителю"),
                ("assistant", "Уважаемый Иван Петрович!"),
                ("user", "Сделай его короче"),
            ],
        )

    def test_clean_history_drops_system_and_empty(self):
        history = [
            ChatMessage(role="system", content="служебное"),
            ChatMessage(role="user", content=""),
            ChatMessage(role="user", content="вопрос"),
            ChatMessage(role="assistant", content="ответ"),
        ]
        result = clean_history(history)
        self.assertEqual([m.role for m in result], ["user", "assistant"])

    def test_search_falls_back_to_previous_question(self):
        calls = []

        def fake_search(question):
            calls.append(question)
            if question == "Сделай короче":
                return []
            return [(0.5, "pismo.txt#1", "текст")]

        import rag

        old_search = rag.search
        rag.search = fake_search
        try:
            history = [ChatMessage(role="user", content="Письмо руководителю")]
            hits = search_with_history("Сделай короче", history)
        finally:
            rag.search = old_search
        self.assertEqual(hits[0][1], "pismo.txt#1")
        self.assertEqual(calls, ["Сделай короче", "Письмо руководителю"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
