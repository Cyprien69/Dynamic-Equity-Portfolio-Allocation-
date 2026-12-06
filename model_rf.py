import json
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, f1_score ##accuracy mesure proportion de bonne prediction, f1-score evalue qualté modèle sur les différentes classes 
from utils import add_momentum, ensure_parent, get_investable_tickers, load_config, project_path

def split_time(df, ratio): ##separe dataset en train/test dans le temps 
    dates = sorted(df['Date'].unique()) 
    split = dates[int(len(dates) * ratio)]##chosi date separation
    return df[df['Date'] < split], df[df['Date'] >= split], split ## retourne train, test et date de separation 

def add_probas(df, model, imputer, features):##ajoute prediction et proba de la random forest au dataframe
    proba = model.predict_proba(imputer.transform(df[features])) 
    df['Predicted_Trend'] = model.predict(imputer.transform(df[features]))
    df['Prob_Down'], df['Prob_Neutral'], df['Prob_Up'] = 0.0, 0.0, 0.0 
    for i, c in enumerate(model.classes_): 
        if c == -1: df['Prob_Down'] = proba[:, i] ##si classe = -1 alors on met proba dans prob_down
        if c == 0: df['Prob_Neutral'] = proba[:, i]
        if c == 1: df['Prob_Up'] = proba[:, i] 
    df['RFScore'] = df['Prob_Up'] - df['Prob_Down'] 
    return df##retourne le dataframe enrichie avec les proba et le rfscore

def main():
    cfg = load_config(); p = cfg['paths']; m = cfg['model']  
    df = pd.read_csv(project_path(p['ml_dataset']), parse_dates=['Date'])## garde actif investissable
    df = df[df['Ticker'].isin(get_investable_tickers(cfg))].replace([np.inf, -np.inf], np.nan)
    df = add_momentum(df, cfg).dropna(subset=['Target']).copy() ##ajoute le momentumscore et riskadjustedmomentum  
    df['Target'] = df['Target'].astype(int) 
    features = [c for c in cfg['signal']['features_used'] + ['MomentumScore', 'RiskAdjustedMomentum'] if c in df.columns] ## construit variable utilisait par la random forest, 

    train, test, split = split_time(df, float(m.get('train_size', 0.8))) ##separe donnée train/test
    imputer = SimpleImputer(strategy='median') 
    X_train = imputer.fit_transform(train[features]) 
    X_test = imputer.transform(test[features])##prepare donne

    model = RandomForestClassifier( ##creer modele random forest 
        n_estimators=int(m.get('n_estimators', 200)),
        max_depth=m.get('max_depth', 6), 
        min_samples_leaf=int(m.get('min_samples_leaf', 20)), 
        class_weight=m.get('class_weight', 'balanced'),  
        random_state=int(m.get('random_state', 42)) 
    )
    model.fit(X_train, train['Target']) ##entraine le random forest
    pred = model.predict(X_test) ##predit les classes sur la periode test
    scores = {'split_date': str(pd.Timestamp(split).date()),
              'accuracy': float(accuracy_score(test['Target'], pred)), 
              'f1_macro': float(f1_score(test['Target'], pred, average='macro')), 
              'features': features} 

    out = add_probas(df.copy(), model, imputer, features) ## applique modele à tous le dataset
    out.to_csv(ensure_parent(p['ml_probabilities']), index=False) ##sauvegarde fichier contenant proba dans ML 
    with open(ensure_parent(p['model_metrics']), 'w', encoding='utf-8') as f:##ouvre fichier où metriques du model seront sauvegardé
        json.dump(scores, f, indent=2)  
    print('RF accuracy:', round(scores['accuracy'], 4), 'F1:', round(scores['f1_macro'], 4)) ##affiche l'accuracy, le F1 score dans la console
    print('Base nettoyée : inf remplacés, Target vide supprimée, NaN features imputés par médiane.') 

if __name__ == '__main__':
    main()
