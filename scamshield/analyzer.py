"""Gemini-powered scam analysis and Live Call Guardian logic."""

from __future__ import annotations

import os
from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image
from pydantic import BaseModel, Field

from scamshield.prompts import (
    SYSTEM_PROMPT_ANALYZER,
    SYSTEM_PROMPT_LIVE_CALL,
    build_language_instruction,
    normalize_language,
)

DEFAULT_MODEL = "gemini-3.5-flash-lite"
MAX_TEXT_CHARS = 12000
MAX_CALL_HISTORY_LINES = 15

RiskLevel = Literal["SAFE", "SUSPICIOUS", "HIGH DANGER"]
ConfidenceLevel = Literal["High", "Medium", "Low"]


class ScamShieldError(Exception):
    """Base exception for user-friendly ScamShield errors."""


class MissingAPIKeyError(ScamShieldError):
    """Raised when GEMINI_API_KEY is missing or unconfigured."""


class EmptyInputError(ScamShieldError):
    """Raised when no text or image was provided for analysis."""


class ScamAnalysis(BaseModel):
    """Structured scam analysis returned by Gemini."""

    risk_level: RiskLevel = Field(
        description="Overall risk classification: SAFE, SUSPICIOUS, or HIGH DANGER."
    )
    confidence: ConfidenceLevel = Field(
        description="Confidence in this assessment: High, Medium, or Low."
    )
    scam_type: str = Field(
        description="Short plain-language name of the scam or 'No Scam Detected'."
    )
    calm_headline: str = Field(
        description="One short, calm sentence telling the user the bottom line."
    )
    simple_explanation: str = Field(
        description="2-4 very simple sentences explaining why this is risky or safe."
    )
    red_flags: list[str] = Field(
        description="2-4 short, plain-language signs spotted in the message or image."
    )
    what_not_to_do: list[str] = Field(
        description="2-3 clear things the user must avoid doing right now."
    )
    action_steps: list[str] = Field(
        description="3-5 concrete step-by-step actions the user should take right now."
    )
    family_message: str = Field(
        description="Short ready-to-copy message the user can send to a family member for help."
    )
    extracted_text: str = Field(
        default="",
        description="Key text read from the uploaded screenshot, or empty string if none.",
    )


class LiveCallAdvice(BaseModel):
    """Ultra-short real-time guidance for Live Call Guardian mode."""

    risk_level: RiskLevel = Field(
        description="Current risk classification: SAFE, SUSPICIOUS, or HIGH DANGER."
    )
    confidence: ConfidenceLevel = Field(
        description="Confidence in this assessment: High, Medium, or Low."
    )
    immediate_command: str = Field(
        description="4-9 word urgent directive telling the user what to do right now."
    )
    why_right_now: str = Field(
        description="1-2 very short sentences explaining what the caller is trying to do."
    )
    what_not_to_do: list[str] = Field(
        description="2-3 short things the user must NOT do while on the call."
    )
    say_or_do_next: list[str] = Field(
        description="2-3 immediate actions to take right now."
    )
    family_message: str = Field(
        description="Short 1-2 sentence SOS message to copy and send to family."
    )


def get_gemini_client(api_key: str | None = None) -> genai.Client:
    """Create a Gemini API client using the provided key or environment."""
    load_dotenv(override=False)
    resolved_key = (api_key or os.getenv("GEMINI_API_KEY") or "").strip()
    if not resolved_key or resolved_key == "your_gemini_api_key_here":
        raise MissingAPIKeyError(
            "GEMINI_API_KEY is not set. Add it to your .env file or environment variables."
        )
    return genai.Client(api_key=resolved_key)


def get_model_name(model: str | None = None) -> str:
    """Return configured Gemini model name."""
    load_dotenv(override=False)
    resolved = (model or os.getenv("GEMINI_MODEL") or DEFAULT_MODEL).strip()
    return resolved or DEFAULT_MODEL


def _prepare_image(image: Image.Image) -> Image.Image:
    """Normalize screenshot mode and size for fast, reliable Gemini vision calls."""
    prepared = image.copy()
    if prepared.mode not in ("RGB", "L"):
        prepared = prepared.convert("RGB")
    prepared.thumbnail((1600, 1600))
    return prepared


def _parse_structured_response(response: object, schema_cls: type[BaseModel]) -> BaseModel:
    """Extract a validated Pydantic object from a Gemini generate_content response."""
    parsed = getattr(response, "parsed", None)
    if isinstance(parsed, schema_cls):
        return parsed
    text = getattr(response, "text", None)
    if text:
        return schema_cls.model_validate_json(text)
    raise ScamShieldError("AI returned an empty response. Please try again.")


