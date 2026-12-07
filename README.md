# Dynamic Equity Portfolio Allocation | Momentum + Random Forest

**English** | [Français](README.fr.md)

> Final-year project **ESME — Innovative Engineering** (March – June 2026)
> Lana Köll · Cyprien Fau · Maud Royer

**Fully automated** Python tool that downloads market data, detects trends (bullish / neutral / bearish), builds an optimised portfolio and backtests it from 2013 to 2026 (data from 2010), all presented in an **interactive Streamlit dashboard**.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Random%20Forest-F7931E?logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-Markowitz-8CAAE6?logo=scipy&logoColor=white)


**Try the dashboard online:** [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Cyprien69/Dynamic-Equity-Portfolio-Allocation-?quickstart=1)

---

## Problem statement
How can we design an automated tool able to process complex financial data, determine whether an asset is in a bullish, bearish or neutral trend, and derive a robust portfolio allocation from it?

## Backtest results (2013 – 2026)

| Metric | Hybrid strategy | Pure momentum | S&P 500 |
|---|---|---|---|
| Final value (base 1) | × 17.4 | × 19.2 | × 6.2 |
| Annualised return | **23.2%** | 24.0% | 14.2% |
| Annualised volatility | **21.3%** | 25.3% | 16.7% |
| Sharpe ratio | **1.09** | 0.95 | 0.85 |
| Max drawdown | **−29.3%** | −50.6% | −33.7% |

Figures as of June 2026. The dashboard can update the data to today (button in the sidebar), so the figures change slightly over time.

The Random Forest is retrained every year using past data only (walk-forward): every prediction used in the backtest is out-of-sample. The years 2010 – 2012 are only used for the initial training, which is why the backtest starts in 2013.

The Random Forest acts as a **protective filter**: little cost in bull markets, strong reduction of losses during crashes.

## Method

```
yfinance → Features → ML targets → Random Forest → Hybrid signals → Markowitz → Backtest → Dashboard
```

1. **Universe**: 97 assets (global ETFs, US and European equities, VIX as a market context indicator), data since 2010.
2. **Technical features**: 5/20/60/120-day returns, 20/60-day volatility, RSI 14, MACD, ADX 14, position relative to moving averages.
3. **Momentum**: `Score = 0.10·R20 + 0.75·R60 + 0.15·R120`, adjusted for volatility.
4. **Random Forest** (200 trees, depth 6, balanced classes): probability of rise / neutral / fall over 20 days, retrained every year in walk-forward (at least 3 years of history, 20-day gap between end of training and prediction to avoid any leakage). Out-of-sample accuracy: 36% on 3 classes.
5. **Hybrid signal**: `0.75 × momentum + 0.25 × RF` → BUY / HOLD / SELL / NO_POS.
6. **Markowitz allocation**: Sharpe maximisation over 252 days, 5 assets max, 20% max per asset, 5% minimum cash.
7. **Risk management**: invested budget reduced according to the VIX (95% → 80% → 60%), −15% stop-loss, 0.1% transaction costs.

## Streamlit dashboard (5 tabs)

[![Open the dashboard in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Cyprien69/Dynamic-Equity-Portfolio-Allocation-?quickstart=1)

Click the button: GitHub opens an online environment and **launches the dashboard automatically** (GitHub account required). On first launch, the dashboard downloads the data and trains the Random Forest (a few minutes), then the results can be explored. Otherwise, run the Streamlit app from VS Code with the method below.

Locally:
```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

- **Summary**: key metrics, equity curve, comparison with benchmarks
- **Signals**: BUY / HOLD / SELL history per asset
- **Portfolio state**: allocation at a given date
- **Comparison**: hybrid vs pure momentum vs S&P 500
- **Custom portfolio**: users build their own portfolio and compare it with the AI

## Run the project

```bash
git clone https://github.com/Cyprien69/Dynamic-Equity-Portfolio-Allocation-.git
cd Dynamic-Equity-Portfolio-Allocation-
python start.py        # installs missing dependencies, runs the pipeline then the dashboard
```

Or step by step:

```bash
pip install -r requirements.txt
python main.py         # full pipeline + opens the dashboard
```

## Structure

| File | Role |
|---|---|
| `start.py` | Checks / installs libraries then runs `main.py` |
| `main.py` | Pipeline orchestrator |
| `data_loader.py` | Price download (yfinance) |
| `feature_engineering.py` | Technical indicators |
| `target_builder.py` | ML targets (rise / neutral / fall over 20 days) |
| `model_rf.py` | Walk-forward Random Forest and out-of-sample probabilities |
| `signals.py` | Hybrid score and trading signals |
| `allocation_markowitz.py` | Weight optimisation and VIX filter |
| `backtest_engine.py` | Backtest with stop-loss and costs |
| `metrics.py` | Return, volatility, Sharpe, drawdown, VaR / CVaR |
| `benchmark.py`, `momentum_benchmark.py` | S&P 500 and pure momentum benchmarks |
| `dashboard.py` | Streamlit dashboard (runs the pipeline automatically on first launch) |
| `config/config.json` | Asset universe and parameters |
| `docs/Pitch_Portfolio_Equity_v2.pptx` | Project presentation |

## Limitations

- **Universe chosen in 2026**: it contains stocks whose strong rise is known today (NVIDIA, Broadcom, Eli Lilly…) and some were not listed in 2010 (Palantir, Snowflake, Moderna). Performance is therefore probably overestimated compared with a universe fixed at the start of the period.
- **Parameters calibrated on the backtest period** (momentum / RF weights, buy and sell thresholds): risk of overfitting.
- **Hybrid / pure momentum comparison**: pure momentum uses neither Markowitz, nor the VIX filter, nor the stop-loss. The drawdown gap therefore does not come only from the Random Forest.
- **Sharpe ratio without risk-free rate**: deliberate assumption.
- **Simplified execution**: 0.1% fees per transaction, no slippage or taxes; Yahoo Finance data not audited.
- The presentation (`docs/`) shows the results of the first version, before the switch to walk-forward.

## Possible improvements
LSTM / Transformers · universe fixed at the start of the period · broader universe (bonds, crypto) · live execution via broker API.
