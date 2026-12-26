"""Client HTTP de l'API compatible OpenAI d'Ollama."""
import os
from dataclasses import dataclass
from ipaddress import ip_address
from urllib.parse import urlsplit

import httpx


class LLMError(RuntimeError):
    """Échec de communication ou de réponse d'Ollama."""


@dataclass(frozen=True)
class LLMConfig:
    base_url: str = "http://127.0.0.1:11434/v1"
    api_key: str = "ollama"
    model: str = "qwen2.5:3b"
    temperature: float = 0.0
    max_tokens: int = 512
    timeout: float = 120.0

    def __post_init__(self) -> None:
        url = urlsplit(self.base_url)
        host = "127.0.0.1" if url.hostname == "localhost" else url.hostname
        try:
            local = ip_address(host or "").is_loopback
            port = url.port or 80
        except ValueError:
            local = False
        if (not local or url.scheme != "http" or url.path.rstrip("/") != "/v1"
                or url.username is not None or url.query or url.fragment):
            raise ValueError("LLM_BASE_URL doit viser une adresse loopback HTTP avec le chemin /v1.")
        assert host is not None
        address = f"[{host}]" if ":" in host else host
        object.__setattr__(self, "base_url", f"http://{address}:{port}/v1")
        if not self.model.strip() or self.max_tokens < 1 or not 0 < self.timeout <= 600:
            raise ValueError("Vérifiez LLM_MODEL, LLM_MAX_TOKENS et LLM_TIMEOUT.")
        if not 0 <= self.temperature <= 2:
            raise ValueError("LLM_TEMPERATURE doit être comprise entre 0 et 2.")

    @classmethod
    def from_env(cls) -> "LLMConfig":
        return cls(
            base_url=os.getenv("LLM_BASE_URL", cls.base_url),
            api_key=os.getenv("LLM_API_KEY", cls.api_key),
            model=os.getenv("LLM_MODEL", cls.model),
            temperature=float(os.getenv("LLM_TEMPERATURE", cls.temperature)),
            max_tokens=int(os.getenv("LLM_MAX_TOKENS", cls.max_tokens)),
            timeout=float(os.getenv("LLM_TIMEOUT", cls.timeout)),
        )


@dataclass(frozen=True)
class ChatResult:
    content: str
    prompt_tokens: int
    completion_tokens: int


class LLMClient:
    def __init__(self, config: LLMConfig):
        self.config = config

    def _request(self, method: str, path: str, **kwargs) -> dict:
        try:
            with httpx.Client(
                base_url=self.config.base_url,
                headers={"Authorization": f"Bearer {self.config.api_key}"},
                timeout=self.config.timeout,
                trust_env=False,
                follow_redirects=False,
            ) as client:
                response = client.request(method, path, **kwargs)
                response.raise_for_status()
                payload = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise LLMError("Ollama est indisponible ou a refusé la requête.") from exc
        if not isinstance(payload, dict):
            raise LLMError("Ollama a renvoyé une réponse inattendue.")
        return payload

    def models(self) -> list[str]:
        data = self._request("GET", "models").get("data")
        if not isinstance(data, list):
            raise LLMError("Liste des modèles Ollama invalide.")
        return [item["id"] for item in data if isinstance(item, dict) and "id" in item]

    def chat(self, messages: list[dict[str, str]], *, json_mode: bool = False) -> ChatResult:
        body = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        result = self._request("POST", "chat/completions", json=body)
        try:
            content = result["choices"][0]["message"]["content"]
            usage = result.get("usage") or {}
            if not isinstance(content, str):
                raise TypeError("contenu non textuel")
            return ChatResult(content, int(usage.get("prompt_tokens", 0)),
                              int(usage.get("completion_tokens", 0)))
        except (AttributeError, IndexError, KeyError, TypeError, ValueError) as exc:
            raise LLMError("Réponse Ollama incomplète.") from exc
