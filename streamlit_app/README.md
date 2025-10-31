# Application Streamlit Multi-Pages - Projet Data Science

Application Streamlit avec architecture multi-pages pour présenter un projet de data science/machine learning de manière structurée et professionnelle.

## Architecture du Projet

```
streamlit_app/
│
├── app.py                          # Page d'accueil
├── utils.py                        # Fonctions utilitaires (chargement données)
│
├── pages/                          # Dossier des pages
│   ├── 1_Contexte.py           # Présentation du projet
│   ├── 2_Exploration.py        # Analyse exploratoire
│   ├── 3_Modélisation.py       # Résultats des modèles
│   ├── 4_Prédiction.py         # Prédiction Test
│   └─── 5_Conclusion.py       # Synthèse & Améliorations futures
│
├── data/                                       # Dossier des fichiers Parquet & Modèles
│   ├── README.md                               # Documentation du dossier data
│   ├── config.toml                             # 
│   ├── data_exploration.parquet                #
│   ├── DataCompleteExactFiltered_H22.parquet   # 
│   ├── models_comparison.parquet               #
│   ├── phase1_search_results.parquet           #
│   ├── phase2_search_results.parquet           # 
│   ├── Test_ExactFiltered_H22.parquet          # 
│   ├── Train_ExactFiltered_H22.parquet         # 
│   ├── models                                  # Dossier des modèles (joblib)
│       ├── background_wf.joblib
│       ├── feature_columns.joblib
│       ├── label_encoders.joblib
│       ├── model_annulation_hotel.joblib       # https://drive.google.com/file/d/1kevymo55nPki-A-7tiHc3pfcn8qhzdaw/view?usp=share_link
│       ├── model_rf.joblib                     # https://drive.google.com/file/d/1kevymo55nPki-A-7tiHc3pfcn8qhzdaw/view?usp=share_link
│       ├── one_hot_encoders.joblib
│       ├── scaler.joblib
│       ├── selected_cols.joblib
│       ├── selector_skb.joblib
│       ├── shap_explainer.joblib               # https://drive.google.com/file/d/1kevymo55nPki-A-7tiHc3pfcn8qhzdaw/view?usp=share_link
│       ├── shap_values.joblib



│
└── README.md                       # Ce fichier
```

## Installation et Lancement

### 1. Prérequis

```bash
pip install -r requirements.txt
```

Ou manuellement :
```bash
pip install streamlit pandas matplotlib seaborn
```

### 2. Placer vos données

Copiez vos fichiers Parquet dans le dossier `data/`. Consultez `data/README.md` pour plus de détails.

### 3. Lancer l'application

```bash
streamlit run app.py
```

L'application s'ouvrira automatiquement dans votre navigateur à l'adresse `http://localhost:8501`

## Guide de Personnalisation

### Étape 1 : Ajouter vos données

1. Placez vos fichiers Parquet dans le dossier `data/`
2. Nommez-les selon les conventions (voir `data/README.md`)
3. Les données seront chargées automatiquement

### Étape 2 : Compléter le contenu textuel

Pages à compléter :
- `pages/1_Contexte.py` : Contexte et problématique
- `pages/4_Conclusion.py` : Synthèse des résultats
- `pages/5_Perspectives.py` : Améliorations futures

### Étape 3 : Intégrer vos visualisations

#### Dans `pages/2_Exploration.py`


```python
# Votre fonction de visualisation existante
import matplotlib.pyplot as plt
import seaborn as sns

def plot_distribution(df, column):
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.histplot(data=df, x=column, kde=True, ax=ax)
    ax.set_title(f"Distribution de {column}")
    return fig, ax

# Dans la page Streamlit
fig, ax = plot_distribution(df, "votre_colonne")
st.pyplot(fig)
plt.close()
```

#### Dans `pages/3_Modélisation.py`

Intégrez vos visualisations dans les tabs :
- Matrice de confusion
- Feature importance
- Courbes d'apprentissage
- Analyse des erreurs

### Étape 4 : Personnaliser le style 

Modifiez les emojis et les couleurs dans `st.set_page_config()` de chaque page.

## Fonctionnalités Clés

### Chargement Automatique des Données

Les données sont chargées automatiquement via `utils.py` :

```python
from utils import load_data

# Charge un fichier avec cache automatique
df = load_data("data_exploration.parquet")
```

### Cache Intelligent

Toutes les fonctions de chargement utilisent `@st.cache_data` pour :
- Éviter les rechargements inutiles
- Améliorer les performances
- Réduire le temps de réponse

### Navigation Intuitive

- Menu latéral avec icônes
- Organisation logique des pages
- Transitions fluides


## Utilitaires Disponibles

### Fonctions dans `utils.py`

```python
# Charger un fichier
load_data(filename)

# Charger plusieurs fichiers
load_multiple_data(filenames_list)

# Obtenir des infos sur un DataFrame
get_data_info(df)

# Afficher des infos dans Streamlit
display_data_info(df, title="Mon DataFrame")
```

## Dépendances

```txt
streamlit>=1.28.0
pandas>=2.0.0
matplotlib>=3.7.0
seaborn>=0.12.0
pyarrow>=14.0.0
```

## Checklist Avant Lancement

- [ ] Fichiers Parquet placés dans `data/`
- [ ] Noms des fichiers vérifiés dans les pages
- [ ] Fonctions de visualisation intégrées
- [ ] Test de l'application avec `streamlit run app.py`
- [ ] Vérification de toutes les pages
- [ ] Navigation fonctionnelle

##  Prêt à Démarrer !

1. Placez vos fichiers Parquet dans `data/`
2. Complétez le contenu textuel
3. Intégrez vos visualisations
4. Lancez avec `streamlit run app.py`

