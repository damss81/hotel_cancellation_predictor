# 📊 Guide des Variables de l'API

Guide complet des variables requises pour faire une prédiction d'annulation.

---

## 🏨 Informations Hôtel

### `hotCode` (obligatoire)
- **Type** : String
- **Valeurs possibles** : 19 codes (voir `/model/categories`)
  - `"0DX", "0GW", "1H3", "1I3", "2RI", "2TS", "35I", "3KT", "3ST", "3ZK", "4ED", "599", "77V", "CKM", "E93", "KFW", "M8E", "SOR", "ZCX"`
- **Description** : Code identifiant unique de l'hôtel
- **Exemple** : `"0DX"`

### `RoomTypesAgr` (obligatoire)
- **Type** : String
- **Valeurs possibles** : 9 types (voir `/model/categories`)
  - `"AUTRES", "DOUBLE", "LODGE", "N", "PMR", "QUAD", "SUITE", "TRIPLE", "TWIN"`
- **Description** : Type de chambre réservée
- **Exemple** : `"DOUBLE"`

### `NbEtoiles` (obligatoire)
- **Type** : Integer
- **Valeurs possibles** : `1, 2, 3, 4, 5`
- **Description** : Nombre d'étoiles de l'hôtel (classification officielle)
- **Exemple** : `3`

### `RoomCount` (obligatoire)
- **Type** : Integer
- **Valeurs possibles** : `0, 1, 2`
- **Description** : Nombre de chambres dans la réservation
- **Exemple** : `1`

---

## 💰 Tarification

### `Price` (obligatoire)
- **Type** : Float
- **Unité** : Euros (€)
- **Source** : RateShopper (veille tarifaire automatique)
- **Description** : **Prix MINIMUM d'une chambre DOUBLE sur Booking.com** pour l'hôtel concerné
  - Collecté automatiquement par RateShopper
  - Prix de référence pour la comparaison concurrentielle
  - **PAS le prix réel de la réservation client**, mais le prix affiché publiquement
  - Correspond au tarif le plus bas visible sur Booking.com à une date donnée
- **Spécifications** :
  - Type de chambre : **DOUBLE** (standardisé)
  - Plateforme : **Booking.com** uniquement
  - Type de prix : **Minimum** (tarif le plus bas disponible)
- **Utilisation** : 
  - Calcul de `price_ratio_median = Price / CompPrixMedian_median`
  - Comparaison avec prix concurrents (même méthodologie)
  - Analyse de la stratégie tarifaire et positionnement marché
- **Relation avec autres variables** :
  - Si `Price > CompPrixMedian_median` → Hôtel plus cher que concurrents (price_ratio > 1)
  - Si `Price < CompPrixMedian_median` → Hôtel moins cher que concurrents (price_ratio < 1)
  - Peut différer de `Pm` (prix moyen réel des réservations)
