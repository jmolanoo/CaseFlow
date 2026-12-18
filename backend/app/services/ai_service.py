import asyncio
import json
import re
import time
from typing import Dict, List, Optional, Tuple
import httpx
from sqlalchemy.orm import Session
from app.models import UserAICredential
from app.schemas import ModelOption
from app.services.crypto_service import decrypt_key

# Registry of known AI providers, their protocol, base_url, and fallback models
# (Any custom OpenAI-compatible provider also works via explicit base_url)
PROVIDER_REGISTRY: Dict[str, dict] = {
    "gemini": {
        "label": "Google Gemini",
        "protocol": "gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
    },
    "claude": {
        "label": "Anthropic Claude",
        "protocol": "anthropic",
        "base_url": "https://api.anthropic.com/v1",
    },
    "anthropic": {
        "label": "Anthropic Claude",
        "protocol": "anthropic",
        "base_url": "https://api.anthropic.com/v1",
    },
    "openrouter": {
        "label": "OpenRouter",
        "protocol": "openai_compat",
        "base_url": "https://openrouter.ai/api/v1",
    },
    "groq": {
        "label": "Groq",
        "protocol": "openai_compat",
        "base_url": "https://api.groq.com/openai/v1",
    },
    "openai": {
        "label": "OpenAI",
        "protocol": "openai_compat",
        "base_url": "https://api.openai.com/v1",
    },
    "deepseek": {
        "label": "DeepSeek",
        "protocol": "openai_compat",
        "base_url": "https://api.deepseek.com/v1",
    },
    "xai": {
        "label": "xAI (Grok)",
        "protocol": "openai_compat",
        "base_url": "https://api.x.ai/v1",
    },
    "huggingface": {
        "label": "Hugging Face Router",
        "protocol": "openai_compat",
        "base_url": "https://router.huggingface.co/v1",
    },
    "cerebras": {
        "label": "Cerebras",
        "protocol": "openai_compat",
        "base_url": "https://api.cerebras.ai/v1",
    },
    "together": {
        "label": "Together AI",
        "protocol": "openai_compat",
        "base_url": "https://api.together.xyz/v1",
    },
    "fireworks": {
        "label": "Fireworks AI",
        "protocol": "openai_compat",
        "base_url": "https://api.fireworks.ai/inference/v1",
    },
    "mistral": {
        "label": "Mistral AI",
        "protocol": "openai_compat",
        "base_url": "https://api.mistral.ai/v1",
    },
    "cohere": {
        "label": "Cohere",
        "protocol": "openai_compat",
        "base_url": "https://api.cohere.com/compatibility/v1",
    },
    "perplexity": {
        "label": "Perplexity",
        "protocol": "openai_compat",
        "base_url": "https://api.perplexity.ai",
    },
}

PROVIDER_MODELS: Dict[str, List[ModelOption]] = {
    "gemini": [
        ModelOption(id="gemini-2.5-flash", name="Gemini 2.5 Flash", description="Velocidad y razonamiento equilibrado."),
        ModelOption(id="gemini-2.5-pro", name="Gemini 2.5 Pro", description="Máxima capacidad de análisis complejo."),
        ModelOption(id="gemini-2.0-flash", name="Gemini 2.0 Flash", description="Respuesta ultrarrápida para triaje."),
    ],
    "openai": [
        ModelOption(id="gpt-4o-mini", name="GPT-4o Mini", description="Rápido, económico y preciso."),
        ModelOption(id="gpt-4o", name="GPT-4o", description="Capacidad avanzada multimodal."),
        ModelOption(id="gpt-4.1-mini", name="GPT-4.1 Mini", description="Excelente seguimiento estructurado."),
    ],
    "claude": [
        ModelOption(id="claude-sonnet-4-20250514", name="Claude Sonnet 4", description="Líder en síntesis contextual y soporte."),
        ModelOption(id="claude-3-7-sonnet-20250219", name="Claude 3.7 Sonnet", description="Diagnóstico técnico profundo."),
        ModelOption(id="claude-3-5-haiku-20241022", name="Claude 3.5 Haiku", description="Clasificación y triaje instantáneo."),
    ],
    "perplexity": [
        ModelOption(id="sonar", name="Sonar", description="Modelo rápido con búsqueda web."),
        ModelOption(id="sonar-pro", name="Sonar Pro", description="Razonamiento profundo con contexto web."),
        ModelOption(id="sonar-reasoning-pro", name="Sonar Reasoning Pro", description="Análisis técnico complejo."),
    ],
}

NON_CHAT_HINTS = (
    "embedding",
    "embed",
    "tts",
    "whisper",
    "dall-e",
    "moderation",
    "imagen",
    "veo",
    "audio",
    "transcribe",
    "realtime",
    "sora",
)


