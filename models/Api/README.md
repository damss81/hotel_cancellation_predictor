# 🏨 API Prédiction d'Annulation Hôtelière

API REST construite avec **FastAPI** pour prédire le risque d'annulation de réservations hôtelières.

## 📚 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** : Démarrage rapide en 3 étapes
- **[VARIABLES_GUIDE.md](VARIABLES_GUIDE.md)** : 📊 **Guide complet des variables** (formules, exemples, importance)
- **[SWAGGER_PREVIEW.md](SWAGGER_PREVIEW.md)** : 📸 Aperçu de l'interface Swagger UI
- **[CHANGELOG.md](CHANGELOG.md)** : Historique des versions
- **Swagger UI** : http://localhost:8000/docs (après démarrage)

## 📋 Prérequis

- Python 3.8+
- Le modèle entraîné dans `../PKL/`

## 🚀 Installation

### 1. Créer un environnement virtuel

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

## ▶️ Démarrage de l'API

### Méthode 1 : Avec Python

```bash
python main.py
```

### Méthode 2 : Avec Uvicorn

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Méthode 3 : Avec le script PowerShell

```powershell
.\run_api.ps1
```

## 📊 Documentation Interactive (Swagger)

Une fois l'API démarrée, accédez à :

- **Swagger UI** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc
- **Health Check** : http://localhost:8000/health

## 🔌 Endpoints

### 1. Page d'accueil
```
GET /
```

### 2. Health Check
```
GET /health
```
Vérifie l'état de l'API et du modèle.

### 3. Informations du modèle
```
GET /model/info
```
Retourne les métadonnées et performances du modèle.

### 4. Valeurs catégorielles disponibles
```
GET /model/categories
```
Retourne les valeurs possibles pour les variables catégorielles :
- **hotCode** : 19 codes hôtels disponibles
- **RoomTypesAgr** : 9 types de chambres
- **NbEtoiles** : 1 à 5 étoiles
- **RoomCount** : 0, 1, ou 2 chambres

⚠️ **Important** : Ces valeurs sont OBLIGATOIRES pour faire une prédiction. L'API validera automatiquement que les valeurs fournies sont dans ces listes.

### 5. Prédiction unique
```
POST /predict?threshold=0.5
```
Prédit le risque d'annulation pour une réservation.

### 6. Prédiction batch
```
POST /predict/batch?threshold=0.5
```
Traite plusieurs réservations en une seule requête (max 100).

## 🧪 Tester l'API

### Avec le script d'exemple complet

```bash
python example_usage.py
```
Ce script démontre :
- La récupération des valeurs catégorielles disponibles
- L'utilisation de ces valeurs dans une prédiction
- La validation automatique des valeurs par l'API

### Avec le script de test

```bash
python test_api.py
```
Ce script exécute tous les tests automatiques de l'API.

### Avec l'interface Swagger

1. Ouvrez http://localhost:8000/docs
2. Cliquez sur l'endpoint `/predict`
3. Cliquez sur "Try it out"
4. Modifiez les valeurs d'exemple
5. Cliquez sur "Execute"

## 📁 Structure du projet

```
models/Api/
├── main.py              # Application FastAPI principale
├── schemas.py           # Schémas Pydantic (validation)
├── model_loader.py      # Chargeur de modèle et préprocesseur
├── requirements.txt     # Dépendances Python
├── example_request.json # Exemple de requête
├── test_api.py         # Script de test
├── run_api.ps1         # Script de démarrage PowerShell
├── .gitignore          # Fichiers à ignorer
├── README.md           # Documentation (ce fichier)
└── QUICKSTART.md       # Guide de démarrage rapide
```

## ⚙️ Configuration

### Modifier le port

Dans `main.py`, ligne finale :
```python
uvicorn.run(
    "main:app",
    host="0.0.0.0",
    port=8000,  # Changer ici
    reload=True
)
```

### Modifier le seuil par défaut

Dans `main.py`, endpoint `/predict` :
```python
threshold: Optional[float] = 0.5  # Changer ici
```

## 🐛 Dépannage

### Erreur "Modèle non chargé"

1. Vérifiez que le modèle existe dans `../PKL/`
2. Vérifiez les fichiers requis :
   - `random_forest_model.pkl`
   - `scaler.pkl`
   - `one_hot_encoders.pkl`
   - `label_encoders.pkl`
   - `feature_columns.pkl`
   - `api_metadata.json`

### Port déjà utilisé

```bash
# Changer le port dans main.py ou utiliser :
uvicorn main:app --port 8001
```

## 📈 Performance

- **Prédiction unique** : ~10-50ms
- **Batch (100 réservations)** : ~1-2s

## 📞 Support

Pour toute question ou problème, contactez l'équipe E-Axess.

---

**Version** : 1.0.0  
**Date** : Janvier 2025