- **⚠️ Attention** :
  - **Price ≠ Prix payé par le client** (c'est un prix de référence Booking.com)
  - Peut varier selon disponibilité et algorithmes de pricing dynamique
  - Collecté à un instant T (peut changer rapidement)
- **Exemple** : `63.0` (= 63€ pour une chambre double sur Booking.com)
- **Impact ML** : **5.44%** (rang 7/61) - **Variable importante** pour la prédiction
- **Interprétation métier** : 
  - Prix Booking.com élevé vs marché → Signal de positionnement premium
  - Prix compétitif (< concurrents) → Stratégie de volume, moins d'annulations
  - Volatilité prix → Peut influencer décisions d'annulation clients

### `CompPrixMedian_median` (obligatoire)
- **Type** : Float
- **Unité** : Euros (€)
- **Description** : Prix médian des concurrents pour la même date et même type de chambre
- **Exemple** : `59.0`
- **Source** : Données RateShopper (veille concurrentielle)

### `price_ratio_median` (obligatoire)
- **Type** : Float
- **Valeurs** : > 0
- **Formule** : `Price / CompPrixMedian_median`
- **Description** : Ratio de compétitivité prix
  - **< 1.0** : Hôtel moins cher que les concurrents
  - **= 1.0** : Même prix que les concurrents
  - **> 1.0** : Hôtel plus cher que les concurrents
- **Exemple** : `1.07` (l'hôtel est 7% plus cher que le marché)
- **Impact ML** : Variable importante pour la prédiction (importance: 5.8%)

### `Pm` (obligatoire)
- **Type** : Float
- **Unité** : Euros (€)
- **Description** : Prix moyen (moyenne des prix pour cette réservation)
- **Exemple** : `68.0`

### `Duration` (obligatoire)
- **Type** : Integer
- **Unité** : Nuits
- **Valeurs** : ≥ 1
- **Description** : Durée du séjour en nombre de nuits
- **Exemple** : `1`
- **Impact ML** : Très important (importance: 10.3%)

---

## 📡 Canal de Distribution

### `Flex` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Réservation flexible (annulation gratuite)
  - `0` : Non flexible
  - `1` : Flexible
- **Exemple** : `1`

### `Promo` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Promotion ou code promo appliqué
  - `0` : Pas de promotion
  - `1` : Avec promotion
- **Exemple** : `0`

### `Web` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Réservation via site web
  - `0` : Autre canal
  - `1` : Site web
- **Exemple** : `1`

### `Direct` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Réservation directe (sans intermédiaire)
  - `0` : Via intermédiaire
  - `1` : Directe
- **Exemple** : `0`

---

## 👥 Type de Client

### `Corpo` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Client corporate/entreprise
- **Exemple** : `0`

### `Dayuse` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Réservation dayuse (quelques heures, pas de nuit)
- **Exemple** : `0`

### `Groupe` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Réservation de groupe
- **Exemple** : `0`

### `Indiv` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Client individuel
- **Exemple** : `0`

### `Loisir` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Séjour loisir/tourisme
- **Exemple** : `0`

### `OTA` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Réservation via OTA (Online Travel Agency - Booking, Expedia, etc.)
- **Exemple** : `1`

---

## ⏱️ Timing

### `lead_time` (obligatoire)
- **Type** : Integer
- **Unité** : Jours
- **Valeurs** : ≥ 0
- **Description** : Nombre de jours entre la réservation et l'arrivée (anticipation)
- **Exemple** : `2` (réservé 2 jours avant l'arrivée)
- **Impact ML** : **TRÈS IMPORTANT** (importance: 12.7% - variable la plus importante!)
- **Limites** : Le modèle a été entraîné sur `lead_time < 60 jours`

### `is_no_show` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Formule** : `lead_time == -1`
- **Description** : Indicateur de no-show (non-présentation client)
  - No-show = réservation créée APRÈS la date d'arrivée prévue
  - Détecté quand `lead_time < 0` (généralement -1)
  - `0` : Pas de no-show détecté
  - `1` : No-show détecté
- **Exemple** : `0`
- **Impact ML** : **0.0%** (aucun impact - variable constante dans les données d'entraînement)
- **Note** : Cette variable a une importance nulle car presque tous les cas sont à 0

---

## 📅 Période de Séjour

### `is_WeekDay` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : L'arrivée tombe un jour de semaine (Lundi-Vendredi)
- **Exemple** : `1`

### `is_WeekEndDay` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : L'arrivée tombe un week-end (Samedi-Dimanche)
- **Exemple** : `0`

### `is_DayOff` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : L'arrivée tombe un jour férié français FIXE
  - `0` : Jour normal
  - `1` : Jour férié
- **Jours fériés détectés** (8 jours fixes) :
  - 1er janvier : Nouvel An
  - 1er mai : Fête du Travail
  - 8 mai : Victoire 1945
  - 14 juillet : Fête Nationale
  - 15 août : Assomption
  - 1er novembre : Toussaint
  - 11 novembre : Armistice 1918
  - 25 décembre : Noël
- **⚠️ Limitations** : 
  - Jours fériés **mobiles NON inclus** (Pâques, Ascension, Pentecôte)
  - Calendrier **français uniquement**
- **Formule** : `(month, day) in fixed_holidays`
- **Exemple** : `0`
- **Impact ML** : 0.34% (très faible)

### `is_Holidays` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : L'arrivée tombe pendant les vacances scolaires françaises
  - `0` : Période scolaire normale
  - `1` : Période de vacances
- **Périodes détectées** (approximation toutes zones A, B, C) :
  
  | Période | Dates | Durée |
  |---------|-------|-------|
  | Hiver | 12 février - 7 mars | ~24 jours |
  | Printemps | 9 avril - 7 mai | ~29 jours |
  | Été | Juillet + Août complets | 62 jours |
  | Toussaint | 22 octobre - 7 novembre | ~17 jours |
  | Noël | 19 - 31 décembre | ~13 jours |
  
  **Total : ~145 jours/an (40% de l'année)**

- **⚠️ Limitations** :
  - **Approximation** : Dates fixes pour couvrir toutes les zones simultanément
  - **Pas d'ajustement annuel** : Mêmes dates chaque année
  - **Vacances d'été larges** : Juillet et août entiers marqués comme vacances
  - **Calendrier français uniquement**

- **Formule** : `(month, day) in vacation_periods`
- **Exemple** : `1`
- **Impact ML** : 0.62% (faible)
- **Utilité métier** : Comportements réservation différents pendant vacances (familles, durées plus longues)

### `is_event` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Événement local pendant le séjour (salon, festival, etc.)
- **Exemple** : `0`

---

## 🏢 Statistiques Hôtel

### `NbHotel` (obligatoire)
- **Type** : Integer
- **Valeurs** : ≥ 0
- **Source** : Fichier "Marchés" (données brutes, PAS calculé)
- **Description** : Nombre d'hôtels concurrents référencés dans **RateShopper** (service de veille tarifaire)
  - Comptage pour le même : **code postal + date + nombre d'étoiles**
  - Indique la **densité concurrentielle** du marché local
- **Exemples par zone** :
  
  | Zone | Code Postal | NbHotel moyen | Interprétation |
  |------|-------------|---------------|----------------|
  | Paris 9e | 75009 | 10.85 | Zone très concurrentielle |
  | Paris 15e | 75015 | 16.91 | Zone très concurrentielle |
  | Paris 8e | 75008 | 9.39 | Zone concurrentielle |
  | Marseille | 13006 | 1.0 | Peu de concurrence |
  | Banlieue | 91300 | 1.0 | Peu de concurrence |

- **Utilisation dans les calculs** :
  - Sert à pondérer `available_weightratio` :
    ```
    available_weightratio = ((Dispo - Vendu) / Dispo) * NbHotel
    ```
  - Plus `NbHotel` est élevé, plus le marché est saturé

- **⚠️ Limitations** :
  - **Couverture RateShopper** : Tous les concurrents ne sont pas référencés
  - **Variable dans le temps** : Dépend de la veille RateShopper active
  - **Géographique** : Basé sur code postal, pas distance réelle

- **Exemple** : `1`
- **Impact ML** : 0.83% (faible)
- **Interprétation métier** : 
  - `0-2` : Marché peu concurrentiel (province, zones isolées)
  - `5-10` : Marché moyennement concurrentiel
  - `>15` : Marché très concurrentiel (centres urbains)

### `Dispo` (obligatoire)
- **Type** : Integer
- **Valeurs** : ≥ 0
- **Description** : Nombre de chambres disponibles à cette date
- **Exemple** : `63`

### `Vendu` (obligatoire)
- **Type** : Integer
- **Valeurs** : ≥ 0
- **Description** : Nombre de chambres déjà vendues à cette date
- **Exemple** : `27`

### `OccupationRate` (obligatoire)
- **Type** : Float
- **Valeurs** : 0.0 à 1.0
- **Formule** : `Vendu / (Vendu + Dispo)`
- **Description** : Taux d'occupation de l'hôtel
- **Exemple** : `0.43` (43% d'occupation)

---

## 📆 Features Temporelles (Date d'arrivée)

### `Date_year` (obligatoire)
- **Type** : Integer
- **Valeurs** : 2020 - 2030
- **Description** : Année de l'arrivée
- **Exemple** : `2022`

### `Date_month` (obligatoire)
- **Type** : Integer
- **Valeurs** : 1 - 12
- **Description** : Mois de l'arrivée (1=Janvier, 12=Décembre)
- **Exemple** : `3` (Mars)

### `Date_day` (obligatoire)
- **Type** : Integer
- **Valeurs** : 1 - 31
- **Description** : Jour du mois de l'arrivée
- **Exemple** : `1`

### `Date_dayofweek` (obligatoire)
- **Type** : Integer
- **Valeurs** : 0 - 6
- **Description** : Jour de la semaine (0=Lundi, 6=Dimanche)
- **Exemple** : `1` (Mardi)

### `Date_quarter` (obligatoire)
- **Type** : Integer
- **Valeurs** : 1 - 4
- **Description** : Trimestre de l'année
  - 1 : Janvier-Mars
  - 2 : Avril-Juin
  - 3 : Juillet-Septembre
  - 4 : Octobre-Décembre
- **Exemple** : `1`

### `Date_is_weekend` (obligatoire)
- **Type** : Integer (0 ou 1)
- **Description** : Arrivée pendant le week-end
- **Exemple** : `0`

### `Date_timestamp` (obligatoire)
- **Type** : Integer
- **Description** : Nombre de jours depuis le 2020-01-01
- **Formule** : `(date - datetime(2020,1,1)).days`
- **Exemple** : `790` (environ 2 ans et 2 mois après 2020-01-01)

---

## 🎯 Variables les Plus Importantes (Top 10)

D'après l'analyse d'importance des features du modèle RandomForest :

| Rang | Variable | Importance | Description | Enrichi |
|------|----------|------------|-------------|---------|
| 1 | `lead_time` | 12.7% | Anticipation de réservation | ❌ |
| 2 | `Duration` | 10.3% | Durée du séjour | ❌ |
| 3 | `Pm` | 7.5% | Prix moyen | ❌ |
| 4 | `Date_timestamp` | 5.9% | Tendance temporelle | ❌ |
| 5 | `price_ratio_median` | 5.8% | Compétitivité prix | ✅ |
| 6 | `OccupationRate` | 5.8% | Taux d'occupation | ❌ |
| 7 | `Price` | 5.4% | Prix de la réservation | ✅ |
| 8 | `CompPrixMedian_median` | 5.4% | Prix concurrent | ❌ |
| 9 | `Vendu` | 5.1% | Chambres vendues | ❌ |
| 10 | `Date_day` | 3.9% | Jour du mois | ❌ |

---

## 📝 Exemple Complet

Voici un exemple de requête complète pour une réservation avec **probabilité élevée d'annulation** :

```json
{
  "hotCode": "0DX",
  "RoomTypesAgr": "DOUBLE",
  "NbEtoiles": 3,
  "RoomCount": 1,
  "CompPrixMedian_median": 59.0,
  "price_ratio_median": 1.07,
  "Duration": 1,
  "Pm": 68.0,
  "Price": 63.0,
  "Flex": 1,
  "Promo": 0,
  "Web": 1,
  "Direct": 0,
  "Corpo": 0,
  "Dayuse": 0,
  "Groupe": 0,
  "Indiv": 0,
  "Loisir": 0,
  "OTA": 1,
  "lead_time": 2,
  "is_no_show": 0,
  "is_WeekDay": 1,
  "is_WeekEndDay": 0,
  "is_DayOff": 0,
  "is_Holidays": 1,
  "is_event": 0,
  "NbHotel": 1,
  "Dispo": 63,
  "Vendu": 27,
  "OccupationRate": 0.43,
  "Date_year": 2022,
  "Date_month": 3,
  "Date_day": 1,
  "Date_dayofweek": 1,
  "Date_quarter": 1,
  "Date_is_weekend": 0,
  "Date_timestamp": 790
}
```

**Caractéristiques de cette réservation :**
- ⚠️ **Lead time très court** (2 jours) → Risque élevé
- ⚠️ **Séjour très court** (1 nuit) → Risque élevé
- ⚠️ **Prix plus cher que concurrents** (ratio 1.07)
- ⚠️ **Réservation flexible** (Flex=1) → Annulation facile
- ✅ Via OTA (plus de réservations impulsives)

**Prédiction attendue** : Probabilité d'annulation élevée (~70-80%)

---

## 🔗 Ressources

- **Documentation API complète** : [README.md](README.md)
- **Démarrage rapide** : [QUICKSTART.md](QUICKSTART.md)
- **Valeurs catégorielles** : `GET /model/categories`
- **Test de l'API** : `python example_usage.py`

