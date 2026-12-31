# Development roadmap

Preliminary plan. "Inherited" describes what the upstream code already offers. "Next" lists candidates, none of which is started. Every item needs a written derivation, tests against an independent reference and a statement of assumptions before it counts as done.

| Area | Inherited coverage | Next candidates |
|---|---|---|
| Probability and statistics | Levels 1 and 2: distributions, standard errors, OLS, multiple testing | Heavy-tailed distributions, bootstrap intervals, estimator properties |
| Bayesian inference | Bayes' rule only | Conjugate models, shrinkage of Sharpe estimates, MCMC diagnostics |
| Econometrics | ADF, cointegration, GARCH (level 5) | HAC standard errors, structural breaks, finite-sample critical values |
| Stochastic calculus | Random walk, GBM, Itô helpers (level 6) | Ornstein-Uhlenbeck, jump diffusion, discretisation error |
| Portfolio optimization | Mean-variance, shrinkage, Kelly (levels 3, 4, 8) | Constraints, risk parity, sensitivity to estimation error |
| Numerical methods | Gradient descent, implied volatility solver | Convergence studies, Monte Carlo variance reduction, finite differences |
| Market microstructure | Spread, impact, VWAP, Avellaneda-Stoikov (level 9) | Queue models, order-flow imbalance, impact calibration |
| Financial machine learning | Walk-forward splits, metrics, HMM (level 10) | Purged cross-validation, leakage tests |
| Risk mathematics | Parametric VaR and ES, drawdown | Historical and Monte Carlo ES, coherence, VaR backtests |
| Statistical research validation | Deflated and probabilistic Sharpe | Reality check, false discovery rate control, pre-registration template |
| Derivatives pricing | Black-Scholes, Greeks, implied volatility (level 7) | Binomial trees, dividends, American options |
| Information theory | None | Entropy, mutual information, the link between Kelly and channel capacity |

## Suggested order

1. **Audit the inherited mathematics**, one level at a time: derive, compare against independent references and record discrepancies.
2. Statistical research validation, since later work depends on it.
3. Probability, Bayesian inference and econometrics.
4. The remaining areas, driven by open research questions.