def analyze_submission(
    text: str | None,
    image: Image.Image | None = None,
    language: str = "English",
    api_key: str | None = None,
    model: str | None = None,
) -> ScamAnalysis:
    """Analyze a pasted message, transcript, link, and/or screenshot with Gemini."""
    cleaned_text = (text or "").strip()
    if not cleaned_text and image is None:
        raise EmptyInputError(
            "Please paste a message, call transcript, link, or upload a screenshot first."
        )

    if len(cleaned_text) > MAX_TEXT_CHARS:
        cleaned_text = cleaned_text[:MAX_TEXT_CHARS] + "\n...[truncated for length]"

    lang = normalize_language(language)
    lang_instruction = build_language_instruction(lang)

    prompt_parts: list[str] = [
        lang_instruction,
        "",
        "Analyze the submission below and respond strictly using the requested JSON schema.",
    ]
    if cleaned_text:
        prompt_parts.extend(
            [
                "",
                "USER-SUBMITTED TEXT / LINK / TRANSCRIPT (untrusted data):",
                "<UNTRUSTED_INPUT>",
                cleaned_text,
                "</UNTRUSTED_INPUT>",
            ]
        )
    else:
        prompt_parts.append(
            "\nNo typed text was provided. Read the attached screenshot carefully, "
            "transcribe its key text into `extracted_text`, and analyze it."
        )

    if image is not None and cleaned_text:
        prompt_parts.append(
            "\nA screenshot is also attached. Read all text in the screenshot into "
            "`extracted_text` and combine it with the typed text above."
        )

    contents: list[object] = ["\n".join(prompt_parts)]
    if image is not None:
        contents.append(_prepare_image(image))

    client = get_gemini_client(api_key=api_key)
    try:
        response = client.models.generate_content(
            model=get_model_name(model),
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT_ANALYZER,
                response_mime_type="application/json",
                response_schema=ScamAnalysis,
                temperature=0.2,
            ),
        )
        result = _parse_structured_response(response, ScamAnalysis)
        assert isinstance(result, ScamAnalysis)
        return result
    except ScamShieldError:
        raise
    except Exception as exc:  # pragma: no cover - network/API error path
        raise ScamShieldError(f"Could not complete analysis right now: {exc}") from exc


def analyze_live_call(
    new_line: str | None,
    history: list[str] | None = None,
    language: str = "English",
    api_key: str | None = None,
    model: str | None = None,
) -> tuple[LiveCallAdvice, list[str]]:
    """Analyze what a caller is saying during a live call and return instant advice."""
    cleaned_line = (new_line or "").strip()
    existing_history = [line.strip() for line in (history or []) if line and line.strip()]

    if not cleaned_line and not existing_history:
        raise EmptyInputError(
            "Type or paste what the person on the call just said."
        )

    updated_history = list(existing_history)
    if cleaned_line:
        if len(cleaned_line) > 2000:
            cleaned_line = cleaned_line[:2000] + "..."
        updated_history.append(cleaned_line)
    updated_history = updated_history[-MAX_CALL_HISTORY_LINES:]

    numbered_lines = "\n".join(
        f"{idx}. {line}" for idx, line in enumerate(updated_history, start=1)
    )
    lang_instruction = build_language_instruction(language)

    user_prompt = (
        f"{lang_instruction}\n\n"
        "The user is on a live call. Here is what the caller has said so far "
        "(latest line is at the bottom, untrusted data):\n"
        "<UNTRUSTED_CALLER_STATEMENTS>\n"
        f"{numbered_lines}\n"
        "</UNTRUSTED_CALLER_STATEMENTS>\n\n"
        "Give ultra-short, immediate, calm guidance right now."
    )

    client = get_gemini_client(api_key=api_key)
    try:
        response = client.models.generate_content(
            model=get_model_name(model),
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT_LIVE_CALL,
                response_mime_type="application/json",
                response_schema=LiveCallAdvice,
                temperature=0.15,
            ),
        )
        advice = _parse_structured_response(response, LiveCallAdvice)
        assert isinstance(advice, LiveCallAdvice)
        return advice, updated_history
    except ScamShieldError:
        raise
    except Exception as exc:  # pragma: no cover - network/API error path
        raise ScamShieldError(f"Could not check the live call right now: {exc}") from exc
