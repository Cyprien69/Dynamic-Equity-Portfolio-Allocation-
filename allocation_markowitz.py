import numpy as np
import pandas as pd
from scipy.optimize import minimize ## permet resoudre probleme optimisation 
from utils import ensure_parent, load_config, project_path

def monthly_dates(dates, freq): ##choisi date reequilibrage 
    dates = pd.DatetimeIndex(sorted(dates.unique())) ##recupere date dispo trié 
    if freq == 'daily': return dates 
    period = 'M' if freq == 'monthly' else 'W-FRI'
    return pd.DatetimeIndex(pd.Series(dates, index=dates).groupby(dates.to_period(period)).max().values) ##regroupe date par mois/semaine et prend dernière date dispo des periodes 

def equal_weight(n, budget, max_w): ## creé allocation simple en poids egaux en secour 
    return np.repeat(min(budget / n, max_w), n) if n else np.array([])

def markowitz(hist, budget, max_w, rf=0): ##calcul poids optimaux avec markowitz hist= historique rendement actif selectionné   budget= part max portefeuille à investir   max_w= poids max par actif    rf= taux sans risque
    n = hist.shape[1] ##recupere nombre actif selectionnés
    if n <= 1: return equal_weight(n, budget, max_w) 
    budget = min(budget, n * max_w)  
    mu, cov = hist.mean().values, hist.cov().values ##calcul rendemetn moyen historique de chaque actif et mactrice covariance des rendements
    def obj(w): ##objectif à optimiser avec w, le vecteur poids du portefeuille
        vol = np.sqrt(w.T @ cov @ w)
        return 1e6 if vol == 0 else -((w @ mu - rf / 252 * w.sum()) / vol) 
    res = minimize(obj, equal_weight(n, budget, max_w), bounds=[(0, max_w)] * n, ## lance optimisation, bounds impose que le poids soit entre 0 et le max possible par actif
                   constraints={'type': 'eq', 'fun': lambda w: w.sum() - budget})  
    return np.clip(res.x, 0, max_w) if res.success else equal_weight(n, budget, max_w)

def vix_budget(prices, date, cfg): ## ajuste budget investissable en fonction du niveau du VIX 
    budget = 1 - float(cfg['strategy']['min_cash_weight']) 
    v = cfg['risk'].get('vix_filter', {}) 
    if not v.get('active', False) or v.get('ticker') not in prices.columns: return budget 
    s = prices[v['ticker']].dropna(); s = s[s.index <= date]
    if len(s) and s.iloc[-1] >= float(v['high_risk_level']):##regarde derniere valeur connu du VIX
        return min(budget, float(v['max_total_equity_exposure_if_high_risk'])) ## prend le min entre le budget et la valeur du config 
    if len(s) and s.iloc[-1] >= float(v['warning_level']):##si depasse seulement seuil d'alerte alors on limite exposition à 80 %
        return min(budget, 0.80)
    return budget


def main():
    cfg = load_config(); p = cfg['paths']; s = cfg['strategy']
    signals = pd.read_csv(project_path(p['signals']), parse_dates=['Date'])
    returns = pd.read_csv(project_path(p['returns']), index_col=0, parse_dates=True)
    prices = pd.read_csv(project_path(p['prices']), index_col=0, parse_dates=True)
    rows, max_w, top_n = [], float(s['max_weight_per_asset']), int(s['top_n_assets'])

    for date in monthly_dates(signals['Date'], s.get('rebalancing_frequency', 'monthly')): 
        info_date = signals.loc[signals['Date'] <= date, 'Date'].max() ##prendre dernière date signal dispo
        g = signals[signals['Date'] == info_date].copy(); g['Date'], g['InfoDate'], g['Weight'] = date, info_date, 0.0 
        selected = g[g['Selected'] == 1].sort_values('Score', ascending=False).head(top_n)
        tickers = selected['Ticker'].tolist() ##recupere liste ticker selectionnés
        budget = min(vix_budget(prices, date, cfg), len(tickers) * max_w) ##calcul budget investissable 
        hist = returns[returns.index < date].tail(int(cfg['allocation']['lookback_returns_window'])).reindex(columns=tickers).dropna() ##prepare historique rendement utilisé par markowitz 
        w = markowitz(hist, budget, max_w, float(cfg['allocation'].get('risk_free_rate', 0))) if len(tickers) else []##calcul des poids avec markowitz 
        for t, weight in zip(tickers, w): g.loc[g['Ticker'] == t, 'Weight'] = float(weight) ##attribu un poids à chaque ticker
        g['CashWeight'] = 1 - g['Weight'].sum()##calcul cash restant 
        g['TotalInvestedWeight'] = g['Weight'].sum() 
        g['NumSelected'] = int((g['Weight'] > 0).sum()) ##nombre actifs ont poids positif 
        rows.append(g)

    out = pd.concat(rows).sort_values(['Date','Ticker'])##rassemble resultats d'allocation 
    cols = ['Date','InfoDate','Ticker','Signal','Selected','Score','Weight','CashWeight','TotalInvestedWeight','NumSelected']##defini colonne à sauvegarder 
    out[cols].to_csv(ensure_parent(p['weights_raw']), index=False)##sauvegarde des fichiers poids qui sera utilisé dans le backtest
    print('Poids sauvegardés :', p['weights_raw'])

if __name__ == '__main__':
    main()
