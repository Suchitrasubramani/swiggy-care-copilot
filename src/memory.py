import re

from src.text import embed_texts
from src.rag import cosine_sim

MAX_CONTEXT_TOKENS = 150


class Memory:
    def __init__(self):
        self.buffer = []
        self.key_facts = {}
        self.vector_memory = []

    def add_user(self, text):
        self.buffer.append({
            "role": "user",
            "text": text
        })

        name = re.search(
            r"(?:I am|My name is)\s+([A-Za-z]+)",
            text, re.IGNORECASE
        )

        city = re.search(
            r"\bfrom\s+([A-Za-z]+)",
            text, re.IGNORECASE
        )

        order = re.search(r"\bORD\d{6}\b", text)

        if name:
            self.key_facts["name"] = name.group(1)

        if city:
            self.key_facts["city"] = city.group(1)

        if order:
            self.key_facts["last_order_id"] = order.group()

        vector = embed_texts([text])[0]

        self.vector_memory.append({
            "turn": len(self.vector_memory) + 1,
            "text": text,
            "vector": vector
        })

    def add_ai(self, text):
        self.buffer.append({
            "role": "AI",
            "text": text
        })

    def recall(self, query, k=2):
        if not self.vector_memory:
            return []

        vector = embed_texts([query])[0]

        results = [
            {
                "turn": item["turn"],
                "text": item["text"],
                "score": cosine_sim(
                    vector, item["vector"]
                )
            }
            for item in self.vector_memory
        ]

        return sorted(
            results,
            key=lambda item: item["score"],
            reverse=True
        )[:k]

    def history_for_prompt(self):
        result = []
        tokens = 0

        for item in reversed(self.buffer):
            size = len(item["text"].split())

            if tokens + size > MAX_CONTEXT_TOKENS:
                break

            result.append(item)
            tokens += size

        return list(reversed(result))

    def buffer_tokens(self):
        return sum(
            len(item["text"].split())
            for item in self.history_for_prompt()
        )
