"""
Modèles Pydantic pour l'API de prédiction d'annulation de réservations hôtelières

Ce module définit les structures de données pour les requêtes et réponses de l'API,
avec documentation complète des champs et validation automatique.
"""

from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import date


class ReservationInput(BaseModel):
    """
    Modèle de données pour une réservation hôtelière à prédire.
    
    Tous les champs sont documentés avec leurs valeurs possibles et contraintes.
    """
    
    # ========== Identifiant de Réservation ==========
    IdResa: str = Field(
        ...,
        description="Identifiant unique de la réservation (obligatoire)",
        example="RESA-2025-001234",
        min_length=1
    )
    
    # ========== Informations Géographiques ==========
    postcode: str = Field(
        ...,
        description="Code postal de l'hôtel (ex: '75006', '13001')",
        example="75006",
        min_length=5,
        max_length=5
    )
    
    # ========== Informations Hôtel ==========
    hotCode: Optional[str] = Field(
        None,
        description="Code unique de l'hôtel (ex: '0DX', 'H22')",
        example="0DX"
    )
    
    NbEtoiles: int = Field(
        ...,
        description="Nombre d'étoiles de l'hôtel. Valeurs possibles: 1, 2, 3 (50%), 4, 5",
        ge=1,
        le=5,
        example=3
    )
    
    # ========== Type de Chambre ==========
    RoomTypesAgr: Literal["DOUBLE", "SINGLE", "SUITE", "TWIN", "OTHER"] = Field(
        ...,
        description="Type de chambre réservée. Valeurs: DOUBLE (80%), SINGLE, SUITE, TWIN, OTHER",
        example="DOUBLE"
    )
    
    RoomCount: int = Field(
        ...,
        description="Nombre de chambres réservées",
        ge=1,
        le=10,
        example=1
    )
    
    # ========== Temporalité ==========
    Date_year: int = Field(
        ...,
        description="Année de la réservation",
        ge=2020,
        le=2030,
        example=2022
    )
    
    Date_month: int = Field(
        ...,
        description="Mois de la réservation (1-12)",
        ge=1,
        le=12,
        example=3
    )
    
    Date_day: int = Field(
        ...,
        description="Jour du mois de la réservation (1-31)",
        ge=1,
        le=31,
        example=1
    )
    
    Date_dayofweek: int = Field(
        ...,
        description="Jour de la semaine. Valeurs: 0 (Lundi), 1 (Mardi), 2 (Mercredi), 3 (Jeudi), 4 (Vendredi), 5 (Samedi), 6 (Dimanche)",
        ge=0,
        le=6,
        example=1
    )
    
    Date_quarter: int = Field(
        ...,
        description="Trimestre de l'année. Valeurs: 1 (Jan-Mar), 2 (Avr-Jun), 3 (Jul-Sep), 4 (Oct-Déc)",
        ge=1,
        le=4,
        example=1
    )
    
    Date_is_weekend: bool = Field(
        ...,
        description="Indicateur si la date est un week-end",
        example=False
    )
    
    # ========== Durée et Anticipation ==========
    Duration: int = Field(
        ...,
        description="Durée du séjour en nuits",
        ge=1,
        le=30,
        example=1
    )
    
    lead_time: int = Field(
        ...,
        description="Nombre de jours entre la réservation et l'arrivée (anticipation). Valeurs: 0-365 (0=jour même, 2=last minute, 30=1 mois avant, etc.). Variable #1 la plus importante!",
        ge=0,
        le=365,
        example=2
    )
    
    # ========== Tarification ==========
    Price: float = Field(
        ...,
        description="Prix de la chambre double pour UNE NUIT en euros (TTC). Pour un séjour de plusieurs nuits, indiquer le prix d'une seule nuit.",
        ge=0.0,
        example=63.0
    )
    
    Pm: float = Field(
        ...,
        description="Prix moyen de TOUTES les réservations reçues par l'hôtel pour la date d'arrivée (arrivalDate). Indicateur de demande et tarification dynamique pour cette date spécifique.",
        ge=0.0,
        example=68.0
    )
    
    CompPrixMedian_median: float = Field(
        ...,
        description="Prix médian des concurrents pour une chambre double par nuit en euros (même zone et catégorie)",
        ge=0.0,
        example=59.0
    )
    
    price_ratio_median: float = Field(
        ...,
        description="Ratio de compétitivité prix (Price/CompPrixMedian_median). Formule: price_ratio_median = Price / CompPrixMedian_median. >1.0 = plus cher, <1.0 = moins cher, =1.0 = prix égal",
        ge=0.0,
        example=1.07
    )
    
    # ========== Canal de Distribution (Booléens) ==========
    Flex: bool = Field(
        ...,
        description="Tarif flexible (annulation gratuite)",
        example=True
    )
    
    Promo: bool = Field(
        ...,
        description="Réservation avec promotion",
        example=False
    )
    
    Web: bool = Field(
        ...,
        description="Réservation via le site web",
        example=True
    )
    
    Direct: bool = Field(
        ...,
        description="Réservation directe (téléphone, email)",
        example=False
    )
    
    # ========== Type de Client (Booléens) ==========
    Corpo: bool = Field(
        ...,
        description="Client corporate/entreprise",
        example=False
    )
    
    Dayuse: bool = Field(
        ...,
        description="Réservation à la journée (sans nuitée)",
        example=False
    )
    
    Groupe: bool = Field(
        ...,
        description="Réservation de groupe",
        example=False
    )
    
    Indiv: bool = Field(
        ...,
        description="Client individuel",
        example=False
    )
    
    Loisir: bool = Field(
        ...,
        description="Client loisir/tourisme",
        example=False
    )
    
    OTA: bool = Field(
        ...,
        description="Réservation via OTA (Online Travel Agency)",
        example=False
    )
    
    # ========== Contexte Temporel (Booléens) ==========
    is_WeekDay: bool = Field(
        ...,
        description="Jour de semaine (Lundi-Vendredi)",
        example=True
    )
    
    is_WeekEndDay: bool = Field(
        ...,
        description="Jour de week-end (Samedi-Dimanche)",
        example=False
    )
    
    is_DayOff: bool = Field(
        ...,
        description="Jour férié",
        example=False
    )
    
    is_Holidays: bool = Field(
        ...,
        description="Période de vacances scolaires",
        example=True
    )
    
    is_event: bool = Field(
        ...,
        description="Événement local (salon, festival, etc.)",
        example=False
    )
    
    is_no_show: Optional[bool] = Field(
        False,
        description="Historique de no-show du client",
        example=False
    )
    
    # ========== Statistiques de l'Hôtel ==========
    NbHotel: int = Field(
        ...,
        description="Nombre d'hôtels concurrents dans la zone géographique et catégorie (données rate shopper). Indicateur de densité concurrentielle: 0=zone isolée, 1-10=faible concurrence, 10-50=concurrence modérée, 50+=forte concurrence",
        ge=0,
        example=1
    )
    
    Dispo: int = Field(
        ...,
        description="Nombre de chambres disponibles dans l'hôtel",
        ge=0,
        example=63
    )
    
    Vendu: int = Field(
        ...,
        description="Nombre de chambres déjà vendues",
        ge=0,
        example=27
    )
    
    OccupationRate: float = Field(
        ...,
        description="Taux d'occupation de l'hôtel (0.0 à 1.0)",
        ge=0.0,
        le=1.0,
        example=0.43
    )
    
    class Config:
        json_schema_extra = {
            "example": {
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
        }


class PredictionResponse(BaseModel):
    """
    Modèle de réponse de l'API contenant la prédiction d'annulation.
    """
    
    IdResa: str = Field(
        ...,
        description="Identifiant unique de la réservation",
        example="RESA-2025-001234"
    )
    
    prediction: Literal[0, 1] = Field(
        ...,
        description="Prédiction binaire: 0 = Réservation maintenue, 1 = Réservation annulée",
        example=1
    )
    
    probability: float = Field(
        ...,
        description="Probabilité d'annulation (0.0 à 1.0)",
        ge=0.0,
        le=1.0,
        example=0.75
    )
    
    confidence: float = Field(
        ...,
        description="Niveau de confiance de la prédiction (0.0 à 1.0)",
        ge=0.0,
        le=1.0,
        example=0.85
    )
    
    risk_level: Literal["Faible", "Modéré", "Élevé", "Très Élevé"] = Field(
        ...,
        description="Niveau de risque d'annulation",
        example="Élevé"
    )
    
    recommendation: str = Field(
        ...,
        description="Recommandation pour gérer la réservation",
        example="Risque Élevé d'Annulation: Appliquer une politique d'annulation stricte et exiger un acompte."
    )
    
    threshold_used: float = Field(
        ...,
        description="Seuil de décision utilisé pour la classification",
        example=0.5
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "IdResa": "RESA-2025-001234",
                "prediction": 1,
                "probability": 0.75,
                "confidence": 0.85,
                "risk_level": "Élevé",
                "recommendation": "Risque Élevé d'Annulation: Appliquer une politique d'annulation stricte et exiger un acompte.",
                "threshold_used": 0.5
            }
        }


