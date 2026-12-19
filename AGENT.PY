import json
import os
import urllib.error
import urllib.request

try:
    import requests  # type: ignore
except ImportError:
    requests = None

ENDPOINT = os.getenv("AZURE_AGENT_ENDPOINT", "https://your-endpoint-url/api/query").strip()
API_KEY = os.getenv("AZURE_AGENT_API_KEY", "YOUR_API_KEY").strip()
SIMULATE = os.getenv("SIMULATE", "0").strip() == "1"


def chamar_agente(texto: str, timeout: float = 8.0) -> dict:
    if not texto or not texto.strip():
        return {"ok": False, "status": 400, "error": "400 Bad Request: campo 'input' vazio."}

    if SIMULATE:
        lower = texto.lower()
        if "timeout" in lower:
            return {"ok": False, "status": 408, "error": "Timeout simulado: verifique rede ou tente novamente."}
        if "auth" in lower:
            return {"ok": False, "status": 401, "error": "Unauthorized simulado: verifique API key e cabeçalhos."}
        return {
            "ok": True,
            "status": 200,
            "data": {
                "agent": "automacao-de-agente-para-atendimento",
                "reply": f"[SIMULADO] Recebido: {texto}",
            },
        }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {"input": texto}

    if requests is not None:
        try:
            resp = requests.post(ENDPOINT, headers=headers, json=payload, timeout=timeout)
            resp.raise_for_status()
            return {"ok": True, "status": resp.status_code, "data": resp.json()}
        except Exception as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            return {"ok": False, "status": status, "error": f"Falha na requisição: {exc}"}

    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return {"ok": True, "status": resp.status, "data": json.loads(body)}
    except urllib.error.HTTPError as exc:
        return {"ok": False, "status": exc.code, "error": f"HTTP {exc.code}: confira chave, rota ou JSON."}
    except (urllib.error.URLError, TimeoutError) as exc:
        return {"ok": False, "status": None, "error": f"Timeout/Rede: {exc}"}


if __name__ == "__main__":
    for caso in ["Hello, agent!", "", "teste auth", "teste timeout"]:
        print(caso or "<vazio>", "->", chamar_agente(caso))