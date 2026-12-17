"""
LLM Service for AgriSmart AI Farming Assistant & RAG Synthesis.
Supports OpenAI, Google Gemini, Groq, and any OpenAI-compatible endpoint via backend .env.
Never exposes API keys to the frontend and never fabricates AI responses when unconfigured.
"""
from pathlib import Path

from django.conf import settings


def get_llm_status() -> dict:
    cfg = settings.AI_CONFIG
    provider = cfg.get("LLM_PROVIDER", "openai")
    model = cfg.get("LLM_MODEL", "gpt-4o-mini")

    if provider == "openai":
        configured = bool(cfg.get("OPENAI_API_KEY", "").strip())
        required_env = "OPENAI_API_KEY"
    elif provider == "gemini":
        configured = bool(cfg.get("GEMINI_API_KEY", "").strip())
        required_env = "GEMINI_API_KEY"
    elif provider == "groq":
        configured = bool(cfg.get("GROQ_API_KEY", "").strip())
        required_env = "GROQ_API_KEY"
    elif provider == "openai_compatible":
        configured = bool(cfg.get("LLM_BASE_URL", "").strip())
        required_env = "LLM_BASE_URL (and optional OPENAI_API_KEY)"
    else:
        configured = False
        required_env = "OPENAI_API_KEY or GEMINI_API_KEY"

    return {
        "configured": configured,
        "provider": provider,
        "model": model,
        "required_env": required_env,
    }


def _build_chat_model():
    cfg = settings.AI_CONFIG
    provider = cfg.get("LLM_PROVIDER", "openai")
    model_name = cfg.get("LLM_MODEL", "gpt-4o-mini")

    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model_name,
            api_key=cfg["OPENAI_API_KEY"],
            temperature=0.3,
            timeout=45,
        )

    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model_name or "gemini-2.0-flash",
            google_api_key=cfg["GEMINI_API_KEY"],
            temperature=0.3,
        )

    if provider == "groq":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model_name or "llama-3.3-70b-versatile",
            api_key=cfg["GROQ_API_KEY"],
            base_url="https://api.groq.com/openai/v1",
            temperature=0.3,
            timeout=45,
        )

    if provider == "openai_compatible":
        from langchain_openai import ChatOpenAI

        base_url = cfg["LLM_BASE_URL"].rstrip("/")
        local_ollama = base_url in (
            "http://127.0.0.1:11434/v1",
            "http://localhost:11434/v1",
        )
        ollama_options = (
            {"options": {"num_ctx": 2048, "num_predict": 64}}
            if local_ollama
            else None
        )
        return ChatOpenAI(
            model=model_name,
            api_key=cfg.get("OPENAI_API_KEY") or "local-key",
            base_url=base_url,
            temperature=0.3,
            timeout=180 if local_ollama else 45,
            max_retries=0 if local_ollama else 2,
            extra_body=ollama_options,
        )

    raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")


