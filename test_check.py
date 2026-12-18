from pathlib import Path

import pytest

from check import check_answer


EXAMPLES = Path(__file__).parent / "examples"


def read_example(name: str) -> str:
    return (EXAMPLES / name).read_text(encoding="utf-8")


def test_supported_example():
    result = check_answer(read_example("refund_policy.txt"), read_example("supported_answer.txt"))
    assert [claim.verdict for claim in result] == ["SUPPORTED"]
    assert result[0].reference_sentence
    assert result[0].overlap_score == 1.0


def test_unsupported_example():
    result = check_answer(read_example("refund_policy.txt"), read_example("unsupported_answer.txt"))
    assert [claim.verdict for claim in result] == ["UNSUPPORTED"]


def test_mixed_example():
    result = check_answer(read_example("refund_policy.txt"), read_example("mixed_answer.txt"))
    assert [claim.verdict for claim in result] == ["SUPPORTED", "UNSUPPORTED"]
    assert result[1].overlap_score >= 0.40


@pytest.mark.xfail(reason="Known failure: token overlap does not reliably account for negation")
def test_negation_known_failure():
    result = check_answer(
        read_example("refund_policy.txt"),
        "Refunds are not available within 30 days of purchase.",
    )
    assert result[0].verdict == "SUPPORTED"
    assert result[0].overlap_score == pytest.approx(0.86)

