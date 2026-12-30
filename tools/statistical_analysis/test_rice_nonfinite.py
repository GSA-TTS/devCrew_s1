"""Regression tests for non-finite RICE scoring inputs."""

import math

import pandas as pd
import pytest

from rice_scorer import RICEScorer, ValidationError


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("reach", math.nan),
        ("confidence", math.nan),
        ("effort", math.nan),
        ("effort", math.inf),
    ],
)
def test_calculate_rejects_nonfinite_value(field, value):
    inputs = {"reach": 100, "impact": 2.0, "confidence": 80, "effort": 4}
    inputs[field] = value
    with pytest.raises(ValidationError, match=field.capitalize()):
        RICEScorer().calculate(**inputs)


@pytest.mark.parametrize("field", ["reach", "confidence", "effort"])
def test_score_dataframe_rejects_nonfinite_row(field):
    rows = [
        {"reach": 100, "impact": 2.0, "confidence": 80, "effort": 4},
        {"reach": 90, "impact": 1.0, "confidence": 70, "effort": 2},
    ]
    rows[1][field] = math.nan
    with pytest.raises(ValidationError, match=field.capitalize()):
        RICEScorer().score_dataframe(pd.DataFrame(rows))


@pytest.mark.parametrize("field", ["reach", "impact", "confidence"])
@pytest.mark.parametrize("value", [math.nan, math.inf])
def test_rejects_nonfinite_weight(field, value):
    with pytest.raises(ValidationError, match=f"Weight for {field}"):
        RICEScorer(weights={field: value})


def test_finite_inputs_still_score():
    scorer = RICEScorer(weights={"reach": 2.0})
    assert scorer.calculate(100, 2.0, 80, 4).score == 80
    result = scorer.score_dataframe(
        pd.DataFrame([{"reach": 100, "impact": 2.0, "confidence": 80, "effort": 4}])
    )
    assert result["score"].tolist() == [80]
