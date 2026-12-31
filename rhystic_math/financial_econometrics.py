"""Division III: Financial Econometrics.

Regression, stationarity, cointegration and volatility models.
"""

from ._inherited.level02_statistics import (
    ols_beta,
    ols_beta_one_variable,
    ols_fit,
    correlation,
    r_squared,
)
from ._inherited.level05_time_series import (
    log_returns,
    simple_returns,
    annualize_vol,
    deannualize_vol,
    autocorrelation,
    acf,
    adf_statistic,
    adf_test,
    hedge_ratio,
    spread,
    mackinnon_coint_crit,
    coint_test,
    mean_reversion_speed,
    half_life,
    half_life_from_series,
    garch_next_variance,
    garch_long_run_variance,
    garch_variance_path,
    garch_forecast,
    garch_neg_loglik,
)

NUMERAL = "III"
TITLE = "Financial Econometrics"
__all__ = [
    "ols_beta",
    "ols_beta_one_variable",
    "ols_fit",
    "correlation",
    "r_squared",
    "log_returns",
    "simple_returns",
    "annualize_vol",
    "deannualize_vol",
    "autocorrelation",
    "acf",
    "adf_statistic",
    "adf_test",
    "hedge_ratio",
    "spread",
    "mackinnon_coint_crit",
    "coint_test",
    "mean_reversion_speed",
    "half_life",
    "half_life_from_series",
    "garch_next_variance",
    "garch_long_run_variance",
    "garch_variance_path",
    "garch_forecast",
    "garch_neg_loglik",
]
