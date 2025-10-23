# 📊 Application Streamlit Multi-Pages - Projet Data Science

Application Streamlit avec architecture multi-pages pour présenter un projet de data science/machine learning de manière structurée et professionnelle.

## 🏗️ Architecture du Projet

```
streamlit_app/
│
├── app.py                          # Page d'accueil
├── utils.py                        # Fonctions utilitaires (chargement données)
│
├── pages/                          # Dossier des pages
│   ├── 1_🎯_Contexte.py           # Présentation du projet
│   ├── 2_🔍_Exploration.py        # Analyse exploratoire
│   ├── 3_🤖_Modélisation.py       # Résultats des modèles
│   ├── 4_✅_Conclusion.py         # Synthèse
│   └── 5_🚀_Perspectives.py       # Améliorations futures
│
├── data/                           # Dossier des fichiers Parquet
│   ├── README.md                   # Documentation du dossier data
│   ├── data_exploration.parquet    # (à ajouter)
│   └── model_results.parquet       # (à ajouter)
│
└── README.md                       # Ce fichier
```

## 🚀 Installation et Lancement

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

## 📝 Guide de Personnalisation

### Étape 1 : Ajouter vos données

1. Placez vos fichiers Parquet dans le dossier `data/`
2. Nommez-les selon les conventions (voir `data/README.md`)
3. Les données seront chargées automatiquement

### Étape 2 : Compléter le contenu textuel

Recherchez `**[À compléter avec votre contenu]**` dans chaque page et remplacez par votre contenu.

Pages à compléter :
- `pages/1_🎯_Contexte.py` : Contexte et problématique
- `pages/4_✅_Conclusion.py` : Synthèse des résultats
- `pages/5_🚀_Perspectives.py` : Améliorations futures

### Étape 3 : Intégrer vos visualisations

#### Dans `pages/2_🔍_Exploration.py`

Recherchez les zones marquées :
```python
# ============================================================
# INTÉGRATION DE VOS FONCTIONS DE VISUALISATION ICI
# ============================================================
```

**Exemple d'intégration** :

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

#### Dans `pages/3_🤖_Modélisation.py`

Intégrez vos visualisations dans les tabs :
- Matrice de confusion
- Feature importance
- Courbes d'apprentissage
- Analyse des erreurs

### Étape 4 : Personnaliser le style (optionnel)

Modifiez les emojis et les couleurs dans `st.set_page_config()` de chaque page.

## 🎨 Fonctionnalités Clés

### Chargement Automatique des Données

Les données sont chargées automatiquement via `utils.py` :

```python
from utils import load_data

# Charge un fichier avec cache automatique
df = load_data("data_exploration.parquet")
```

### Cache Intelligent

Toutes les fonctions de chargement utilisent `@st.cache_data` pour :
- ✅ Éviter les rechargements inutiles
- ✅ Améliorer les performances
- ✅ Réduire le temps de réponse

### Navigation Intuitive

- Menu latéral avec icônes
- Organisation logique des pages
- Transitions fluides

## 📊 Intégration de vos Fonctions de Visualisation

### Exemple 1 : Fonction simple

```python
import matplotlib.pyplot as plt
import seaborn as sns

# Votre fonction
def my_plot(df):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(df['col1'], df['col2'])
    ax.set_xlabel('col1')
    ax.set_ylabel('col2')
    return fig

# Dans la page Streamlit
fig = my_plot(df)
st.pyplot(fig)
plt.close()
```

### Exemple 2 : Fonction avec sélection interactive

```python
# Dans la page Streamlit
selected_column = st.selectbox("Choisir une colonne", df.columns)

fig, ax = plt.subplots(figsize=(10, 6))
sns.histplot(data=df, x=selected_column, kde=True, ax=ax)
ax.set_title(f"Distribution de {selected_column}")
st.pyplot(fig)
plt.close()
```

### Exemple 3 : Plusieurs visualisations côte à côté

```python
col1, col2 = st.columns(2)

with col1:
    fig1, ax1 = plt.subplots(figsize=(8, 6))
    # Votre visualisation 1
    sns.boxplot(data=df, y='col1', ax=ax1)
    st.pyplot(fig1)
    plt.close()

with col2:
    fig2, ax2 = plt.subplots(figsize=(8, 6))
    # Votre visualisation 2
    sns.violinplot(data=df, y='col2', ax=ax2)
    st.pyplot(fig2)
    plt.close()
```

## 🔧 Utilitaires Disponibles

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

## 📦 Dépendances

```txt
streamlit>=1.28.0
pandas>=2.0.0
matplotlib>=3.7.0
seaborn>=0.12.0
pyarrow>=14.0.0
```

## 🎯 Checklist Avant Lancement

- [ ] Fichiers Parquet placés dans `data/`
- [ ] Noms des fichiers vérifiés dans les pages
- [ ] Contenu textuel complété (rechercher `[À compléter]`)
- [ ] Fonctions de visualisation intégrées
- [ ] Test de l'application avec `streamlit run app.py`
- [ ] Vérification de toutes les pages
- [ ] Navigation fonctionnelle

## 💡 Conseils

1. **Testez régulièrement** : Lancez l'application après chaque modification
2. **Utilisez les expanders** : Pour organiser le contenu dense
3. **Columns pour la mise en page** : Utilisez `st.columns()` pour des layouts dynamiques
4. **Cache les données** : Toujours utiliser `@st.cache_data` pour les fonctions de chargement
5. **Messages informatifs** : Utilisez `st.info()`, `st.success()`, `st.warning()` pour guider l'utilisateur

## 🐛 Dépannage

### Erreur "Fichier non trouvé"
- Vérifiez que le fichier Parquet est bien dans `data/`
- Vérifiez le nom exact du fichier dans la fonction `load_data()`

### Page vide ou erreur
- Consultez le terminal où Streamlit s'exécute pour voir les erreurs
- Vérifiez les imports en haut des pages

### Performance lente
- Assurez-vous que `@st.cache_data` est utilisé
- Réduisez la taille des données si possible

## 📚 Documentation Streamlit

- [Documentation officielle](https://docs.streamlit.io)
- [Galerie d'exemples](https://streamlit.io/gallery)
- [Cheatsheet](https://docs.streamlit.io/library/cheatsheet)

## 🎉 Prêt à Démarrer !

1. Placez vos fichiers Parquet dans `data/`
2. Complétez le contenu textuel
3. Intégrez vos visualisations
4. Lancez avec `streamlit run app.py`

**Bonne présentation !** 🚀
