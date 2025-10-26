"""
API FastAPI pour la prédiction d'annulation de réservations hôtelières
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from typing import Optional

from schemas import (
    ReservationInput, 
    PredictionOutput, 
    ModelInfo, 
    HealthCheck,
    CategoricalValues
)
from model_loader import ModelPredictor

# Initialiser l'application FastAPI
app = FastAPI(
    title="API Prédiction d'Annulation Hôtelière",
    description="""
    API REST pour prédire le risque d'annulation de réservations hôtelières.
    
    ## Fonctionnalités
    
    * **Prédiction** : Analyse une réservation et prédit la probabilité d'annulation
    * **Informations** : Consulte les métadonnées et performances du modèle
    * **Santé** : Vérifie l'état de l'API et du modèle
    
    ## Modèle
    
    RandomForestClassifier entraîné sur des données historiques de réservations.
    """,
    version="1.0.0",
    contact={
        "name": "E-Axess Team",
        "email": "contact@e-axess.com",
    },
    license_info={
        "name": "MIT",
    },
)

# Configuration CORS (pour autoriser les requêtes depuis un frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, spécifier les domaines autorisés
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Charger le modèle au démarrage
try:
    predictor = ModelPredictor(model_dir="../PKL")
    model_loaded = True
    load_error = None
    print("\n" + "="*60)
    print("API PRÊTE - Modèle chargé avec succès!")
    print("="*60)
except Exception as e:
    predictor = None
    model_loaded = False
    load_error = str(e)
    print(f"\n[ERREUR] Échec du chargement du modèle: {e}")


@app.get("/", tags=["Accueil"])
async def root():
    """
    Page d'accueil de l'API
    """
    return {
        "message": "Bienvenue sur l'API de Prédiction d'Annulation Hôtelière",
        "version": "1.0.0",
        "documentation": "/docs",
        "health_check": "/health",
        "model_info": "/model/info"
    }


@app.get("/health", response_model=HealthCheck, tags=["Monitoring"])
async def health_check():
    """
    Vérifie l'état de santé de l'API
    
    Retourne le statut de l'API et confirme que le modèle est chargé.
    """
    if model_loaded:
        return HealthCheck(
            status="healthy",
            model_loaded=True,
            message="API opérationnelle, modèle chargé"
        )
    else:
        return HealthCheck(
            status="unhealthy",
            model_loaded=False,
            message=f"Erreur de chargement du modèle: {load_error}"
        )


@app.get("/model/info", response_model=ModelInfo, tags=["Modèle"])
async def get_model_info():
    """
    Retourne les informations sur le modèle
    
    Inclut le type de modèle, la version, les performances et le nombre de features.
    """
    if not model_loaded:
        raise HTTPException(
            status_code=503,
            detail="Modèle non chargé"
        )
    
    try:
        info = predictor.get_model_info()
        return ModelInfo(**info)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la récupération des informations: {str(e)}"
        )


@app.get("/model/categories", response_model=CategoricalValues, tags=["Modèle"])
async def get_categorical_values():
    """
    Retourne les valeurs possibles pour les variables catégorielles
    
    Permet de connaître les valeurs acceptées pour hotCode, RoomTypesAgr, 
    NbEtoiles et RoomCount lors de la construction d'une requête de prédiction.
    
    ## Utilité
    
    * **hotCode**: Liste des 19 codes hôtels disponibles
    * **RoomTypesAgr**: Liste des 9 types de chambres disponibles  
    * **NbEtoiles**: Liste des nombres d'étoiles (1 à 5)
    * **RoomCount**: Liste des nombres de chambres (0, 1, 2)
    
    Ces valeurs proviennent directement des encodeurs du modèle entraîné.
    """
    if not model_loaded:
        raise HTTPException(
            status_code=503,
            detail="Modèle non chargé"
        )
    
    try:
        if predictor.metadata and 'preprocessing' in predictor.metadata:
            categorical_vars = predictor.metadata['preprocessing']['categorical_variables']
            
            return CategoricalValues(
                hotCode=categorical_vars.get('hotCode', {}).get('categories', []),
                RoomTypesAgr=categorical_vars.get('RoomTypesAgr', {}).get('categories', []),
                NbEtoiles=[int(x) for x in categorical_vars.get('NbEtoiles', {}).get('categories', [])],
                RoomCount=[int(x) for x in categorical_vars.get('RoomCount', {}).get('categories', [])]
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Métadonnées du modèle non disponibles"
            )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la récupération des catégories: {str(e)}"
        )


@app.post("/predict", response_model=PredictionOutput, tags=["Prédiction"])
async def predict_cancellation(
    reservation: ReservationInput,
    threshold: Optional[float] = 0.5
):
    """
    Prédit le risque d'annulation d'une réservation
    
    ## Paramètres
    
    * **reservation**: Données de la réservation (voir schéma détaillé)
    * **threshold**: Seuil de décision (par défaut 0.5)
        - Plus bas (ex: 0.3): Détecte plus d'annulations (plus de rappel)
        - Plus haut (ex: 0.7): Plus prudent (plus de précision)
    
    ## Retour
    
    * **prediction**: 0 (pas d'annulation) ou 1 (annulation prévue)
    * **probability**: Probabilité d'annulation entre 0.0 et 1.0
    * **risk_level**: Niveau de risque (faible, modéré, élevé, très élevé)
    * **threshold**: Seuil utilisé pour la décision
    
    ## Exemple de réponse
    
    ```json
    {
        "prediction": 1,
        "probability": 0.73,
        "threshold": 0.5,
        "risk_level": "élevé"
    }
    ```
    """
    if not model_loaded:
        raise HTTPException(
            status_code=503,
            detail="Modèle non chargé, impossible de faire une prédiction"
        )
    
    # Valider le seuil
    if not 0.0 <= threshold <= 1.0:
        raise HTTPException(
            status_code=400,
            detail="Le seuil doit être entre 0.0 et 1.0"
        )
    
    try:
        # Convertir le modèle Pydantic en dictionnaire
        input_dict = reservation.model_dump()
        
        # Faire la prédiction
        prediction, probability, risk_level = predictor.predict(input_dict, threshold)
        
        return PredictionOutput(
            prediction=prediction,
            probability=round(probability, 4),
            threshold=threshold,
            risk_level=risk_level
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la prédiction: {str(e)}"
        )


@app.post("/predict/batch", tags=["Prédiction"])
async def predict_batch(
    reservations: list[ReservationInput],
    threshold: Optional[float] = 0.5
):
    """
    Prédit le risque d'annulation pour plusieurs réservations
    
    Traite un lot de réservations en une seule requête.
    
    ## Paramètres
    
    * **reservations**: Liste de réservations
    * **threshold**: Seuil de décision (par défaut 0.5)
    
    ## Limite
    
    Maximum 100 réservations par requête
    """
    if not model_loaded:
        raise HTTPException(
            status_code=503,
            detail="Modèle non chargé"
        )
    
    if len(reservations) > 100:
        raise HTTPException(
            status_code=400,
            detail="Maximum 100 réservations par requête"
        )
    
    try:
        results = []
        for idx, reservation in enumerate(reservations):
            input_dict = reservation.model_dump()
            prediction, probability, risk_level = predictor.predict(input_dict, threshold)
            
            results.append({
                "index": idx,
                "prediction": prediction,
                "probability": round(probability, 4),
                "risk_level": risk_level
            })
        
        return {
            "total": len(reservations),
            "threshold": threshold,
            "predictions": results
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors du traitement batch: {str(e)}"
        )


# Point d'entrée pour exécuter l'API
if __name__ == "__main__":
    print("\n" + "="*60)
    print("DÉMARRAGE DE L'API FASTAPI")
    print("="*60)
    print("\n📊 Documentation Swagger UI: http://localhost:8000/docs")
    print("📊 Documentation ReDoc: http://localhost:8000/redoc")
    print("🏥 Health Check: http://localhost:8000/health")
    print("\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload en développement
        log_level="info"
    )

