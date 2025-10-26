# 🚀 Démarrage Rapide

## Installation en 3 étapes

### 1️⃣ Créer l'environnement virtuel
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2️⃣ Installer les dépendances
```powershell
pip install -r requirements.txt
```

### 3️⃣ Démarrer l'API
```powershell
python main.py
```

**OU** utiliser le script :
```powershell
.\run_api.ps1
```

## 📊 Accéder à la documentation

Une fois l'API démarrée :

**Swagger UI** : http://localhost:8000/docs

## ✅ Tester l'API

### Avec Swagger UI (le plus simple)

1. Ouvrir http://localhost:8000/docs
2. Cliquer sur `/predict` 
3. Cliquer sur "Try it out"
4. Modifier les valeurs si besoin
5. Cliquer sur "Execute"

### Avec Python

#### 1. Récupérer les valeurs possibles
```python
import requests

# Récupérer les valeurs catégorielles disponibles
response = requests.get("http://localhost:8000/model/categories")
categories = response.json()
print(f"Codes hôtels disponibles: {categories['hotCode']}")
print(f"Types de chambres disponibles: {categories['RoomTypesAgr']}")
```

#### 2. Faire une prédiction
```python
import requests

url = "http://localhost:8000/predict"
data = {
    "hotCode": "0DX",  # Utiliser une valeur de /model/categories
    "RoomTypesAgr": "DOUBLE",  # Utiliser une valeur de /model/categories
    "Duration": 1,
    "Pm": 68.0,
    "Price": 63.0,
    "lead_time": 2,
    "NbEtoiles": 3,  # 1, 2, 3, 4, ou 5
    # ... (voir example_request.json pour tous les champs)
}

response = requests.post(url, json=data)
print(response.json())
```

### Avec le script de test

```powershell
python test_api.py
```

## 🎯 Endpoints principaux

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/` | GET | Page d'accueil |
| `/health` | GET | Vérifier l'état de l'API |
| `/model/info` | GET | Infos sur le modèle |
| `/model/categories` | GET | Valeurs possibles pour hotCode, RoomTypesAgr, etc. |
| `/predict` | POST | Prédiction unique |
| `/predict/batch` | POST | Prédiction multiple |
| `/docs` | GET | Documentation Swagger |

## 🛠️ Personnalisation

### Changer le port

Dans `main.py`, dernière ligne :
```python
port=8000  # Changer ici
```

### Changer le seuil par défaut

Dans l'endpoint `/predict` :
```python
threshold: Optional[float] = 0.5  # Changer ici
```

## ❓ Problèmes courants

### Port déjà utilisé
```powershell
# Utiliser un autre port
uvicorn main:app --port 8001
```

### Modèle non trouvé
Assurez-vous que `../PKL/` contient tous les fichiers nécessaires

### Erreur de module
```powershell
pip install -r requirements.txt
```

---

📖 **Documentation complète** : Voir [README.md](README.md)

