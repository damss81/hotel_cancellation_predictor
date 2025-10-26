# Changelog - API Prédiction Annulation

## [1.1.0] - 2025-10-26

### ✨ Nouvelles fonctionnalités

#### 1. Validation stricte des variables catégorielles
- Les champs `hotCode`, `RoomTypesAgr`, `NbEtoiles`, et `RoomCount` sont désormais validés automatiquement
- Utilisation de `Literal` dans les schémas Pydantic pour garantir que seules les valeurs apprises par le modèle sont acceptées
- Messages d'erreur clairs en cas de valeur invalide (HTTP 422)

**Impact** : Amélioration de la robustesse de l'API et prévention des erreurs de prédiction

#### 2. Nouvel endpoint `/model/categories`
- **Route** : `GET /model/categories`
- **Description** : Retourne toutes les valeurs possibles pour les variables catégorielles
- **Utilité** : Permet aux clients de l'API de construire des interfaces dynamiques et de valider les entrées côté client

**Réponse exemple** :
```json
{
  "hotCode": ["0DX", "0GW", "1H3", ...],
  "RoomTypesAgr": ["AUTRES", "DOUBLE", "LODGE", ...],
  "NbEtoiles": [1, 2, 3, 4, 5],
  "RoomCount": [0, 1, 2]
}
```

### 📝 Améliorations de la documentation

1. **README.md** : Ajout de la section pour l'endpoint `/model/categories`
2. **QUICKSTART.md** : 
   - Ajout de l'endpoint dans le tableau
   - Exemple Python d'utilisation
3. **Nouveau fichier** : `example_usage.py` - Script démonstratif complet
4. **test_api.py** : Ajout du test `test_categories()`

### 🔧 Modifications techniques

#### Fichiers modifiés

1. **schemas.py**
   - Import de `Literal` depuis `typing`
   - Modification des types pour `hotCode`, `RoomTypesAgr`, `NbEtoiles`, `RoomCount`
   - Nouveau schéma `CategoricalValues`

2. **main.py**
   - Import du nouveau schéma `CategoricalValues`
   - Nouvel endpoint `get_categorical_values()`
   - Documentation Swagger enrichie

3. **test_api.py**
   - Nouvelle fonction `test_categories()`
   - Intégration dans `run_all_tests()`

4. **README.md** et **QUICKSTART.md**
   - Documentation du nouvel endpoint
   - Exemples d'utilisation

5. **Nouveau** : `example_usage.py`
   - Script de démonstration complet
   - Exemples de validation des valeurs

### 📊 Valeurs catégorielles disponibles

| Variable | Nombre de valeurs | Type d'encodage |
|----------|-------------------|-----------------|
| `hotCode` | 19 codes hôtels | One-Hot Encoding |
| `RoomTypesAgr` | 9 types de chambres | One-Hot Encoding |
| `NbEtoiles` | 5 valeurs (1-5) | Label Encoding |
| `RoomCount` | 3 valeurs (0-2) | Label Encoding |

### 🎯 Avantages pour les utilisateurs

1. **Moins d'erreurs** : Validation stricte des entrées avant prédiction
2. **Meilleure expérience développeur** : Documentation claire des valeurs acceptées
3. **Interfaces dynamiques** : Possibilité de créer des dropdowns/sélecteurs automatiquement
4. **Messages d'erreur clairs** : Indication précise en cas de valeur invalide

### 🔄 Rétrocompatibilité

Toutes les modifications sont **rétrocompatibles** :
- Les endpoints existants fonctionnent exactement de la même manière
- Seule la validation est plus stricte (ce qui est un avantage)
- Aucun changement de structure dans les réponses existantes

### 📦 Version

- **Version API** : 1.0.0 (non modifiée)
- **Fonctionnalités** : Version 1.1.0

---

## [1.0.0] - 2025-10-26

### 🎉 Version initiale

- Endpoint `/health` : Health check
- Endpoint `/model/info` : Informations sur le modèle
- Endpoint `/predict` : Prédiction unique
- Endpoint `/predict/batch` : Prédiction par lot
- Documentation Swagger/ReDoc
- Scripts de démarrage PowerShell
- Tests automatiques