def generate_assistant_reply(
    question: str,
    language: str = "en",
    farm_context: str = "",
    history: list[dict] | None = None,
    rag_context: str = "",
) -> dict:
    """Invoke the configured LangChain chat model with agricultural context and conversation history."""
    status_info = get_llm_status()
    if not status_info["configured"]:
        return {
            "success": False,
            "configured": False,
            "provider": status_info["provider"],
            "model": status_info["model"],
            "answer": None,
            "error": (
                f"LLM API is not configured. Set {status_info['required_env']} in your backend .env file "
                f"(current LLM_PROVIDER='{status_info['provider']}')."
            ),
        }

    from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

    lang_instruction = (
        "Respond strictly in clear, natural Telugu (తెలుగు) suitable for farmers, using simple agricultural terms."
        if language == "te"
        else "Respond in clear, practical English tailored for farmers and agronomists."
    )

    system_parts = [
        "You are AgriSmart AI, a senior agronomist and smart farming assistant.",
        lang_instruction,
        "Keep replies concise: answer directly in at most three short sentences unless the user asks for detail.",
        "Be accurate, practical, and honest about uncertainty. Never fabricate chemical dosages, local prices, "
        "irrigation schedules, thresholds, or farm-specific measurements. Do not present guesses as verified advice; "
        "say when information is unavailable and recommend checking with a local agricultural extension officer.",
    ]
    if farm_context:
        system_parts.append(f"Farmer's Verified Farm/Crop/Soil Context:\n{farm_context}")

    if rag_context:
        system_parts.append(
            "Retrieved Knowledge Base Passages:\n"
            f"{rag_context}\n\n"
            "CRITICAL GROUNDING RULE: Answer agricultural questions using only the Retrieved Knowledge Base "
            "Passages and cite the source document title. If the passages do not cover a requested detail, say it "
            "is not specified; do not fill gaps with general knowledge, farm context, or invented schedules."
        )

    messages = [SystemMessage(content="\n\n".join(system_parts))]
    if history:
        history_limit = (
            4
            if status_info["provider"] == "openai_compatible"
            and settings.AI_CONFIG.get("LLM_BASE_URL", "").rstrip("/")
            in ("http://127.0.0.1:11434/v1", "http://localhost:11434/v1")
            else 10
        )
        for turn in history[-history_limit:]:
            if turn.get("role") == "user":
                messages.append(HumanMessage(content=turn["content"]))
            elif turn.get("role") == "assistant":
                messages.append(AIMessage(content=turn["content"]))

    messages.append(HumanMessage(content=question))

    llm = _build_chat_model()
    response = llm.invoke(messages)
    content = response.content if isinstance(response.content, str) else str(response.content)

    return {
        "success": True,
        "configured": True,
        "provider": status_info["provider"],
        "model": status_info["model"],
        "answer": content,
    }


def analyze_plant_photo(image_path: str | Path, crop_name: str = "") -> dict:
    """Analyze a plant photo with a local Ollama vision model without uploading it externally."""
    import base64
    import io
    import json
    import urllib.error
    import urllib.request

    from PIL import Image, ImageOps

    cfg = settings.AI_CONFIG
    base_url = cfg.get("LLM_BASE_URL", "").rstrip("/")
    if cfg.get("LLM_PROVIDER") != "openai_compatible" or base_url not in (
        "http://127.0.0.1:11434/v1",
        "http://localhost:11434/v1",
    ):
        return {
            "success": False,
            "error": "Plant-photo AI requires a local Ollama vision model; the configured provider is not local Ollama.",
        }

    api_url = f"{base_url[:-3]}/api/chat"
    model = cfg.get("VISION_MODEL", "moondream:latest")
    with Image.open(image_path) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
        image.thumbnail((768, 768), Image.Resampling.LANCZOS)
        encoded_image = io.BytesIO()
        image.save(encoded_image, format="JPEG", quality=82, optimize=True)

    crop_detail = f" The crop is {crop_name}." if crop_name else ""
    prompt = (
        "You describe plant photos for farmers."
        f"{crop_detail} Describe the plant and visible symptoms only; do not guess causes or name "
        "a disease. Do not recommend treatments, pesticides, household remedies, or dosages. "
        "Keep the first sentence to the visible description. If the photo is unclear or not a plant, say so."
    )
    payload = json.dumps(
        {
            "model": model,
            "stream": False,
            "keep_alive": "10m",
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                    "images": [base64.b64encode(encoded_image.getvalue()).decode("ascii")],
                }
            ],
            "options": {"num_ctx": 2048, "num_predict": 48, "temperature": 0.1},
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        api_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        return {"success": False, "model": model, "error": f"Local vision model error ({exc.code}): {detail}"}
    except (urllib.error.URLError, TimeoutError) as exc:
        return {"success": False, "model": model, "error": f"Local vision model is unavailable: {exc}"}
    except json.JSONDecodeError:
        return {"success": False, "model": model, "error": "Local vision model returned an invalid response."}

    message_result = result.get("message")
    answer = message_result.get("content", "").strip() if isinstance(message_result, dict) else ""
    if "image not found" in answer.lower():
        return {"success": False, "model": model, "error": "The vision model could not read this photo. Please try another clear leaf image."}
    answer = answer.replace("!!!IMPORTANT!!!", "").strip()
    sentence_end = answer.find(".")
    if sentence_end < 0:
        return {"success": False, "model": model, "error": "The vision model did not return a complete visual observation. Please retry with a closer photo."}
    answer = answer[:sentence_end + 1].strip()
    if not answer:
        return {"success": False, "model": model, "error": "Local vision model returned an empty answer."}
    return {"success": True, "model": model, "answer": answer}