def get_provider_label(provider_id: Optional[str]) -> str:
    if not provider_id:
        return "Desconocido"
    if provider_id == "custom":
        return "Endpoint Personalizado"
    return PROVIDER_REGISTRY.get(provider_id, {}).get("label", provider_id.upper())


def _infer_candidate_providers(api_key: str, provider_hint: Optional[str], base_url: Optional[str]) -> List[str]:
    if base_url and base_url.strip():
        return ["custom"]

    if provider_hint and provider_hint not in ("auto", ""):
        norm = provider_hint.lower().strip()
        if norm == "anthropic":
            norm = "claude"
        if norm in PROVIDER_REGISTRY:
            return [norm]

    key = api_key.strip()
    if key.startswith("AIza"):
        return ["gemini"]
    if key.startswith("sk-ant-"):
        return ["claude"]
    if key.startswith("sk-or-"):
        return ["openrouter"]
    if key.startswith("gsk_"):
        return ["groq"]
    if key.startswith("xai-"):
        return ["xai"]
    if key.startswith("hf_"):
        return ["huggingface"]
    if key.startswith("csk-"):
        return ["cerebras"]
    if key.startswith("pplx-"):
        return ["perplexity"]
    if key.startswith("fw_"):
        return ["fireworks"]
    if key.startswith("tgp_"):
        return ["together"]
    if key.startswith("sk-proj-") or key.startswith("sk-svcacct-"):
        return ["openai"]
    if key.startswith("sk-"):
        # Ambiguous sk- key: OpenAI, DeepSeek, Fireworks or OpenRouter
        return ["openai", "deepseek", "openrouter", "fireworks"]

    # Generic / alphanumeric keys (Mistral, Cohere, Together, Groq, etc.)
    return ["mistral", "cohere", "together", "openai", "groq"]


def _parse_openai_models(data: object) -> List[ModelOption]:
    raw_items = []
    if isinstance(data, dict) and isinstance(data.get("data"), list):
        raw_items = data["data"]
    elif isinstance(data, list):
        raw_items = data

    models: List[ModelOption] = []
    seen = set()
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        mid = str(item.get("id") or "").strip()
        if not mid or mid in seen:
            continue
        lower = mid.lower()
        if any(h in lower for h in NON_CHAT_HINTS):
            continue
        seen.add(mid)
        display = str(item.get("name") or mid)
        desc = str(item.get("description") or item.get("owned_by") or "Disponible en tu API Key")[:120]
        models.append(ModelOption(id=mid, name=display, description=desc))
        if len(models) >= 100:
            break
    return models


