import pytest

from src.metrics import pick_threshold


def test_budget_endpoints():
    rows = [{"call_id": "a", "label": 0}]
    assert pick_threshold(rows, [0.5], 1) == 0
    assert 0.5 < pick_threshold(rows, [0.5], 0) < 0.5000001
    with pytest.raises(ValueError):
        pick_threshold([], [])
    with pytest.raises(ValueError):
        pick_threshold(rows, [0.5], -0.1)
