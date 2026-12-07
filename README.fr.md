# Allocation dynamique d'un portefeuille equity | Momentum + Random Forest

[English](README.md) | **Français**

> Projet de fin d'année **ESME — Innovative Engineering** (mars – Juin 2026)
> Lana Köll · Cyprien Fau · Maud Royer

Outil Python **100 % automatisé** qui télécharge les données de marché, détecte les tendances (haussière / neutre / baissière), construit un portefeuille optimisé et le backteste de 2013 à 2026 (données depuis 2010), le tout restitué dans un **dashboard Streamlit interactif**.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Random%20Forest-F7931E?logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-Markowitz-8CAAE6?logo=scipy&logoColor=white)


**Essayer le dashboard en ligne :** [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Cyprien69/Dynamic-Equity-Portfolio-Allocation-?quickstart=1)

---

##  Problématique
Comment concevoir un outil automatisé capable de traiter des données financières complexes pour déterminer si un actif est en tendance haussière, baissière ou neutre, et en tirer une allocation de portefeuille robuste ?

##  Résultats du backtest (2013 – 2026)

| Indicateur | Stratégie hybride | Momentum pur | S&P 500 |
|---|---|---|---|
| Valeur finale (base 1) | × 17,4 | × 19,2 | × 6,2 |
| Rendement annualisé | **23,2 %** | 24,0 % | 14,2 % |
| Volatilité annualisée | **21,3 %** | 25,3 % | 16,7 % |
| Ratio de Sharpe | **1,09** | 0,95 | 0,85 |
| Max drawdown | **−29,3 %** | −50,6 % | −33,7 % |

Chiffres arrêtés à juin 2026. Le dashboard peut mettre les données à jour jusqu'à aujourd'hui (bouton dans la barre latérale) : les chiffres évoluent donc légèrement avec le temps.

La Random Forest est réentraînée chaque année uniquement sur le passé (walk-forward) : toutes les prédictions utilisées dans le backtest sont hors échantillon. Les années 2010 – 2012 servent seulement à l'entraînement initial, d'où un backtest qui démarre en 2013.

 On se rend compte que la Random Forest agit comme un **filtre de protection** : peu de coût en marché haussier, forte réduction des pertes en krach.
 
##  Méthode

```
yfinance → Features → Targets ML → Random Forest → Signaux hybrides → Markowitz → Backtest → Dashboard
```

1. **Univers** : 97 actifs (ETF mondiaux, actions US et européennes, VIX en indicateur de contexte), données depuis 2010.
2. **Features techniques** : rendements 5/20/60/120 j, volatilité 20/60 j, RSI 14, MACD, ADX 14, position vs moyennes mobiles.
3. **Momentum** : `Score = 0,10·R20 + 0,75·R60 + 0,15·R120`, ajusté par la volatilité.
4. **Random Forest** (200 arbres, profondeur 6, classes équilibrées) : probabilité de hausse / neutre / baisse à 20 jours, réentraînée chaque année en walk-forward (au moins 3 ans d'historique, 20 jours d'écart entre fin d'entraînement et prédiction pour éviter toute fuite). Précision hors échantillon : 36 % sur 3 classes.
5. **Signal hybride** : `0,75 × momentum + 0,25 × RF` → BUY / HOLD / SELL / NO_POS.
6. **Allocation Markowitz** : maximisation du Sharpe sur 252 j, 5 actifs max, 20 % max par actif, 5 % de cash minimum.
7. **Gestion du risque** : budget investi réduit selon le VIX (95 % → 80 % → 60 %), stop-loss à −15 %, coûts de transaction de 0,1 %.

##  Dashboard Streamlit (5 onglets)

[![Ouvrir le dashboard dans GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Cyprien69/Dynamic-Equity-Portfolio-Allocation-?quickstart=1)

 Cliquer sur le bouton : GitHub ouvre un environnement en ligne et **lance le dashboard automatiquement** (compte GitHub requis). Au premier démarrage, le dashboard télécharge les données et entraîne la Random Forest (quelques minutes), puis explorer les résultats. Sinon ouvrir le streamlit via VS Code classique avec la methode ci-dessous.

En local :
```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

- **Synthèse** : métriques clés, courbe de capital, comparaison aux benchmarks
- **Signaux** : historique BUY / HOLD / SELL par actif
- **État du portefeuille** : allocation à une date donnée
- **Comparaison** : hybride vs momentum pur vs S&P 500
- **Portefeuille perso** : l'utilisateur compose son propre portefeuille et le compare à l'IA

##  Lancer le projet

```bash
git clone https://github.com/Cyprien69/Dynamic-Equity-Portfolio-Allocation-.git
cd Dynamic-Equity-Portfolio-Allocation-
python start.py        # installe les dépendances manquantes, lance le pipeline puis le dashboard
```

Ou étape par étape :

```bash
pip install -r requirements.txt
python main.py         # pipeline complet + ouverture du dashboard
```

##  Structure

| Fichier | Rôle |
|---|---|
| `start.py` | Vérifie / installe les bibliothèques puis lance `main.py` |
| `main.py` | Orchestrateur du pipeline |
| `data_loader.py` | Téléchargement des prix (yfinance) |
| `feature_engineering.py` | Indicateurs techniques |
| `target_builder.py` | Cibles ML (hausse / neutre / baisse à 20 j) |
| `model_rf.py` | Random Forest en walk-forward et probabilités hors échantillon |
| `signals.py` | Score hybride et signaux de trading |
| `allocation_markowitz.py` | Optimisation des poids et filtre VIX |
| `backtest_engine.py` | Backtest avec stop-loss et coûts |
| `metrics.py` | Rendement, volatilité, Sharpe, drawdown, VaR / CVaR |
| `benchmark.py`, `momentum_benchmark.py` | Benchmarks S&P 500 et momentum pur |
| `dashboard.py` | Dashboard Streamlit (lance le pipeline automatiquement au premier démarrage) |
| `config/config.json` | Univers d'actifs et paramètres |
| `docs/Pitch_Portfolio_Equity_v2.pptx` | Présentation du projet |

##  Limites

- **Univers choisi en 2026** : il contient des titres dont on connaît aujourd'hui la forte hausse (NVIDIA, Broadcom, Eli Lilly…) et certains n'étaient pas cotés en 2010 (Palantir, Snowflake, Moderna). Les performances sont donc probablement surestimées par rapport à un univers fixé en début de période.
- **Paramètres calibrés sur la période de backtest** (poids momentum / RF, seuils d'achat et de vente) : risque de surapprentissage.
- **Comparaison hybride / momentum pur** : le momentum pur n'utilise ni Markowitz, ni filtre VIX, ni stop-loss. L'écart de drawdown ne vient donc pas uniquement de la Random Forest.
- **Sharpe sans taux sans risque** : hypothèse retenue volontairement.
- **Exécution simplifiée** : 0,1 % de frais par transaction, pas de slippage ni de fiscalité ; données Yahoo Finance non auditées.
- La présentation (`docs/`) montre les résultats de la première version, avant le passage en walk-forward.

##  Perspectives d'améliorations
LSTM / Transformers · univers fixé en début de période · univers élargi (obligations, crypto) · exécution live via API broker.
