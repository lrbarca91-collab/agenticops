import os
import requests


class ApertusClient:
    def __init__(self):
        self.base_url = os.getenv(
            "APERTUS_BASE_URL",
            "http://127.0.0.1:8080/v1"
        ).rstrip("/")

        self.model = os.getenv(
            "APERTUS_MODEL",
            "NonMiFrega/Apertus-v1.1-1.5B-Instruct-Q4_K_M-GGUF:Q4_K_M"
        )

        self.timeout = 120

    def chat(self, messages, temperature=0.2, max_tokens=300, response_format=None):
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        if response_format is not None:
            payload["response_format"] = response_format

        response = requests.post(
            f"{self.base_url}/chat/completions",
            json=payload,
            timeout=self.timeout
        )

        response.raise_for_status()
        result = response.json()

        return result["choices"][0]["message"]["content"]
