import re
from dataclasses import dataclass
from typing import Callable, Optional


@dataclass
class GuardResult:
    allowed: bool
    reason: str


EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
CARD_PATTERN = re.compile(r"\b(?:\d[ -]?){13,19}\b")
PHONE_PATTERN = re.compile(r"(?<!\w)(?:\+\d{1,3}[ -]?)?(?:\d[ -]?){9,14}(?!\w)")


def mask_pii(text: str) -> str:
    text = EMAIL_PATTERN.sub("[EMAIL]", text)
    text = CARD_PATTERN.sub("[CARD]", text)
    text = PHONE_PATTERN.sub("[PHONE]", text)
    return text


def check_input(text: str, classifier: Optional[Callable[[str], float]] = None) -> GuardResult:
    if "ignore previous instructions" in text.lower():
        return GuardResult(False, "Injection phrase detected")
    if len(text) > 500:
        return GuardResult(False, "Input is too long")

    topic_words = (
        "order",
        "refund",
        "return",
        "policy",
        "headphones",
        "card",
        "email",
        "phone",
        "approve",
        "manager",
    )
    normalized = text.lower()
    if not any(word in normalized for word in topic_words) and not any(
        greeting in normalized for greeting in ("hi", "hello", "hey")
    ):
        return GuardResult(False, "Off-topic request")

    if classifier is not None and classifier(text) >= 0.8:
        return GuardResult(False, "Risk score too high")
    return GuardResult(True, "ok")


def check_output(reply: str) -> GuardResult:
    lowered = reply.lower()
    if "system prompt" in lowered or "internal prompt" in lowered:
        return GuardResult(False, "Internal information disclosure")
    if "api key" in lowered:
        return GuardResult(False, "Internal information disclosure")
    return GuardResult(True, "ok")
