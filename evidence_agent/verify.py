"""Claim-level verification: the part that makes the agent prove itself.

Deterministic and auditable on purpose. A claim is SUPPORTED only when a
quoted source passage covers its content words and every number in the
claim appears in that source. Anything else is UNSUPPORTED and goes to the
failure log — the agent abstains instead of guessing.
"""

from __future__ import annotations

import re

STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "with",
    "is", "are", "was", "were", "be", "been", "by", "at", "as", "it",
    "its", "this", "that", "these", "those", "from", "than", "then",
    "into", "over", "under", "about", "per", "via",
}

_WORD = re.compile(r"[a-z0-9][a-z0-9.\-]*")
_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
_SENTENCE = re.compile(r"[^.!?\n]+[.!?]?")
SUPPORT_THRESHOLD = 0.45


def _stem(word: str) -> str:
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def content_words(text: str) -> set:
    if not text:
        return set()
    return {_stem(w) for w in _WORD.findall(text.lower())
            if w not in STOPWORDS and len(w) > 2}


def numbers_in(text: str) -> set:
    if not text:
        return set()
    return {n.replace(",", ".") for n in _NUMBER.findall(text)}


def _sentences(text: str) -> list:
    protected = re.sub(r"(?<=\w)\.(?=\w)", "\x00", text or "")
    return [s.replace("\x00", ".").strip()
            for s in _SENTENCE.findall(protected) if s.strip()]


def split_claims(answer: str) -> list:
    """Split a draft answer into atomic claim sentences.

    Periods inside numbers (3.5) and domains (api.tokenfactory.nebius.com)
    are protected so they do not fragment a claim.
    """
    if not answer or not answer.strip():
        return []
    claims = []
    for sentence in _sentences(answer):
        sentence = " ".join(sentence.split()).strip(" -*")
        if len(content_words(sentence)) >= 3:
            claims.append(sentence)
    return claims


def support_score(claim: str, source_text: str) -> float:
    """Fraction of the claim's content words covered by the source text."""
    words = content_words(claim)
    if not words:
        return 0.0
    covered = words & content_words(source_text)
    return len(covered) / len(words)


def best_quote(claim: str, source_text: str) -> str:
    """The single source sentence that best covers the claim."""
    sentences = _sentences(source_text)
    if not sentences:
        return ""
    return max(sentences, key=lambda s: support_score(claim, s))[:400]


def verify_claims(claims: list, sources: list, threshold: float = SUPPORT_THRESHOLD) -> list:
    """Verify each claim against every source. Returns verdict dicts."""
    verdicts = []
    for claim in claims or []:
        claim_numbers = numbers_in(claim)
        best = None
        for source in sources or []:
            text = f"{source.get('title', '')}. {source.get('content', '')}"
            score = support_score(claim, text)
            numbers_ok = claim_numbers.issubset(numbers_in(text))
            candidate = {
                "claim": claim,
                "verdict": "supported" if (score >= threshold and numbers_ok) else "unsupported",
                "support_score": round(score, 3),
                "numbers_ok": numbers_ok,
                "source_title": source.get("title", ""),
                "source_url": source.get("url", ""),
                "quote": best_quote(claim, source.get("content", "")),
            }
            if best is None or candidate["support_score"] > best["support_score"]:
                best = candidate
        if best is None:
            best = {
                "claim": claim,
                "verdict": "unsupported",
                "support_score": 0.0,
                "numbers_ok": False,
                "source_title": "",
                "source_url": "",
                "quote": "",
            }
        verdicts.append(best)
    return verdicts
