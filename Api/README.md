# 🏨 API de Prédiction d'Annulations de Réservations Hôtelières

## 📋 Description

Cette API REST permet de prédire le risque d'annulation de réservations hôtelières en utilisant un modèle de machine learning entraîné. Elle fournit une interface complète avec documentation Swagger/OpenAPI pour une intégration facile.

**Projet**: E-Axess 2025 - Cohorte Datascientist JANV2025  
**Équipe**: Mathieu De Boisvilliers, Karim Saci, Damien Ségur, Jean Vallet

---

## 🚀 Démarrage Rapide

### Prérequis

- Python 3.10 ou supérieur
- Modèle ML entraîné dans `data/models/`
- pip ou conda pour la gestion des dépendances

### Installation

#### 1. Créer un environnement virtuel

**Windows:**
```bash
python -m venv api_env
api_env\Scripts\activate
```

**Linux/Mac:**
```bash
python -m venv api_env
source api_env/bin/activate
```

#### 2. Installer les dépendances

```bash
cd Api
pip install -r requirements.txt
```

#### 3. Vérifier la structure des fichiers

Assurez-vous que les fichiers du modèle sont présents dans `data/models/`:
```
streamlit_app/
├── Api/
│   ├── main.py
│   ├── models.py
│   ├── prediction_service.py
│   ├── requirements.txt
│   └── README.md
└── data/
    └── models/
        ├── model_annulation_hotel.joblib
        ├── scaler.joblib
        ├── one_hot_encoders.joblib
        ├── label_encoders.joblib
        └── feature_columns.joblib
```

### Lancement du serveur

#### Mode Développement (avec rechargement automatique)

```bash
# Depuis le dossier Api/
python main.py
```

Ou avec uvicorn directement:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Mode Production

```bash
# Avec Gunicorn (recommandé pour production)
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Accès à la documentation

Une fois le serveur démarré:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json
- **API Root**: http://localhost:8000/

---

## 📚 Endpoints de l'API

### 🔍 Informations & Santé

#### `GET /`
Point d'entrée principal avec informations sur l'API

#### `GET /health`
Vérifier l'état de santé de l'API et du modèle

**Réponse:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "version": "1.0.0"
}
```

#### `GET /api/v1/model/info`
Obtenir les informations détaillées sur le modèle

**Réponse:**
```json
{
  "model_type": "RandomForestClassifier",
  "features_count": 50,
  "feature_names": ["lead_time", "Flex", "Duration", ...],
  "training_date": null,
  "performance_metrics": null
}
```

### 🎯 Prédictions

#### `POST /api/v1/predict`
Prédire le risque d'annulation pour une réservation

**Paramètres:**
- `reservation` (body, required): Données de la réservation
- `threshold` (query, optional): Seuil de décision (0.0-1.0, défaut: 0.5)

**Exemple de requête:**
```json
{
  "IdResa": "RESA-2025-001234",
  "postcode": "75006",
  "hotCode": "0DX",
  "NbEtoiles": 3,
  "RoomTypesAgr": "DOUBLE",
  "RoomCount": 1,
  "Date_year": 2022,
  "Date_month": 3,
  "Date_day": 1,
  "Date_dayofweek": 1,
  "Date_quarter": 1,
  "Date_is_weekend": false,
  "Duration": 1,
  "lead_time": 2,
  "Price": 63.0,
  "Pm": 68.0,
  "CompPrixMedian_median": 59.0,
  "price_ratio_median": 1.07,
  "Flex": true,
  "Promo": false,
  "Web": true,
  "Direct": false,
  "Corpo": false,
  "Dayuse": false,
  "Groupe": false,
  "Indiv": false,
  "Loisir": false,
  "OTA": false,
  "is_WeekDay": true,
  "is_WeekEndDay": false,
  "is_DayOff": false,
  "is_Holidays": true,
  "is_event": false,
  "is_no_show": false,
  "NbHotel": 1,
  "Dispo": 63,
  "Vendu": 27,
  "OccupationRate": 0.43
}
```

**Exemple de réponse:**
```json
{
  "IdResa": "RESA-2025-001234",
  "prediction": 1,
  "probability": 0.75,
  "confidence": 0.85,
  "risk_level": "Élevé",
  "recommendation": "Risque Élevé d'Annulation: Appliquer une politique d'annulation stricte...",
  "threshold_used": 0.5
}
```

#### `POST /api/v1/predict/batch`
Prédire pour plusieurs réservations (max 100)

