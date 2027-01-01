import pytest

from src.metrics import evaluate


def test_missing_or_extra_scores():
    row = dict(call_id="a", turn=1, label=1, total_turns=1)
    with pytest.raises(ValueError):
        evaluate([row], [], 0.5)
    with pytest.raises(ValueError):
        evaluate([], [0.9], 0.5)
