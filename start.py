import subprocess
import sys
import importlib

# bibliothèque obligatoire pour que projet fonctionne
REQUIRED_PACKAGES = [
    "numpy",
    "pandas",
    "scipy",
    "yfinance",
    "scikit-learn",
    "streamlit",
    "plotly"
]

def check_and_install_packages(): ##verifie puis telecharge ou pas les biblios
    print("Vérification des bibliothèques requises...")
    for package in REQUIRED_PACKAGES:
        import_name = package
        if package == "scikit-learn":
            import_name = "sklearn"
        
        try:
            importlib.import_module(import_name)
            print(f" {package} est déjà installé.")
        except ImportError:
            print(f" {package} est manquant. Installation en cours...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f" {package} installé avec succès.")

def launch_main():##Lance le main.py pour lancer tout le programme
    print("\n===== LANCEMENT DU PIPELINE PRINCIPAL =====")
    subprocess.run([sys.executable, "main.py"], check=True)

if __name__ == "__main__":
    check_and_install_packages()
    launch_main()