**Exemple de requête:**
```json
{
  "reservations": [
    { /* réservation 1 */ },
    { /* réservation 2 */ },
    { /* ... */ }
  ],
  "threshold": 0.5
}
```

**Exemple de réponse:**
```json
{
  "predictions": [
    {
      "IdResa": "RESA-2025-001234",
      "prediction": 1,
      "probability": 0.75,
      "confidence": 0.85,
      "risk_level": "Élevé",
      "recommendation": "...",
      "threshold_used": 0.5
    }
  ],
  "total_processed": 10,
  "high_risk_count": 3
}
```

---

## 🔧 Guide des Champs d'Entrée

### 🆔 Identifiant de Réservation

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles | Contraintes |
|-------|------|-------------|-------------|---------|-------------------|-------------|
| `IdResa` | string | ✅ **OUI** | Identifiant unique de la réservation (obligatoire) | "RESA-2025-001234" | Toute chaîne de caractères non vide | `min_length=1` |

**Notes importantes:**
- Ce champ est **obligatoire** et doit être unique pour chaque réservation
- Il est retourné dans la réponse de prédiction pour traçabilité
- Format recommandé: `"RESA-YYYY-XXXXXX"` ou tout identifiant unique de votre système

---

### 📍 Informations Géographiques

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles | Contraintes |
|-------|------|-------------|-------------|---------|-------------------|-------------|
| `postcode` | string | ✅ **OUI** | Code postal de l'hôtel (5 chiffres) | "75006", "13001", "69001" | Codes postaux français valides (5 chiffres) | `min_length=5`, `max_length=5` |

**Valeurs typiques:** Codes postaux français métropolitains (75001-97400)

---

### 🏨 Informations Hôtel

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles | Contraintes |
|-------|------|-------------|-------------|---------|-------------------|-------------|
| `hotCode` | string | ❌ Optionnel | Code unique de l'hôtel dans le système | "0DX", "H22", "PAR01" | Codes alphanumériques | Optionnel, peut être `null` |
| `NbEtoiles` | int | ✅ **OUI** | Nombre d'étoiles de l'hôtel | 3 | **1, 2, 3, 4, 5** | `ge=1`, `le=5` |

**Valeurs pour `NbEtoiles`:**
- **1**: Une étoile
- **2**: Deux étoiles
- **3**: Trois étoiles (environ 50% des réservations)
- **4**: Quatre étoiles
- **5**: Cinq étoiles

**Note:** Le code hôtel (`hotCode`) est optionnel et peut être utilisé pour le tracking interne.

---

### 🛏️ Type de Chambre

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles | Contraintes |
|-------|------|-------------|-------------|---------|-------------------|-------------|
| `RoomTypesAgr` | string | ✅ **OUI** | Type de chambre réservée | "DOUBLE" | **"DOUBLE"**, **"SINGLE"**, **"SUITE"**, **"TWIN"**, **"OTHER"** | Valeur littérale exacte (case-sensitive) |
| `RoomCount` | int | ✅ **OUI** | Nombre de chambres réservées pour le séjour | 1 | **1 à 10** | `ge=1`, `le=10` |

**Valeurs pour `RoomTypesAgr`:**
- **"DOUBLE"**: Chambre double (environ 80% des réservations) ⭐ **Le plus fréquent**
- **"SINGLE"**: Chambre simple
- **"SUITE"**: Suite
- **"TWIN"**: Chambre avec deux lits simples
- **"OTHER"**: Autre type de chambre

**Note:** Respectez la casse exacte (majuscules) et les guillemets.

---

### 📅 Temporalité

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles | Contraintes |
|-------|------|-------------|-------------|---------|-------------------|-------------|
| `Date_year` | int | ✅ **OUI** | Année de la date d'arrivée de la réservation | 2022, 2023, 2024 | **2020 à 2030** | `ge=2020`, `le=2030` |
| `Date_month` | int | ✅ **OUI** | Mois de la date d'arrivée (1-12) | 3 (mars) | **1 à 12** (1=Janvier, 12=Décembre) | `ge=1`, `le=12` |
| `Date_day` | int | ✅ **OUI** | Jour du mois de la date d'arrivée | 1, 15, 28 | **1 à 31** | `ge=1`, `le=31` |
| `Date_dayofweek` | int | ✅ **OUI** | Jour de la semaine (0=Lundi) | 1 (mardi) | **0 à 6** (0=Lundi, 1=Mardi, 2=Mercredi, 3=Jeudi, 4=Vendredi, 5=Samedi, 6=Dimanche) | `ge=0`, `le=6` |
| `Date_quarter` | int | ✅ **OUI** | Trimestre de l'année | 1 | **1, 2, 3, 4** (1=Jan-Mar, 2=Avr-Jun, 3=Jul-Sep, 4=Oct-Déc) | `ge=1`, `le=4` |
| `Date_is_weekend` | bool | ✅ **OUI** | Indicateur si la date d'arrivée est un week-end | false, true | **true** ou **false** | Booléen |