async def _probe_single_provider(
    client: httpx.AsyncClient,
    provider_id: str,
    api_key: str,
    custom_base_url: Optional[str] = None,
) -> Tuple[bool, str, str, str, str, float, str, List[ModelOption]]:
    start = time.time()
    if provider_id == "custom":
        base = (custom_base_url or "").strip().rstrip("/")
        if not base:
            return False, "custom", "Endpoint Personalizado", "openai_compat", "", 0.0, "URL base requerida.", []
        label = "Endpoint Personalizado"
        protocol = "openai_compat"
    else:
        meta = PROVIDER_REGISTRY[provider_id]
        base = meta["base_url"].rstrip("/")
        label = meta["label"]
        protocol = meta["protocol"]

    try:
        if protocol == "gemini":
            url = f"{base}/models?key={api_key}"
            resp = await client.get(url)
            elapsed = round((time.time() - start) * 1000, 1)
            if resp.status_code == 200:
                payload = resp.json()
                models: List[ModelOption] = []
                for m in payload.get("models", []):
                    methods = m.get("supportedGenerationMethods") or []
                    if "generateContent" not in methods:
                        continue
                    raw_name = str(m.get("name") or "")
                    mid = raw_name.replace("models/", "").strip()
                    if not mid:
                        continue
                    models.append(
                        ModelOption(
                            id=mid,
                            name=str(m.get("displayName") or mid),
                            description=str(m.get("description") or "Google Gemini")[:120],
                        )
                    )
                if not models:
                    models = list(PROVIDER_MODELS["gemini"])
                return True, "gemini", label, protocol, base, elapsed, f"Conectado a {label} ({len(models)} modelos)", models
            err = resp.json().get("error", {}).get("message", f"HTTP {resp.status_code}")
            return False, "gemini", label, protocol, base, elapsed, err, []

        if protocol == "anthropic":
            url = f"{base}/models"
            headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01"}
            resp = await client.get(url, headers=headers)
            elapsed = round((time.time() - start) * 1000, 1)
            if resp.status_code == 200:
                payload = resp.json()
                models = [
                    ModelOption(
                        id=str(m.get("id")),
                        name=str(m.get("display_name") or m.get("id")),
                        description="Anthropic Claude",
                    )
                    for m in payload.get("data", [])
                    if m.get("id")
                ] or list(PROVIDER_MODELS["claude"])
                return True, "claude", label, protocol, base, elapsed, f"Conectado a {label} ({len(models)} modelos)", models
            err = resp.json().get("error", {}).get("message", f"HTTP {resp.status_code}")
            return False, "claude", label, protocol, base, elapsed, err, []

        # OpenAI-compatible protocol
        if provider_id == "perplexity":
            url = f"{base}/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": "sonar",
                "messages": [{"role": "user", "content": "ping"}],
                "max_tokens": 1,
            }
            resp = await client.post(url, headers=headers, json=payload)
            elapsed = round((time.time() - start) * 1000, 1)
            if resp.status_code == 200:
                models = list(PROVIDER_MODELS["perplexity"])
                return True, "perplexity", label, protocol, base, elapsed, f"Conectado a {label} ({len(models)} modelos)", models
            try:
                err_json = resp.json()
                err = (
                    err_json.get("error", {}).get("message")
                    if isinstance(err_json.get("error"), dict)
                    else err_json.get("message")
                ) or f"HTTP {resp.status_code}"
            except Exception:
                err = f"HTTP {resp.status_code}"
            return False, "perplexity", label, protocol, base, elapsed, err, []

        url = f"{base}/models"
        headers = {"Authorization": f"Bearer {api_key}"}
        resp = await client.get(url, headers=headers)
        elapsed = round((time.time() - start) * 1000, 1)
        if resp.status_code == 200:
            models = _parse_openai_models(resp.json()) or list(PROVIDER_MODELS.get(provider_id, []))
            if not models:
                return False, provider_id, label, protocol, base, elapsed, "No se encontraron modelos de chat disponibles para esta API Key.", []
            return True, provider_id, label, protocol, base, elapsed, f"Conectado a {label} ({len(models)} modelos)", models

        try:
            err_json = resp.json()
            err = (
                err_json.get("error", {}).get("message")
                if isinstance(err_json.get("error"), dict)
                else err_json.get("message")
            ) or f"HTTP {resp.status_code}"
        except Exception:
            err = f"HTTP {resp.status_code}"
        return False, provider_id, label, protocol, base, elapsed, err, []

    except httpx.RequestError as exc:
        elapsed = round((time.time() - start) * 1000, 1)
        return False, provider_id, label, protocol, base, elapsed, f"Error de red: {exc}", []


