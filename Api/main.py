"""
API REST FastAPI pour la prédiction d'annulations de réservations hôtelières

Cette API fournit des endpoints pour prédire le risque d'annulation de réservations
basé sur un modèle de machine learning entraîné.

Documentation Swagger disponible sur: /docs
Documentation ReDoc disponible sur: /redoc
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from typing import Dict, Any
import sys
from pathlib import Path

# Ajouter le dossier parent au path pour les imports
sys.path.append(str(Path(__file__).parent.parent))

from Api.models import (
    ReservationInput,
    PredictionResponse,
    BatchPredictionRequest,
    BatchPredictionResponse,
    HealthResponse,
    ModelInfoResponse
)
from Api.prediction_service import PredictionService

# Configuration du logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Métadonnées de l'API
API_TITLE = "API de Prédiction d'Annulations de Réservations Hôtelières"
API_DESCRIPTION = """
## 🏨 API de Prédiction d'Annulations - E-Axess 2025

Cette API permet de prédire le risque d'annulation de réservations hôtelières
en utilisant un modèle de machine learning entraîné sur des données historiques.

### Fonctionnalités principales:

* **Prédiction unitaire**: Prédire le risque d'annulation pour une seule réservation
* **Prédiction par lot**: Traiter plusieurs réservations simultanément (jusqu'à 100)
* **Seuil personnalisable**: Ajuster le seuil de décision selon vos besoins métier
* **Recommandations**: Obtenir des recommandations pour gérer chaque réservation
* **Niveau de risque**: Classification en 4 niveaux (Faible, Modéré, Élevé, Très Élevé)

### Guide des champs d'entrée:

#### 🆔 Identifiant de Réservation
- **IdResa**: Identifiant unique de la réservation (obligatoire) - ex: "RESA-2025-001234"

#### 📍 Informations Géographiques
- **postcode**: Code postal (5 chiffres) - ex: "75006", "13001"

#### 🏨 Informations Hôtel
- **hotCode**: Code unique de l'hôtel (optionnel)
- **NbEtoiles**: Nombre d'étoiles (1 à 5)

#### 🛏️ Type de Chambre
- **RoomTypesAgr**: Type de chambre - "DOUBLE", "SINGLE", "SUITE", "TWIN"
- **RoomCount**: Nombre de chambres réservées (1 à 10)

#### 📅 Temporalité
- **Date_year**: Année (2020-2030)
- **Date_month**: Mois (1-12)
- **Date_day**: Jour (1-31)
- **Date_dayofweek**: Jour de la semaine (0=Lundi, 6=Dimanche)
- **Date_quarter**: Trimestre (1-4)
- **Date_is_weekend**: Booléen - week-end ou non

#### ⏱️ Durée et Anticipation
- **Duration**: Durée du séjour en nuits (1-30)
- **lead_time**: Jours avant arrivée (0-365)

#### 💰 Tarification
- **Price**: Prix de la réservation (€)
- **Pm**: Prix moyen de l'hôtel (€)
- **CompPrixMedian_median**: Prix médian concurrent (€)
- **price_ratio_median**: Ratio de prix vs concurrent

#### 📞 Canal de Distribution (Booléens)
- **Flex**: Tarif flexible (annulation gratuite)
- **Promo**: Promotion appliquée
- **Web**: Réservation web
- **Direct**: Réservation directe

#### 👥 Type de Client (Booléens)
- **Corpo**: Corporate
- **Dayuse**: À la journée
- **Groupe**: Groupe
- **Indiv**: Individuel
- **Loisir**: Loisir
- **OTA**: Online Travel Agency

#### 📆 Contexte Temporel (Booléens)
- **is_WeekDay**: Jour de semaine
- **is_WeekEndDay**: Week-end
- **is_DayOff**: Jour férié
- **is_Holidays**: Vacances scolaires
- **is_event**: Événement local
- **is_no_show**: Historique no-show (optionnel)

#### 📊 Statistiques Hôtel
- **NbHotel**: Nombre d'hôtels concurrents
- **Dispo**: Chambres disponibles
- **Vendu**: Chambres vendues
- **OccupationRate**: Taux d'occupation (0.0-1.0)

### Niveaux de risque:

* 🟢 **Faible** (< 30%): Réservation stable, traitement standard
* 🟡 **Modéré** (30-50%): Surveillance recommandée
* 🟠 **Élevé** (50-80%): Actions préventives nécessaires
* 🔴 **Très Élevé** (> 80%): Politique stricte recommandée

### Utilisation du seuil de décision:

Le **threshold** (seuil) détermine à partir de quelle probabilité une réservation
est classée comme "à risque d'annulation":

* **Seuil bas (< 0.5)**: Détecte plus d'annulations (plus de rappel, plus de fausses alertes)
* **Seuil haut (> 0.5)**: Plus de précision (moins de fausses alertes, peut manquer des annulations)
* **Seuil par défaut (0.5)**: Équilibre entre précision et rappel

### Exemples d'utilisation:

#### Python avec requests:
```python
import requests

url = "http://localhost:8000/api/v1/predict"
data = {
    "postcode": "75006",
    "NbEtoiles": 3,
    "RoomTypesAgr": "DOUBLE",
    # ... autres champs
}
response = requests.post(url, json=data)
print(response.json())
```

#### cURL:
```bash
curl -X POST "http://localhost:8000/api/v1/predict" \\
  -H "Content-Type: application/json" \\
  -d @reservation.json
```

### Contact & Support:

* **Projet**: E-Axess 2025 - Cohorte Datascientist JANV2025
* **Équipe**: Mathieu De Boisvilliers, Karim Saci, Damien Ségur, Jean Vallet
"""

API_VERSION = "1.0.0"

# Initialisation de l'application FastAPI
app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION,
    contact={
        "name": "E-Axess Team",
        "email": "support@eaxess.com",
    },
    license_info={
        "name": "MIT License",
    },
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, spécifier les origines autorisées
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialisation du service de prédiction
try:
    # Le chemin est automatiquement détecté (Api/ -> ../data/models)
    prediction_service = PredictionService()
    logger.info("✅ Service de prédiction initialisé avec succès")
except Exception as e:
    logger.error(f"❌ Erreur lors de l'initialisation du service: {str(e)}")
    prediction_service = None


# ============================================
# ENDPOINTS - Santé et Informations
# ============================================

@app.get(
    "/",
    tags=["Informations"],
    summary="Page d'accueil de l'API",
    response_description="Message de bienvenue et liens utiles"
)
async def root() -> Dict[str, Any]:
    """
    Point d'entrée principal de l'API.
    
    Retourne des informations de base et des liens vers la documentation.
    """
    return {
        "message": "Bienvenue sur l'API de Prédiction d'Annulations de Réservations Hôtelières",
        "version": API_VERSION,
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc",
            "openapi": "/openapi.json"
        },
        "endpoints": {
            "health": "/health",
            "model_info": "/api/v1/model/info",
            "predict": "/api/v1/predict",
            "predict_batch": "/api/v1/predict/batch"
        },
        "status": "operational" if prediction_service and prediction_service.is_loaded() else "degraded"
    }


@app.get(
    "/health",
    tags=["Informations"],
    response_model=HealthResponse,
    summary="Vérifier l'état de santé de l'API",
    response_description="État de santé de l'API et du modèle"
)
async def health_check() -> HealthResponse:
    """
    Endpoint de santé pour vérifier que l'API fonctionne correctement.
    
    Utile pour les systèmes de monitoring et les load balancers.
    
    Returns:
        HealthResponse: État de l'API et du modèle
    """
    model_loaded = prediction_service is not None and prediction_service.is_loaded()
    
    return HealthResponse(
        status="healthy" if model_loaded else "degraded",
        model_loaded=model_loaded,
        version=API_VERSION
    )


@app.get(
    "/api/v1/model/info",
    tags=["Modèle"],
    response_model=ModelInfoResponse,
    summary="Obtenir les informations sur le modèle",
    response_description="Métadonnées et caractéristiques du modèle"
)
async def get_model_info() -> ModelInfoResponse:
    """
    Retourne les informations détaillées sur le modèle de machine learning utilisé.
    
    Inclut le type de modèle, le nombre de features, les noms des features,
    et les métriques de performance si disponibles.
    
    Returns:
        ModelInfoResponse: Informations complètes sur le modèle
        
    Raises:
        HTTPException 503: Si le modèle n'est pas chargé
    """
    if not prediction_service or not prediction_service.is_loaded():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Le modèle n'est pas chargé. Veuillez vérifier la configuration."
        )
    
    try:
        model_info = prediction_service.get_model_info()
        return ModelInfoResponse(**model_info)
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des informations du modèle: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des informations: {str(e)}"
        )


# ============================================
# ENDPOINTS - Prédictions
# ============================================

@app.post(
    "/api/v1/predict",
    tags=["Prédictions"],
    response_model=PredictionResponse,
    status_code=status.HTTP_200_OK,
    summary="Prédire le risque d'annulation d'une réservation",
    response_description="Prédiction avec probabilité, niveau de risque et recommandations"
)
async def predict_cancellation(
    reservation: ReservationInput,
    threshold: float = 0.5
) -> PredictionResponse:
    """
    Prédit le risque d'annulation pour une réservation donnée.
    
    Cette endpoint effectue une prédiction unitaire en utilisant le modèle de
    machine learning entraîné. Elle retourne la prédiction binaire (0/1),
    la probabilité d'annulation, le niveau de confiance, le niveau de risque
    et des recommandations pour gérer la réservation.
    
    ⚠️ **IMPORTANT - Tarification**:
        - `Price`, `Pm`, `CompPrixMedian_median` = Prix d'une **chambre DOUBLE pour UNE NUIT**
        - Pour un séjour de plusieurs nuits, indiquer le prix d'UNE SEULE nuit
        - Prix total du séjour = Price × Duration (calculé automatiquement)
    
    Args:
        reservation: Données complètes de la réservation
        threshold: Seuil de décision (0.0-1.0, défaut: 0.5)
            - Seuil < 0.5: Plus sensible aux annulations (plus de rappel)
            - Seuil > 0.5: Plus conservateur (plus de précision)
    
    Returns:
        PredictionResponse: Résultat de la prédiction avec métadonnées
        
    Raises:
        HTTPException 503: Si le modèle n'est pas chargé
        HTTPException 422: Si les données sont invalides
        HTTPException 500: Pour toute autre erreur
        
    Example:
        ```json
        {
            "IdResa": "RESA-2025-001234",
            "prediction": 1,
            "probability": 0.75,
            "confidence": 0.85,
            "risk_level": "Élevé",
            "recommendation": "Risque Élevé: Appliquer politique stricte...",
            "threshold_used": 0.5
        }
        ```
    """
    if not prediction_service or not prediction_service.is_loaded():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Le modèle n'est pas chargé. Veuillez vérifier la configuration."
        )
    
    # Valider le seuil
    if not 0.0 <= threshold <= 1.0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Le seuil (threshold) doit être entre 0.0 et 1.0"
        )
    
    try:
        # Convertir le modèle Pydantic en dictionnaire
        reservation_dict = reservation.model_dump()
        
        # Effectuer la prédiction
        prediction_result = prediction_service.predict(reservation_dict, threshold)
        
        logger.info(
            f"Prédiction effectuée: {prediction_result['prediction']} "
            f"(probabilité: {prediction_result['probability']:.3f})"
        )
        
        return PredictionResponse(**prediction_result)
        
    except ValueError as e:
        logger.error(f"Erreur de validation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Erreur lors de la prédiction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la prédiction: {str(e)}"
        )


@app.post(
    "/api/v1/predict/batch",
    tags=["Prédictions"],
    response_model=BatchPredictionResponse,
    status_code=status.HTTP_200_OK,
    summary="Prédire le risque d'annulation pour plusieurs réservations",
    response_description="Liste des prédictions avec statistiques globales"
)
async def predict_cancellation_batch(
    batch_request: BatchPredictionRequest
) -> BatchPredictionResponse:
    """
    Prédit le risque d'annulation pour un lot de réservations.
    
    Cette endpoint permet de traiter plusieurs réservations en une seule requête,
    ce qui est plus efficace pour des analyses en masse. Le nombre maximum de
    réservations par lot est de 100.
    
    Args:
        batch_request: Liste de réservations à prédire avec seuil optionnel
        
    Returns:
        BatchPredictionResponse: Liste des prédictions avec statistiques
        
    Raises:
        HTTPException 503: Si le modèle n'est pas chargé
        HTTPException 422: Si les données sont invalides ou trop nombreuses
        HTTPException 500: Pour toute autre erreur
        
    Example:
        ```json
        {
            "predictions": [
                {"IdResa": "RESA-2025-001234", "prediction": 1, "probability": 0.75, ...},
                {"IdResa": "RESA-2025-001235", "prediction": 0, "probability": 0.32, ...}
            ],
            "total_processed": 2,
            "high_risk_count": 1
        }
        ```
    """
    if not prediction_service or not prediction_service.is_loaded():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Le modèle n'est pas chargé. Veuillez vérifier la configuration."
        )
    
    # Valider le nombre de réservations
    if len(batch_request.reservations) > 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Le nombre maximum de réservations par lot est de 100"
        )
    
    try:
        # Convertir les réservations en dictionnaires
        reservations_dicts = [r.model_dump() for r in batch_request.reservations]
        
        # Effectuer les prédictions
        predictions, high_risk_count = prediction_service.predict_batch(
            reservations_dicts,
            batch_request.threshold
        )
        
        logger.info(
            f"Lot traité: {len(predictions)} réservations, "
            f"{high_risk_count} à haut risque"
        )
        
        return BatchPredictionResponse(
            predictions=[PredictionResponse(**p) for p in predictions],
            total_processed=len(predictions),
            high_risk_count=high_risk_count
        )
        
    except ValueError as e:
        logger.error(f"Erreur de validation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Erreur lors du traitement du lot: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors du traitement du lot: {str(e)}"
        )


# ============================================
# Gestionnaire d'exceptions global
# ============================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Gestionnaire d'exceptions global pour capturer les erreurs non gérées.
    """
    logger.error(f"Erreur non gérée: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Une erreur interne s'est produite. Veuillez contacter le support.",
            "error": str(exc)
        }
    )


# ============================================
# Point d'entrée pour le serveur
# ============================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info("🚀 Démarrage du serveur API...")
    logger.info("📚 Documentation Swagger disponible sur: http://localhost:8000/docs")
    logger.info("📖 Documentation ReDoc disponible sur: http://localhost:8000/redoc")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Rechargement automatique en développement
        log_level="info"
    )

