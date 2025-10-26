# 📸 Aperçu de la Documentation Swagger

## Comment `price_ratio_median` apparaît dans Swagger UI

### 1️⃣ Dans le schéma de requête `/predict`

Quand vous cliquez sur **POST /predict** → **Try it out**, vous voyez :

```
┌─────────────────────────────────────────────────────────────────────┐
│  Request body                                                        │
│  application/json                                                     │
│                                                                       │
│  ReservationInput                                                     │
│  ─────────────────────────────────────────────────────────────────  │
│                                                                       │
│  hotCode *                  string                                   │
│    Code identifiant de l'hôtel (19 valeurs possibles)               │
│    Example: "0DX"                                                    │
│    Enum: [ 0DX, 0GW, 1H3, 1I3, 2RI, ... ]                          │
│                                                                       │
│  ...                                                                 │
│                                                                       │
│  CompPrixMedian_median *    number                                   │
│    Prix médian concurrent (€)                                        │
│    Example: 59                                                       │
│                                                                       │
│  price_ratio_median *       number                                   │
│    Ratio de prix = Price / CompPrixMedian                           │
│    (<1: moins cher, =1: même prix, >1: plus cher que concurrents)  │
│    Example: 1.07                                                     │
│    Constraints:                                                      │
│      • exclusiveMinimum: 0                                          │
│                                                                       │
│  Duration *                 integer                                  │
│    Durée du séjour (nuits)                                          │
│    Example: 1                                                        │
│    Constraints:                                                      │
│      • minimum: 1                                                    │
│                                                                       │
│  ...                                                                 │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
```

### 2️⃣ Dans la section "Schemas" en bas de page

```
┌─────────────────────────────────────────────────────────────────────┐
│  Schemas                                                              │
│                                                                       │
│  ▼ ReservationInput                                                   │
│    Schéma pour les données d'entrée d'une réservation               │
│                                                                       │
│    {                                                                  │
│      "hotCode": "0DX",                                               │
│      "RoomTypesAgr": "DOUBLE",                                       │
│      "CompPrixMedian_median": 59,                                    │
│      "price_ratio_median": 1.07,        ← Exemple visible ici       │
│      "Duration": 1,                                                  │
│      "Pm": 68,                                                       │
│      ...                                                             │
│    }                                                                  │
│                                                                       │
│    Properties:                                                        │
│                                                                       │
│    price_ratio_median *      number                                  │
│      title: Price Ratio Median                                       │
│      description: Ratio de prix = Price / CompPrixMedian            │
│                   (<1: moins cher, =1: même prix,                   │
│                    >1: plus cher que concurrents)                   │
│      example: 1.07                                                   │
│      exclusiveMinimum: 0                                             │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
```

### 3️⃣ Quand on clique sur "Try it out"

Le formulaire de test apparaît avec les valeurs pré-remplies :

```
┌─────────────────────────────────────────────────────────────────────┐
│  Request body                                                        │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ {                                                             │   │
│  │   "hotCode": "0DX",                                          │   │
│  │   "RoomTypesAgr": "DOUBLE",                                  │   │
│  │   "CompPrixMedian_median": 59,                               │   │
│  │   "price_ratio_median": 1.07,  ← Modifiable                 │   │
│  │   "Duration": 1,                                             │   │
│  │   "Pm": 68,                                                  │   │
│  │   "Price": 63,                                               │   │
│  │   ...                                                         │   │
│  │ }                                                             │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                       │
│  [Execute]                                                            │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
```

### 4️⃣ Si vous entrez une valeur invalide (≤ 0)

Swagger affichera une erreur de validation :

```
┌─────────────────────────────────────────────────────────────────────┐
│  Response                                                             │
│                                                                       │
│  Code: 422  Unprocessable Entity                                     │
│                                                                       │
│  {                                                                    │
│    "detail": [                                                       │
│      {                                                               │
│        "loc": ["body", "price_ratio_median"],                       │
│        "msg": "Input should be greater than 0",                     │
│        "type": "greater_than",                                       │
│        "ctx": {                                                      │
│          "gt": 0                                                     │
│        }                                                             │
│      }                                                               │
│    ]                                                                 │
│  }                                                                    │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Pour voir l'interface réelle

### Étape 1 : Lancer l'API
```powershell
cd models/Api
python main.py
```

### Étape 2 : Ouvrir Swagger UI
Accédez à : **http://localhost:8000/docs**

### Étape 3 : Explorer la documentation
- Cliquez sur **POST /predict**
- Cliquez sur **Try it out**
- Regardez le champ `price_ratio_median`
- Modifiez la valeur et testez

### Étape 4 : Tester la validation
- Essayez avec `price_ratio_median = -1` → Erreur 422
- Essayez avec `price_ratio_median = 0` → Erreur 422
- Essayez avec `price_ratio_median = 0.5` → ✅ OK (moins cher que concurrents)
- Essayez avec `price_ratio_median = 1.5` → ✅ OK (plus cher que concurrents)

---

## 📝 Avantages de cette documentation

✅ **Description complète** : La formule est visible directement dans Swagger  
✅ **Validation automatique** : Impossible d'envoyer une valeur ≤ 0  
✅ **Exemple pré-rempli** : 1.07 est déjà dans le formulaire  
✅ **Interprétation claire** : L'utilisateur comprend la signification  
✅ **Type strict** : Seulement des nombres décimaux acceptés  

---

## 🔗 Documentation complète

Pour plus d'informations sur toutes les variables :
- **[VARIABLES_GUIDE.md](VARIABLES_GUIDE.md)** : Guide complet avec formules
- **[README.md](README.md)** : Documentation API complète
- **[QUICKSTART.md](QUICKSTART.md)** : Démarrage rapide