async def discover_ai_provider_and_models(
    api_key: str,
    provider_hint: Optional[str] = "auto",
    base_url: Optional[str] = None,
) -> Tuple[bool, str, str, str, Optional[str], float, str, List[ModelOption]]:
    """
    Universal BYOK auto-discovery:
    Detects provider from API key (or probes compatible endpoints / custom base_url)
    and returns the live list of models supported by that key.
    """
    key = api_key.strip()
    if not key:
        return False, "auto", "Desconocido", "openai_compat", None, 0.0, "La API Key es obligatoria.", []

    candidates = _infer_candidate_providers(key, provider_hint, base_url)
    timeout = httpx.Timeout(9.0, connect=5.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        tasks = [_probe_single_provider(client, cid, key, base_url) for cid in candidates]
        results = await asyncio.gather(*tasks)

    for ok, pid, label, protocol, resolved_url, elapsed, msg, models in results:
        if ok:
            return True, pid, label, protocol, resolved_url, elapsed, msg, models

    # If custom base_url didn't expose /models (404), return informative failure
    _, first_pid, first_label, first_proto, first_url, first_elapsed, first_err, _ = results[0]
    return (
        False,
        first_pid,
        first_label,
        first_proto,
        first_url,
        first_elapsed,
        f"No se pudo validar la API key ({first_err}). Si usas un servidor propio, especifica su URL base.",
        [],
    )


async def test_ai_connection(
    provider: Optional[str],
    api_key: str,
    selected_model: Optional[str] = None,
    base_url: Optional[str] = None,
) -> Tuple[bool, float, str, List[ModelOption]]:
    ok, _, _, _, _, elapsed, msg, models = await discover_ai_provider_and_models(api_key, provider, base_url)
    return ok, elapsed, msg, models


def get_desk_active_ai_config(desk_id: int, db: Session) -> Optional[dict]:
    """Return decrypted active BYOK credential config for a help desk, or None."""
    cred = (
        db.query(UserAICredential)
        .filter(
            UserAICredential.help_desk_id == desk_id,
            UserAICredential.is_active == True,
        )
        .order_by(UserAICredential.updated_at.desc())
        .first()
    )
    if not cred:
        return None
    try:
        plain_key = decrypt_key(cred.encrypted_api_key)
    except Exception:
        return None

    meta = PROVIDER_REGISTRY.get(cred.provider, {})
    protocol = cred.protocol or meta.get("protocol") or "openai_compat"
    base_url = cred.base_url or meta.get("base_url")

    return {
        "provider": cred.provider,
        "provider_label": get_provider_label(cred.provider),
        "protocol": protocol,
        "base_url": base_url,
        "api_key": plain_key,
        "model_name": cred.model_name,
    }


class LLMInvocationError(Exception):
    """Raised when an external LLM API returns an error or network failure."""


async def generate_llm_completion(
    provider: str,
    api_key: str,
    model_name: str,
    system_prompt: str,
    user_prompt: str,
    json_mode: bool = False,
    protocol: Optional[str] = None,
    base_url: Optional[str] = None,
) -> str:
    """Invoke Gemini, Anthropic, or ANY OpenAI-compatible provider using BYOK credentials."""
    meta = PROVIDER_REGISTRY.get(provider, {})
    resolved_proto = protocol or meta.get("protocol") or "openai_compat"
    resolved_base = (base_url or meta.get("base_url") or "https://api.openai.com/v1").rstrip("/")

    timeout = httpx.Timeout(28.0, connect=8.0)
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            if resolved_proto == "gemini":
                model = model_name or "gemini-2.5-flash"
                url = f"{resolved_base}/models/{model}:generateContent?key={api_key}"
                payload: dict = {
                    "system_instruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    "generationConfig": {"temperature": 0.3},
                }
                if json_mode:
                    payload["generationConfig"]["responseMimeType"] = "application/json"

                resp = await client.post(url, json=payload)
                if resp.status_code != 200:
                    err = resp.json().get("error", {}).get("message", f"HTTP {resp.status_code}")
                    raise LLMInvocationError(f"Gemini error: {err}")
                data = resp.json()
                candidates = data.get("candidates") or []
                if not candidates:
                    raise LLMInvocationError("Gemini no devolvió contenido generado.")
                parts = candidates[0].get("content", {}).get("parts", [])
                return "".join(p.get("text", "") for p in parts).strip()

            if resolved_proto == "anthropic":
                model = model_name or "claude-sonnet-4-20250514"
                url = f"{resolved_base}/messages"
                headers = {
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                }
                prompt_text = user_prompt
                if json_mode:
                    prompt_text += "\n\nResponde EXCLUSIVAMENTE con un JSON válido sin texto adicional ni bloques markdown."
                payload = {
                    "model": model,
                    "max_tokens": 1400,
                    "temperature": 0.3,
                    "system": system_prompt,
                    "messages": [{"role": "user", "content": prompt_text}],
                }
                resp = await client.post(url, headers=headers, json=payload)
                if resp.status_code != 200:
                    err = resp.json().get("error", {}).get("message", f"HTTP {resp.status_code}")
                    raise LLMInvocationError(f"Claude error: {err}")
                data = resp.json()
                blocks = data.get("content") or []
                return "".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()

            # Universal OpenAI-compatible protocol (OpenAI, OpenRouter, Groq, DeepSeek, xAI, Mistral, Together, Fireworks, Cerebras, HuggingFace, Cohere, Perplexity, Ollama, Custom)
            model = model_name or "gpt-4o-mini"
            url = f"{resolved_base}/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
            if provider == "openrouter":
                headers["HTTP-Referer"] = "https://caseflow.local"
                headers["X-Title"] = "CaseFlow Help Desk"

            prompt_text = user_prompt
            payload = {
                "model": model,
                "temperature": 0.3,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt_text},
                ],
            }
            if json_mode and provider in ("openai", "groq", "deepseek", "openrouter"):
                payload["response_format"] = {"type": "json_object"}

            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code != 200:
                try:
                    err = resp.json().get("error", {}).get("message", f"HTTP {resp.status_code}")
                except Exception:
                    err = f"HTTP {resp.status_code}"
                raise LLMInvocationError(f"{get_provider_label(provider)} error: {err}")
            data = resp.json()
            choices = data.get("choices") or []
            if not choices:
                raise LLMInvocationError("El proveedor de IA no devolvió respuestas.")
            return (choices[0].get("message", {}).get("content") or "").strip()

    except httpx.RequestError as exc:
        raise LLMInvocationError(f"Error de red con {get_provider_label(provider)}: {str(exc)}") from exc


def parse_json_response(raw: str) -> dict:
    """Safely parse JSON from LLM output, stripping optional markdown fences."""
    cleaned = raw.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()
    return json.loads(cleaned)
