import subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    ('Data Loader', 'data_loader.py'),
    ('Feature Engineering', 'feature_engineering.py'),  
    ('Target Builder', 'target_builder.py'),
    ('Random Forest', 'model_rf.py'),
    ('Hybrid Signals', 'signals.py'),
    ('Allocation Markowitz', 'allocation_markowitz.py'),
    ('Backtest', 'backtest_engine.py'),
    ('Metrics', 'metrics.py'),
    ('Market Benchmark', 'benchmark.py'),
    ('Momentum Benchmark', 'momentum_benchmark.py'),
]

def main():
    print('===== DÉMARRAGE DU PIPELINE =====')
    start = time.time()
    for name, script in STEPS:
        print(f'\n===== {name} =====')
        subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT, check=True)
    print(f'\n===== PIPELINE TERMINÉ en {time.time() - start:.1f}s =====')
    
    print('\n===== LANCEMENT DU DASHBOARD =====')
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "dashboard.py"], cwd=ROOT, check=True)
    except KeyboardInterrupt:
        print("\nDashboard arrêté.")

if __name__ == '__main__':
    main()