**Valeurs pour `Date_dayofweek`:**
- **0**: Lundi
- **1**: Mardi
- **2**: Mercredi
- **3**: Jeudi
- **4**: Vendredi
- **5**: Samedi
- **6**: Dimanche

**Valeurs pour `Date_quarter`:**
- **1**: Trimestre 1 (Janvier-Mars)
- **2**: Trimestre 2 (Avril-Juin)
- **3**: Trimestre 3 (Juillet-Septembre)
- **4**: Trimestre 4 (Octobre-Décembre)

**Note:** Toutes ces valeurs doivent être cohérentes entre elles. Par exemple, si `Date_year=2024`, `Date_month=2`, `Date_day=29`, alors `Date_is_weekend` doit refléter si le 29 février 2024 est un week-end.

---

### ⏱️ Durée et Anticipation

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles | Contraintes |
|-------|------|-------------|-------------|---------|-------------------|-------------|
| `Duration` | int | ✅ **OUI** | Durée du séjour en nuits (nombre de nuits) | 1, 2, 7 | **1 à 30** nuits | `ge=1`, `le=30` |
| `lead_time` | int | ✅ **OUI** | Nombre de jours entre la date de réservation et la date d'arrivée (anticipation) | 0, 2, 30, 90 | **0 à 365** jours | `ge=0`, `le=365` |

**Valeurs typiques pour `lead_time`:**
- **0**: Réservation le jour même de l'arrivée (last minute)
- **1-7**: Réservation dans la semaine
- **2**: Last minute (très court terme) ⚠️ **Risque élevé**
- **7-14**: Réservation dans les 2 semaines
- **30**: Réservation 1 mois avant
- **60-90**: Réservation 2-3 mois avant
- **180-365**: Réservation 6-12 mois avant (très longue anticipation)

**⚠️ IMPORTANT:** `lead_time` est la **variable #1 la plus importante** pour prédire les annulations ! Plus le lead time est court, plus le risque d'annulation est élevé.

**Exemples:**
- Arrivée prévue le 15 mars, réservation faite le 13 mars → `lead_time = 2`
- Arrivée prévue le 15 mars, réservation faite le 15 mars → `lead_time = 0`
- Arrivée prévue le 15 mars, réservation faite le 15 janvier → `lead_time = 60`

---

### 💰 Tarification

