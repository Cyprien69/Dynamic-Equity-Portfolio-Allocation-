import json
import numpy as np
import pandas as pd
from metrics import compute_metrics
from utils import ensure_parent, load_config, project_path

def main():

    cfg = load_config()
    p = cfg['paths']
    prices = pd.read_csv(project_path(p['prices']), index_col=0, parse_dates=True)
    hist = pd.read_csv(project_path(p['portfolio_history']), parse_dates=['Date'])
    preferred = ['SPY', 'CSPX.L', '^GSPC']
    ticker = next((t for t in preferred if t in prices.columns), prices.columns[0])
    px = prices[ticker].dropna()
    px = px[(px.index >= hist['Date'].min()) & (px.index <= hist['Date'].max())] # garde uniquement la période du backtest
    r = np.log(px / px.shift(1)).fillna(0)
    equity = np.exp(r.cumsum())

    bench = pd.DataFrame({'Date': equity.index, 'BenchmarkTicker': ticker, 'GrossReturn': r,    # Construit un DataFrame benchmark
                          'Turnover': 0.0, 'TransactionCost': 0.0, 'NetReturn': r,
                          'CashWeight': 0.0, 'EquityCurve': equity, 'BenchmarkEquity': equity})
    
    bench.to_csv(ensure_parent(p['benchmark_history']), index=False)
    m = compute_metrics(bench, float(cfg['allocation'].get('risk_free_rate', 0))) # Calcule les métriques du benchmark
    m['benchmark_ticker'] = ticker
    
    with open(ensure_parent(p['benchmark_metrics']), 'w', encoding='utf-8') as f: json.dump(m, f, indent=2)
    print('Benchmark :', ticker)

if __name__ == '__main__':
    main()
