"""Division VII: Risk Analytics.

Value at risk, expected shortfall and drawdown.
"""

from ._inherited.level08_portfolio_risk import (
    parametric_var,
    parametric_es,
    max_drawdown,
)

NUMERAL = "VII"
TITLE = "Risk Analytics"
__all__ = [
    "parametric_var",
    "parametric_es",
    "max_drawdown",
]
