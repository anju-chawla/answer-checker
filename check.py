"""Deterministic sentence-level support checker for short policy answers."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path


SUPPORTED_THRESHOLD = 0.75
PARTIAL_THRESHOLD = 0.40

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "have", "in", "is", "it", "of", "on", "or", "that", "the",
    "their", "this", "to", "was", "were", "with",
}

# Match numeric values and common written number words, including simple
# quantities such as "two weeks" and "thirty days".
NUMBER_PATTERN = re.compile(
    r"(?<!\w)(?:\$\s*)?\d+(?:[,.]\d+)*(?:\s*%|\s*(?:dollars?|days?|weeks?|months?|years?))?"
    r"|\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|"
    r"thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ClaimResult:
    claim: str
    verdict: str
    reference_sentence: str
    overlap_score: float


def split_sentences(text: str) -> list[str]:
    """Split on sentence-ending punctuation and discard empty fragments."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part.strip()]


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {word for word in words if word not in STOP_WORDS}


def _overlap(claim: str, reference_sentence: str) -> float:
    claim_tokens = _tokens(claim)
    if not claim_tokens:
        return 0.0
    return len(claim_tokens & _tokens(reference_sentence)) / len(claim_tokens)


def _has_unmatched_number(claim: str, reference_sentence: str) -> bool:
    claim_numbers = {match.group(0).lower().replace(" ", "") for match in NUMBER_PATTERN.finditer(claim)}
    reference_numbers = {
        match.group(0).lower().replace(" ", "")
        for match in NUMBER_PATTERN.finditer(reference_sentence)
    }
    return not claim_numbers.issubset(reference_numbers)


def check_answer(reference: str, answer: str) -> list[ClaimResult]:
    """Return a support verdict and best reference match for each answer sentence."""
    reference_sentences = split_sentences(reference)
    results: list[ClaimResult] = []
    for claim in split_sentences(answer):
        if reference_sentences:
            best = max(reference_sentences, key=lambda sentence: _overlap(claim, sentence))
            score = _overlap(claim, best)
        else:
            best, score = "", 0.0

        has_unmatched_number = _has_unmatched_number(claim, best)
        if has_unmatched_number:
            verdict = "UNSUPPORTED"
        elif score >= SUPPORTED_THRESHOLD:
            verdict = "SUPPORTED"
        elif score >= PARTIAL_THRESHOLD:
            verdict = "PARTIAL"
        else:
            verdict = "UNSUPPORTED"
        results.append(ClaimResult(claim, verdict, best, score))
    return results


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print("Usage: python check.py <reference_file> <answer_file>", file=sys.stderr)
        return 2
    try:
        reference = Path(args[0]).read_text(encoding="utf-8")
        answer = Path(args[1]).read_text(encoding="utf-8")
    except OSError as error:
        print(f"Error reading input: {error}", file=sys.stderr)
        return 2

    for result in check_answer(reference, answer):
        print(
            f"{result.verdict} (overlap={result.overlap_score:.2f}) | "
            f"Claim: {result.claim} | Best match: {result.reference_sentence}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
