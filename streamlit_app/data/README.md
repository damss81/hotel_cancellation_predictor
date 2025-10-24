# Dossier Data

Ce dossier contient tous les fichiers Parquet utilisés par l'application Streamlit.

## Organisation des Fichiers

Placez les fichiers Parquet dans ce dossier selon l'organisation suivante :

### Fichiers pour la page Exploration

- `data_exploration.parquet` : Données principales pour l'analyse exploratoire
- `data_raw.parquet` : Données brutes (optionnel)
- `data_preprocessed.parquet` : Données après preprocessing (optionnel)

### Fichiers pour la page Modélisation

- `model_results.parquet` : Résultats comparatifs des différents modèles
  - Colonnes suggérées : `Modèle`, `Accuracy`, `Precision`, `Recall`, `F1-Score`, `Temps_entrainement`

- `confusion_matrix.parquet` : Matrice de confusion du meilleur modèle (optionnel)

- `feature_importance.parquet` : Importance des features (optionnel)
  - Colonnes suggérées : `feature`, `importance`

- `learning_curves.parquet` : Données pour les courbes d'apprentissage (optionnel)

### Autres Fichiers

Ajoutez ici tout autre fichier Parquet nécessaire pour votre projet.

## Chargement des Données

Les données sont chargées automatiquement au démarrage de chaque page via la fonction `load_data()` du fichier `utils.py`.

### Exemple d'utilisation dans une page :

```python
from utils import load_data

# Charger un fichier
df = load_data("data_exploration.parquet")

# Charger plusieurs fichiers
from utils import load_multiple_data
data = load_multiple_data(["train.parquet", "test.parquet"])
```

## Checklist

- [ ] Placer vos fichiers Parquet dans ce dossier
- [ ] Vérifier les noms des fichiers dans les pages Python
- [ ] Tester le chargement avec `streamlit run app.py`

## Notes

- Les données sont automatiquement mises en cache grâce à `@st.cache_data`
- Pas besoin de menu de chargement : tout est transparent pour l'utilisateur
- Format recommandé : Parquet (optimal pour performances et taille)
- Si un fichier est manquant, un message d'erreur clair sera affiché

## Sécurité

 **Important** : Ne commitez pas de données sensibles dans ce dossier si vous utilisez Git !

Ajoutez dans votre `.gitignore` :
```
data/*.parquet
data/*.csv
```