class BatchPredictionRequest(BaseModel):
    """
    Modèle pour les prédictions par lot.
    """
    reservations: list[ReservationInput] = Field(
        ...,
        description="Liste de réservations à prédire",
        min_length=1,
        max_length=100
    )
    
    threshold: Optional[float] = Field(
        0.5,
        description="Seuil de décision personnalisé (0.0 à 1.0)",
        ge=0.0,
        le=1.0
    )


class BatchPredictionResponse(BaseModel):
    """
    Modèle de réponse pour les prédictions par lot.
    """
    predictions: list[PredictionResponse] = Field(
        ...,
        description="Liste des prédictions correspondant aux réservations"
    )
    
    total_processed: int = Field(
        ...,
        description="Nombre total de réservations traitées",
        example=10
    )
    
    high_risk_count: int = Field(
        ...,
        description="Nombre de réservations à haut risque d'annulation",
        example=3
    )


class HealthResponse(BaseModel):
    """
    Modèle de réponse pour le endpoint de santé de l'API.
    """
    status: str = Field(..., description="État de l'API", example="healthy")
    model_loaded: bool = Field(..., description="Le modèle est-il chargé?", example=True)
    version: str = Field(..., description="Version de l'API", example="1.0.0")


class ModelInfoResponse(BaseModel):
    """
    Modèle de réponse pour les informations sur le modèle.
    """
    model_type: str = Field(..., description="Type de modèle ML utilisé", example="RandomForestClassifier")
    features_count: int = Field(..., description="Nombre de features utilisées", example=50)
    feature_names: list[str] = Field(..., description="Liste des noms de features")
    training_date: Optional[str] = Field(None, description="Date d'entraînement du modèle")
    performance_metrics: Optional[dict] = Field(
        None,
        description="Métriques de performance du modèle",
        example={"accuracy": 0.85, "precision": 0.82, "recall": 0.88, "f1_score": 0.85}
    )

