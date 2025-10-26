# 📦 Dossier PKL - Modèles et Artefacts

Ce dossier contient tous les modèles entraînés et leurs artefacts associés.

---

## 📁 Contenu

Après l'exécution de `train_model.py`, vous trouverez :

| Fichier | Description | Taille |
|---------|-------------|--------|
| **`random_forest_model.pkl`** | Modèle RandomForest entraîné | ~50 MB |
| **`scaler.pkl`** | StandardScaler pour normaliser les features | ~50 KB |
| **`one_hot_encoders.pkl`** | OneHotEncoders pour variables catégorielles | ~100 KB |
| **`label_encoders.pkl`** | LabelEncoders pour variables ordinales | ~10 KB |
| **`feature_columns.pkl`** | Liste ordonnée des noms de colonnes | ~10 KB |
| **`optimal_threshold.pkl`** | Seuil optimal de décision (optionnel) | ~1 KB |

**Total :** ~50 MB

---

## 🎯 Utilisation

### 1. Entraînement du Modèle

Le script `train_model.py` sauvegarde automatiquement dans ce dossier :

```bash
python train_model.py
```

### 2. Chargement du Modèle

Pour charger le modèle dans votre code Python :

```python
import joblib

# Charger le modèle
model = joblib.load('PKL/random_forest_model.pkl')

# Charger les autres artefacts
scaler = joblib.load('PKL/scaler.pkl')
encoders = joblib.load('PKL/one_hot_encoders.pkl')
feature_columns = joblib.load('PKL/feature_columns.pkl')
```

### 3. Application Streamlit

L'application Streamlit charge automatiquement depuis ce dossier :

```bash
cd streamlit
streamlit run app.py
```

Dans l'interface :
- **Page Training** : Sauvegarde dans `PKL/` par défaut
- **Page Test** : Charge depuis `PKL/` par défaut

---

## 🔄 Gestion des Versions

### Sauvegarder une Version

Si vous voulez garder plusieurs versions du modèle :

```bash
# Créer un dossier daté
mkdir PKL_backup_2025_10_26

# Copier les fichiers
cp PKL/*.pkl PKL_backup_2025_10_26/
```

### Restaurer une Version

```bash
# Copier depuis le backup
cp PKL_backup_2025_10_26/*.pkl PKL/
```

---

## 📊 Paramètres du Modèle

Le modèle RandomForest est entraîné avec :

- **n_estimators** : 500 arbres
- **max_depth** : 82 niveaux
- **min_samples_split** : 40 échantillons
- **max_features** : 'sqrt'
- **criterion** : 'gini'
- **bootstrap** : True
- **random_state** : 42

---

## 🔒 Sécurité

⚠️ **Important** : Ce dossier est ignoré par Git (`.gitignore`)

Les fichiers `.pkl` contiennent :
- Le modèle entraîné (ne doit pas être versionné)
- Les encodeurs (spécifiques aux données d'entraînement)
- Les paramètres de standardisation

**Ne commitez jamais les fichiers .pkl dans Git** car :
- Ils sont trop volumineux
- Ils changent à chaque entraînement
- Ils peuvent contenir des informations sensibles

---

## 🧹 Nettoyage

Pour supprimer tous les modèles :

**Windows :**
```powershell
Remove-Item PKL\*.pkl
```

**Linux/Mac :**
```bash
rm PKL/*.pkl
```

Le fichier `README.md` sera conservé.

---

## 📈 Performance du Modèle

Après l'entraînement, consultez les logs pour voir :

- **Accuracy** : Taux de bonnes prédictions
- **Precision** : Parmi les annulations prédites, combien sont vraies
- **Recall** : Parmi les vraies annulations, combien sont détectées
- **F1-Score** : Moyenne harmonique de Precision et Recall
- **ROC-AUC** : Performance globale

---

## 🔍 Diagnostic

### Vérifier les Fichiers

```python
import os
from pathlib import Path

pkl_dir = Path('PKL')
files = list(pkl_dir.glob('*.pkl'))

print(f"Fichiers trouvés : {len(files)}")
for f in files:
    size_mb = f.stat().st_size / (1024*1024)
    print(f"  {f.name}: {size_mb:.2f} MB")
```

### Inspecter le Modèle

```python
import joblib

model = joblib.load('PKL/random_forest_model.pkl')

print(f"Type: {type(model)}")
print(f"Nombre d'arbres: {model.n_estimators}")
print(f"Profondeur max: {model.max_depth}")
print(f"Features: {model.n_features_in_}")
```

---

## 📚 Documentation Complémentaire

- **`train_model.py`** - Script d'entraînement
- **`streamlit/pages/1_Training.py`** - Interface d'entraînement
- **`streamlit/pages/2_Test.py`** - Interface de test
- **`README.md`** (racine) - Documentation générale

---

**Ce dossier est automatiquement géré par les scripts du projet.** 🚀

