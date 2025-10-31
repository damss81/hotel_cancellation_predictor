# Projet Revenue Pilot (ex EAXESS) - Prédiction d'Annulations de Réservations Hôtelières

**Projet DataScientest - Cohorte JANV2025 Format Continu**

Mathieu De Boisvilliers • Karim Saci • Damien Ségur • Jean Vallet

## Contexte

Ce projet a été réalisé dans le cadre d'un partenariat avec **Revenue Pilot** (ex E-axess - groupe Septeo), éditeur du logiciel de revenue management **Revenue Pilot** pour l'hôtellerie. L'objectif est de développer un modèle de machine learning capable de prédire les annulations de réservations hôtelières afin d'optimiser les stratégies de revenue management.

### Problématique Métier

- **Impact financier**: Pertes de revenu importantes si les annulations ne sont pas anticipées
- **Besoin**: Prédire les annulations à l'avance pour permettre aux Revenue Managers de:
  - Réagir de manière proactive (relances clients, réouverture de l'inventory)
  - Optimiser l'overbooking stratégique
  - Maximiser le RevPAR (Revenue Per Available Room)

## Dataset

- **Source**: 22 hôtels clients Revenue Pilot
- **Volume**: ~4.6 Go de données
- **Taux d'annulation observé**: 21%
- **Features**: Données de réservations, événements locaux, concurrence, météo

## Modèle Retenu

- **Algorithme**: Random Forest avec sélection de features (SelectKBest)
- **Performance**: F1-Score de 50.7% (meilleur parmi 8 modèles comparés)
- **Seuil technique F1-optimal**: 0.473
- **Recall**: 58%
- **Precision**: 45%
- **Interprétabilité**: SHAP values pour explicabilité des prédictions

### Features Principales

- Lead Time (délai entre réservation et séjour)
- Politique de flexibilité (Flex/Non-Flex)
- Durée du séjour
- Nature de la réservation (groupe/individuel)

## Structure du Projet

```
JAN25_EAXESS/
├── notebooks/                          # Notebooks Jupyter du pipeline ML
│   ├── RawDataProcessing/             # Preprocessing des données brutes
│   ├── EAD/                           # Analyse exploratoire des données
│   ├── PreparationML/                 # Préparation pour le machine learning
│   ├── Modelisation_RF/               # Modélisation Random Forest
│   └── Comparaison des modèles/       # Benchmarking de 8 modèles
├── streamlit_app/                     # Application web de présentation
│   ├── app.py                         # Page d'accueil
│   ├── pages/
│   │   ├── 1_Contexte.py             # Contexte métier et dataset
│   │   ├── 2_Exploration.py          # Analyse exploratoire
│   │   ├── 3_Modélisation.py         # Résultats et métriques
│   │   ├── 4_Prédiction.py           # Démo prédiction
│   │   └── 5_Conclusion.py           # Recommandations et roadmap
│   ├── utils.py                       # Fonctions utilitaires
│   ├── data/                          # Données pour l'application Streamlit
│   └── requirements.txt               # Dépendances spécifiques Streamlit
├── Api/                               # API FastAPI pour prédictions
│   ├── main.py                        # Point d'entrée API
│   ├── models.py                      # Modèles Pydantic pour validation
│   ├── prediction_service.py          # Service de prédiction
│   ├── models/                        # Modèles ML entraînés et préprocesseurs
│   │   ├── model_annulation_hotel.joblib    # Modèle Random Forest
│   │   ├── scaler.joblib              # Scaler pour normalisation
│   │   ├── label_encoders.joblib      # Encodeurs de labels
│   │   ├── one_hot_encoders.joblib    # Encodeurs one-hot
│   │   └── feature_columns.joblib     # Colonnes de features
│   ├── Dockerfile                     # Configuration Docker
│   ├── requirements.txt               # Dépendances API
│   ├── test_api.py                    # Tests de l'API
│   ├── example_reservation.json       # Exemple de requête
│   ├── start_server.sh                # Script de démarrage (Linux/Mac)
│   ├── start_server.bat               # Script de démarrage (Windows)
│   └── README.md                      # Documentation API
├── data/                              # Données traitées
│   └── processed/                     # Données préparées pour le ML
│       ├── train_prepared.parquet     # Données d'entraînement
│       └── test_prepared.parquet      # Données de test
├── biblio/                            # Documentation et bibliographie
├── Rapport/                           # Rapport du projet
│   └── Rapport Revenue Pilot (ex EAXESS).pdf
├── requirements.txt                   # Dépendances Python principales
├── pyproject.toml                     # Configuration projet (uv)
├── environment.yml                    # Environnement Conda
└── uv.lock                            # Lock file pour uv

```

## Installation

### Prérequis

- Python 3.12 ou supérieur
- Git pour cloner le projet

### Option 1: Installation avec uv (recommandé - plus rapide)
```bash
# Cloner le projet
gh repo clone DataScientest-Studio/JAN25_EAXESS
# Ou avec git classique:
# git clone https://github.com/DataScientest-Studio/JAN25_EAXESS.git

cd JAN25_EAXESS

# Installer uv (uniquement la première fois)
pip install uv

# Créer l'environnement et installer les dépendances
uv venv
source .venv/bin/activate  # Linux/Mac
# ou sur Windows: .venv\Scripts\activate

uv pip install -r requirements.txt
```

### Option 2: Installation avec pip standard
```bash
# Cloner le projet
gh repo clone DataScientest-Studio/JAN25_EAXESS
# Ou avec git classique:
# git clone https://github.com/DataScientest-Studio/JAN25_EAXESS.git

cd JAN25_EAXESS

# Créer un environnement virtuel
python -m venv .venv

# Activer l'environnement
source .venv/bin/activate  # Linux/Mac
# ou
.venv\Scripts\activate     # Windows

# Installer les dépendances
pip install -r requirements.txt
```

### Option 3: Installation avec pyproject.toml
```bash
# Cloner le projet
gh repo clone DataScientest-Studio/JAN25_EAXESS
# Ou avec git classique:
# git clone https://github.com/DataScientest-Studio/JAN25_EAXESS.git

cd JAN25_EAXESS

# Créer et activer l'environnement virtuel
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# ou sur Windows: .venv\Scripts\activate

# Installer avec pip (inclut toutes les dépendances du pyproject.toml)
pip install -e .
```

## Utilisation

### Lancer l'Application Streamlit

```bash
cd streamlit_app
streamlit run app.py
```

L'application s'ouvrira automatiquement dans votre navigateur à l'adresse `http://localhost:8501`

L'application présente:
- Le contexte métier et les enjeux
- L'analyse exploratoire des données
- Les résultats de modélisation
- Une démo de prédiction interactive
- Les recommandations pour le déploiement

## Technologies Utilisées

- **Python 3.12**: Langage principal
- **Machine Learning**: scikit-learn, imbalanced-learn, SHAP
- **Data Processing**: pandas, numpy, polars
- **Visualisation**: seaborn, matplotlib, plotly
- **Web**: Streamlit (application de présentation), FastAPI (API prédiction)
- **Notebooks**: Jupyter, duckdb
- **Gestion d'environnement**: conda, uv

## Livrables

1. **Application Streamlit**: Présentation interactive du projet avec 5 pages
2. **Rapport PDF**: Analyse complète et recommandations (70 pages)
3. **Notebooks**: Pipeline complet reproductible (preprocessing → modélisation)

## Documentation

- **Application de présentation**: `streamlit_app/` (présentation interactive pour soutenance)
- **Notebooks commentés**: `notebooks/` (pipeline reproductible avec explications)

## Contact

**Équipe Projet Revenue Pilot (ex-EAXESS) - Cohorte DataScientest JANV2025**
- Mathieu De Boisvilliers
- Karim Saci
- Damien Ségur
- Jean Vallet