⚠️ **IMPORTANT - RÈGLE CRITIQUE**: Tous les prix (`Price`, `Pm`, `CompPrixMedian_median`) représentent le **prix d'une chambre DOUBLE pour UNE SEULE NUIT** en euros (TTC).

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles | Contraintes |
|-------|------|-------------|-------------|---------|-------------------|-------------|
| `Price` | float | ✅ **OUI** | Prix de la chambre double pour **UNE NUIT** en euros (TTC). Pour un séjour de plusieurs nuits, indiquer le prix d'une seule nuit, PAS le prix total. | 63.0, 120.50 | **≥ 0.0** (euros) | `ge=0.0` |
| `Pm` | float | ✅ **OUI** | Prix moyen de **TOUTES** les réservations reçues par l'hôtel pour la date d'arrivée (arrivalDate). Indicateur de demande et tarification dynamique pour cette date spécifique. Prix par nuit. | 68.0, 95.30 | **≥ 0.0** (euros) | `ge=0.0` |
| `CompPrixMedian_median` | float | ✅ **OUI** | Prix médian des concurrents pour une chambre double par nuit en euros (même zone géographique et catégorie d'hôtel). Source: Rate Shopper. | 59.0, 85.00 | **≥ 0.0** (euros) | `ge=0.0` |
| `price_ratio_median` | float | ✅ **OUI** | Ratio de compétitivité prix. Formule: `price_ratio_median = Price / CompPrixMedian_median`. Indicateur de positionnement prix vs concurrence. | 1.07, 0.95 | **≥ 0.0** (décimal) | `ge=0.0` |

**Calcul de `price_ratio_median`:**
```python
price_ratio_median = Price / CompPrixMedian_median
```

**Interprétation de `price_ratio_median`:**
- **< 1.0**: L'hôtel est **moins cher** que la concurrence (avantage prix)
- **= 1.0**: Prix **égal** à la concurrence
- **> 1.0**: L'hôtel est **plus cher** que la concurrence (ex: 1.07 = 7% plus cher)
- **> 1.2**: Beaucoup plus cher (risque de perte de compétitivité)

**⚠️ EXEMPLE CRITIQUE - Ne pas confondre:**
- ❌ **FAUX**: Séjour de 3 nuits à 150€/nuit → `Price = 450.0` (prix total)
- ✅ **VRAI**: Séjour de 3 nuits à 150€/nuit → `Price = 150.0` (prix par nuit)
- Le prix total du séjour = `Price × Duration` (calculé automatiquement par le modèle)

**Notes:**
- `Pm` reflète la demande et la tarification dynamique de l'hôtel pour la date
- `CompPrixMedian_median` permet de comparer avec les concurrents (même zone, même catégorie)
- `price_ratio_median` > 1.2 peut indiquer un risque de sur-tarification

---

### 📞 Canal de Distribution (Booléens)

Tous ces champs sont des **booléens** (`true` ou `false`).

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles |
|-------|------|-------------|-------------|---------|-------------------|
| `Flex` | bool | ✅ **OUI** | Tarif flexible avec annulation gratuite | true, false | **true** ou **false** |
| `Promo` | bool | ✅ **OUI** | Réservation avec promotion (code promo, réduction) | false | **true** ou **false** |
| `Web` | bool | ✅ **OUI** | Réservation effectuée via le site web de l'hôtel | true | **true** ou **false** |
| `Direct` | bool | ✅ **OUI** | Réservation directe (téléphone, email, accueil) | false | **true** ou **false** |

**Notes:**
- `Flex = true`: Risque d'annulation plus élevé car annulation gratuite
- `Promo = true`: Peut indiquer une clientèle plus sensible au prix
- `Web = true` et `Direct = false`: Réservation en ligne (OTA, site web)
- `Direct = true`: Contact direct avec l'hôtel (meilleure fidélité)

**Combinatoires possibles:**
- `Web = true`, `Direct = false`, `OTA = false`: Site web propre
- `Web = true`, `Direct = false`, `OTA = true`: OTA (Booking, Expedia, etc.)
- `Direct = true`: Réservation directe (téléphone/email/accueil)

---

### 👥 Type de Client (Booléens)

Tous ces champs sont des **booléens** (`true` ou `false`). Généralement, un seul de ces champs doit être `true`.

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles |
|-------|------|-------------|-------------|---------|-------------------|
| `Corpo` | bool | ✅ **OUI** | Client corporate/entreprise (voyage d'affaires) | false | **true** ou **false** |
| `Dayuse` | bool | ✅ **OUI** | Réservation à la journée (sans nuitée, usage jour uniquement) | false | **true** ou **false** |
| `Groupe` | bool | ✅ **OUI** | Réservation de groupe (plusieurs personnes, événement) | false | **true** ou **false** |
| `Indiv` | bool | ✅ **OUI** | Client individuel (réservation personnelle) | false | **true** ou **false** |
| `Loisir` | bool | ✅ **OUI** | Client loisir/tourisme (vacances, week-end) | false | **true** ou **false** |
| `OTA` | bool | ✅ **OUI** | Réservation via OTA (Online Travel Agency: Booking.com, Expedia, etc.) | false | **true** ou **false** |

**Notes:**
- `Corpo = true`: Client professionnel, généralement moins de risque d'annulation
- `Loisir = true`: Client tourisme, peut être plus volatil
- `OTA = true`: Réservation via plateforme externe (peut augmenter le risque d'annulation)
- `Groupe = true`: Réservation de groupe (peut nécessiter gestion spéciale)
- `Dayuse = true`: Utilisation diurne uniquement (pas de nuitée)

**Combinatoires courantes:**
- `Loisir = true`, autres = false: Client loisir standard
- `Corpo = true`, autres = false: Client entreprise
- `OTA = true`, `Loisir = true`: Client loisir via OTA

---

### 📆 Contexte Temporel (Booléens)

Tous ces champs sont des **booléens** (`true` ou `false`), sauf `is_no_show` qui est optionnel.

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles |
|-------|------|-------------|-------------|---------|-------------------|
| `is_WeekDay` | bool | ✅ **OUI** | Jour de semaine (Lundi à Vendredi) | true | **true** ou **false** |
| `is_WeekEndDay` | bool | ✅ **OUI** | Jour de week-end (Samedi ou Dimanche) | false | **true** ou **false** |
| `is_DayOff` | bool | ✅ **OUI** | Jour férié (fériés nationaux français) | false | **true** ou **false** |
| `is_Holidays` | bool | ✅ **OUI** | Période de vacances scolaires françaises | true | **true** ou **false** |
| `is_event` | bool | ✅ **OUI** | Événement local majeur (salon professionnel, festival, match, etc.) | false | **true** ou **false** |
| `is_no_show` | bool | ❌ Optionnel | Historique de no-show du client (le client n'est pas venu lors d'une réservation précédente) | false | **true**, **false**, ou omis (défaut: `false`) |

**Notes:**
- `is_WeekDay` et `is_WeekEndDay` sont mutuellement exclusifs
- `is_Holidays = true`: Vacances scolaires (Toussaint, Noël, Pâques, été, etc.)
- `is_event = true`: Événement local (ex: salon automobile, festival de musique, match sportif) qui peut augmenter la demande
- `is_no_show = true`: Client à risque ayant déjà annulé ou ne s'étant pas présenté (⚠️ fort indicateur de risque)

**Cohérence:**
- Si `Date_dayofweek` ∈ {0,1,2,3,4} → `is_WeekDay = true`, `is_WeekEndDay = false`
- Si `Date_dayofweek` ∈ {5,6} → `is_WeekDay = false`, `is_WeekEndDay = true`

---

### 📊 Statistiques de l'Hôtel

Ces statistiques reflètent l'état de l'hôtel au moment de la réservation (date d'arrivée).

| Champ | Type | Obligatoire | Description | Exemple | Valeurs possibles | Contraintes |
|-------|------|-------------|-------------|---------|-------------------|-------------|
| `NbHotel` | int | ✅ **OUI** | Nombre d'hôtels concurrents dans la zone géographique et catégorie (source: Rate Shopper) | 1, 15, 50 | **≥ 0** | `ge=0` |
| `Dispo` | int | ✅ **OUI** | Nombre de chambres disponibles dans l'hôtel (au moment de la réservation) | 63, 120 | **≥ 0** | `ge=0` |
| `Vendu` | int | ✅ **OUI** | Nombre de chambres déjà vendues/réservées dans l'hôtel (au moment de la réservation) | 27, 50 | **≥ 0** | `ge=0` |
| `OccupationRate` | float | ✅ **OUI** | Taux d'occupation de l'hôtel (proportion de chambres occupées). Formule: `Vendu / (Dispo + Vendu)` | 0.43, 0.75 | **0.0 à 1.0** (0% à 100%) | `ge=0.0`, `le=1.0` |

**Interprétation de `NbHotel`:**
- **0**: Zone isolée, pas de concurrence directe
- **1-10**: Faible concurrence (zone peu dense)
- **10-50**: Concurrence modérée
- **50+**: Forte concurrence (zone touristique dense, ex: Paris centre)

**Interprétation de `OccupationRate`:**
- **0.0-0.3** (0-30%): Faible occupation, beaucoup de disponibilité
- **0.3-0.6** (30-60%): Occupation modérée
- **0.6-0.8** (60-80%): Forte occupation, peu de disponibilité
- **0.8-1.0** (80-100%): Occupation très élevée, hôtel presque complet

**Cohérence:**
- `OccupationRate` devrait correspondre à: `Vendu / (Dispo + Vendu)`
- Plus `OccupationRate` est élevé, plus l'hôtel est en demande (peut permettre tarification plus élevée)
- Exemple: `Dispo = 63`, `Vendu = 27` → `OccupationRate = 27 / (63 + 27) = 0.30` (30%)

**Impact sur la prédiction:**
- `OccupationRate` élevé (> 0.8): Hôtel en forte demande, risque d'annulation plus faible
- `OccupationRate` faible (< 0.3): Hôtel avec disponibilité, risque d'annulation potentiellement plus élevé

---

## 📊 Niveaux de Risque

L'API classifie les réservations en 4 niveaux de risque:

| Niveau | Probabilité | Description | Action recommandée |
|--------|-------------|-------------|-------------------|
| 🟢 **Faible** | < 30% | Réservation stable | Traitement standard, opportunité d'upselling |
| 🟡 **Modéré** | 30-50% | Surveillance recommandée | Email de bienvenue, services additionnels |
| 🟠 **Élevé** | 50-80% | Actions préventives nécessaires | Email de confirmation, rappels automatiques |
| 🔴 **Très Élevé** | > 80% | Politique stricte recommandée | Acompte obligatoire, politique stricte |

---

## 🎚️ Ajustement du Seuil de Décision

Le **threshold** (seuil) détermine à partir de quelle probabilité une réservation est classée comme "à risque d'annulation".

### Stratégies d'utilisation:

#### Seuil Bas (< 0.5)
```python
# Exemple: threshold = 0.3
# ✅ Détecte plus d'annulations
# ❌ Plus de fausses alertes
# 📌 Utilisez si: Le coût d'une annulation non détectée est élevé
```

#### Seuil Standard (0.5)
```python
# Exemple: threshold = 0.5
# ⚖️ Équilibre entre précision et rappel
# 📌 Utilisez si: Pas de contrainte particulière
```

#### Seuil Élevé (> 0.5)
```python
# Exemple: threshold = 0.7
# ✅ Moins de fausses alertes
# ❌ Peut manquer certaines annulations
# 📌 Utilisez si: Vous voulez être très sûr avant d'agir
```

---

## 💻 Exemples d'Utilisation

### Python avec `requests`

```python
import requests

# Endpoint de prédiction unitaire
url = "http://localhost:8000/api/v1/predict"

# Données de la réservation
reservation = {
    "IdResa": "RESA-2025-001234",
    "postcode": "75006",
    "NbEtoiles": 3,
    "RoomTypesAgr": "DOUBLE",
    "RoomCount": 1,
    "Date_year": 2022,
    "Date_month": 3,
    "Date_day": 1,
    "Date_dayofweek": 1,
    "Date_quarter": 1,
    "Date_is_weekend": False,
    "Duration": 1,
    "lead_time": 2,
    "Price": 63.0,
    "Pm": 68.0,
    "CompPrixMedian_median": 59.0,
    "price_ratio_median": 1.07,
    "Flex": True,
    "Promo": False,
    "Web": True,
    "Direct": False,
    "Corpo": False,
    "Dayuse": False,
    "Groupe": False,
    "Indiv": False,
    "Loisir": False,
    "OTA": False,
    "is_WeekDay": True,
    "is_WeekEndDay": False,
    "is_DayOff": False,
    "is_Holidays": True,
    "is_event": False,
    "is_no_show": False,
    "NbHotel": 1,
    "Dispo": 63,
    "Vendu": 27,
    "OccupationRate": 0.43
}

# Paramètres optionnels
params = {"threshold": 0.5}

# Effectuer la requête
response = requests.post(url, json=reservation, params=params)

# Afficher le résultat
if response.status_code == 200:
    result = response.json()
    print(f"Prédiction: {result['prediction']}")
    print(f"Probabilité: {result['probability']:.2%}")
    print(f"Niveau de risque: {result['risk_level']}")
    print(f"Recommandation: {result['recommendation']}")
else:
    print(f"Erreur: {response.status_code}")
    print(response.json())
```

### cURL

#### Prédiction unitaire
```bash
curl -X POST "http://localhost:8000/api/v1/predict?threshold=0.5" \
  -H "Content-Type: application/json" \
  -d '{
    "IdResa": "RESA-2025-001234",
    "postcode": "75006",
    "NbEtoiles": 3,
    "RoomTypesAgr": "DOUBLE",
    "RoomCount": 1,
    "Date_year": 2022,
    "Date_month": 3,
    "Date_day": 1,
    "Date_dayofweek": 1,
    "Date_quarter": 1,
    "Date_is_weekend": false,
    "Duration": 1,
    "lead_time": 2,
    "Price": 63.0,
    "Pm": 68.0,
    "CompPrixMedian_median": 59.0,
    "price_ratio_median": 1.07,
    "Flex": true,
    "Promo": false,
    "Web": true,
    "Direct": false,
    "Corpo": false,
    "Dayuse": false,
    "Groupe": false,
    "Indiv": false,
    "Loisir": false,
    "OTA": false,
    "is_WeekDay": true,
    "is_WeekEndDay": false,
    "is_DayOff": false,
    "is_Holidays": true,
    "is_event": false,
    "is_no_show": false,
    "NbHotel": 1,
    "Dispo": 63,
    "Vendu": 27,
    "OccupationRate": 0.43
  }'
```

#### Vérifier la santé de l'API
```bash
curl http://localhost:8000/health
```

#### Obtenir les informations du modèle
```bash
curl http://localhost:8000/api/v1/model/info
```
