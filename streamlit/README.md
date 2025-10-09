# Prédiction des annulations de réservations d'hôtel

Application Streamlit interactive pour l'analyse et la prédiction des annulations de réservations d'hôtel.

## Objectifs

- Prédire la probabilité d'annulation d'une réservation
- Explorer et visualiser les données de réservations
- Identifier les facteurs clés influençant les annulations
- Fournir des recommandations business actionnables

## Structure du projet

```
streamlit/
│
├── app/
│   ├── app.py                      # Application principale
│   │
│   ├── pages/
│   │   ├── Home.py                 # Page d'accueil et contexte
│   │   ├── 01_Exploration.py       # Exploration des données
│   │   ├── 02_Modelisation.py      # Modélisation (à venir)
│   │   ├── 03_Interpretation.py    # Interprétation (à venir)
│   │   └── 04_Impact_business.py   # Impact business (à venir)
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── data_loader.py          # Fonctions de chargement
│   │   └── visuals.py              # Fonctions de visualisation
│   │
│   └── assets/
│       └── README.md               # Instructions pour les assets
│
├── .streamlit/
│   └── config.toml                 # Configuration Streamlit
│
├── requirements.txt                # Dépendances Python
└── README.md                       # Ce fichier
```

##  Installation

### 1. Cloner le projet

```bash
cd streamlit
```

### 2. Créer un environnement virtuel
## attention si c'est sur WSL crééer un répertoire dans ~/ car sinon pip install ne marche pas

```bash
python -m venv venv

# Activer l'environnement
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

## Lancement de l'application

```bash
streamlit run app/app.py
```

L'application sera accessible à l'adresse : `http://localhost:8501`

## Utilisation

1. **Charger les données** : Utilisez le menu latéral pour uploader un fichier `.parquet`
2. **Explorer** : Naviguez vers la page "Exploration" pour analyser les données
3. **Visualiser** : Utilisez les contrôles interactifs pour explorer différentes variables
4. **Analyser** : Consultez les statistiques et graphiques générés

## Format des données attendu

Le fichier `.parquet` contient :

- Une colonne indiquant le statut d'annulation (ex: `is_cancelled`)
- Des variables catégorielles (type d'hôtel, pays, type de client, etc.)
- Des variables numériques (durée du séjour, nombre de guests, prix, etc.)
- Optionnel : colonnes de dates pour l'analyse temporelle

## Fonctionnalités

### Pages implémentées

#### Accueil
- Contexte du projet et objectifs
- Indicateurs clés (KPIs)
- Visualisations d'ensemble
- Aperçu des données

#### Exploration
- Analyse des valeurs manquantes
- Visualisation des variables catégorielles
- Distribution des variables numériques
- Matrice de corrélation
- Analyse de la variable cible

### Pages à venir

- **Modélisation** : Entraînement et évaluation des modèles ML
- **Interprétation** : Analyse SHAP et importance des variables
- **Impact Business** : Simulations et recommandations

## Technologies utilisées

- **Python 3.8+**
- **Streamlit** : Framework web interactif
- **Pandas** : Manipulation de données
- **Plotly** : Visualisations interactives
- **Seaborn/Matplotlib** : Visualisations statistiques
- **Scikit-learn** : Machine learning (à venir)
- **XGBoost/LightGBM** : Algorithmes avancés (à venir)
- **SHAP** : Interprétabilité des modèles (à venir)

## Notes

- L'application détecte automatiquement les colonnes d'annulation et de dates
- Les visualisations s'adaptent au contenu du dataset
- Le thème de couleurs peut être personnalisé dans `.streamlit/config.toml`
- Placez un logo personnalisé dans `app/assets/logo.png` (300x100px recommandé)

## Contribution

Pour ajouter de nouvelles fonctionnalités :

1. Créer de nouvelles fonctions dans `utils/`
2. Ajouter des pages dans `app/pages/`
3. Mettre à jour les dépendances dans `requirements.txt`
4. Documenter les changements

---

**Version** : 1.0.0
**Auteur** : Groupe DSJANV2025-DEBOISVILIIERS-SACIM-SEGUR-VALLET
**Date** : oct 2025
