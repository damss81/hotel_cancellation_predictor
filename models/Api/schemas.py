"""
Schémas Pydantic pour la validation des données d'entrée/sortie de l'API
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, Literal


class ReservationInput(BaseModel):
    """Schéma pour les données d'entrée d'une réservation"""
    
    # Informations générales
    hotCode: Literal[
        "0DX", "0GW", "1H3", "1I3", "2RI", "2TS", "35I", "3KT", "3ST", "3ZK", 
        "4ED", "599", "77V", "CKM", "E93", "KFW", "M8E", "SOR", "ZCX"
    ] = Field(..., description="Code identifiant de l'hôtel (19 valeurs possibles)", example="0DX")
    
    RoomTypesAgr: Literal[
        "AUTRES", "DOUBLE", "LODGE", "N", "PMR", "QUAD", "SUITE", "TRIPLE", "TWIN"
    ] = Field(..., description="Type de chambre (9 valeurs possibles)", example="DOUBLE")
    
    NbEtoiles: Literal[1, 2, 3, 4, 5] = Field(..., description="Nombre d'étoiles de l'hôtel", example=3)
    
    RoomCount: Literal[0, 1, 2] = Field(..., description="Nombre de chambres", example=1)
    
    # Tarification
    CompPrixMedian_median: float = Field(..., description="Prix médian concurrent (€)", example=59.0)
    price_ratio_median: float = Field(
        ..., 
        description="Ratio de prix = Price / CompPrixMedian (<1: moins cher, =1: même prix, >1: plus cher que concurrents)", 
        example=1.07,
        gt=0
    )
    Duration: int = Field(..., ge=1, description="Durée du séjour (nuits)", example=1)
    Pm: float = Field(..., description="Prix moyen (€)", example=68.0)
    Price: float = Field(
        ..., 
        description="Prix MIN d'une chambre DOUBLE sur Booking.com (€). Source: RateShopper (veille tarifaire automatique). Prix de référence de l'hôtel pour comparaison concurrentielle. Utilisé pour calculer price_ratio_median = Price / CompPrixMedian. Importance ML=5.44% (rang 7/61)", 
        example=63.0
    )
    
    # Canal de distribution
    Flex: int = Field(..., ge=0, le=1, description="Réservation flexible (0 ou 1)", example=1)
    Promo: int = Field(..., ge=0, le=1, description="Promotion appliquée (0 ou 1)", example=0)
    Web: int = Field(..., ge=0, le=1, description="Réservation via Web (0 ou 1)", example=1)
    Direct: int = Field(..., ge=0, le=1, description="Réservation directe (0 ou 1)", example=0)
    
    # Type de client
    Corpo: int = Field(..., ge=0, le=1, description="Client corporate (0 ou 1)", example=0)
    Dayuse: int = Field(..., ge=0, le=1, description="Dayuse (0 ou 1)", example=0)
    Groupe: int = Field(..., ge=0, le=1, description="Groupe (0 ou 1)", example=0)
    Indiv: int = Field(..., ge=0, le=1, description="Individuel (0 ou 1)", example=0)
    Loisir: int = Field(..., ge=0, le=1, description="Loisir (0 ou 1)", example=0)
    OTA: int = Field(..., ge=0, le=1, description="OTA (0 ou 1)", example=1)
    
    # Timing
    lead_time: int = Field(..., ge=0, description="Lead time (jours avant arrivée)", example=2)
    is_no_show: int = Field(
        ..., 
        ge=0, 
        le=1, 
        description="No-show = réservation faite APRÈS la date d'arrivée (lead_time=-1). Détecte les non-présentations client. Formule: (lead_time == -1). Note: Importance ML=0% dans le modèle actuel", 
        example=0
    )
    
    # Période
    is_WeekDay: int = Field(..., ge=0, le=1, description="Jour de semaine (0 ou 1)", example=1)
    is_WeekEndDay: int = Field(..., ge=0, le=1, description="Jour de week-end (0 ou 1)", example=0)
    is_DayOff: int = Field(
        ..., 
        ge=0, 
        le=1, 
        description="Jour férié français FIXE (1er janv, 1er mai, 8 mai, 14 juil, 15 août, 1er nov, 11 nov, 25 déc). Jours fériés mobiles NON inclus (Pâques, Ascension, Pentecôte). Importance ML=0.34%", 
        example=0
    )
    is_Holidays: int = Field(
        ..., 
        ge=0, 
        le=1, 
        description="Vacances scolaires françaises (approximation toutes zones). Périodes: Hiver (12 fév-7 mars), Printemps (9 avr-7 mai), Été (juil+août complets), Toussaint (22 oct-7 nov), Noël (19-31 déc). ~145 jours/an. Importance ML=0.62%", 
        example=1
    )
    is_event: int = Field(..., ge=0, le=1, description="Événement local (0 ou 1)", example=0)
    
    # Statistiques hôtel
    NbHotel: int = Field(
        ..., 
        ge=0, 
        description="Nombre d'hôtels concurrents référencés dans RateShopper (veille tarifaire) pour le même code postal, date et nb d'étoiles. Exemples: Paris 75xxx=10-17 hôtels, Province=1-2. Utilisé pour pondérer available_weightratio. Importance ML=0.83%", 
        example=1
    )
    Dispo: int = Field(..., ge=0, description="Chambres disponibles", example=63)
    Vendu: int = Field(..., ge=0, description="Chambres vendues", example=27)
    OccupationRate: float = Field(..., ge=0.0, le=1.0, description="Taux d'occupation", example=0.43)
    
    # Features temporelles (date)
    Date_year: int = Field(..., ge=2020, le=2030, description="Année", example=2022)
    Date_month: int = Field(..., ge=1, le=12, description="Mois", example=3)
    Date_day: int = Field(..., ge=1, le=31, description="Jour", example=1)
    Date_dayofweek: int = Field(..., ge=0, le=6, description="Jour de la semaine (0=Lundi)", example=1)
    Date_quarter: int = Field(..., ge=1, le=4, description="Trimestre", example=1)
    Date_is_weekend: int = Field(..., ge=0, le=1, description="Week-end (0 ou 1)", example=0)
    Date_timestamp: int = Field(..., description="Timestamp (jours depuis 2020-01-01)", example=790)
    
    class Config:
        json_schema_extra = {
            "example": {
                "hotCode": "0DX",
                "RoomTypesAgr": "DOUBLE",
                "CompPrixMedian_median": 59.0,
                "price_ratio_median": 1.07,
                "Duration": 1,
                "Pm": 68.0,
                "RoomCount": 1,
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
                "NbEtoiles": 3,
                "is_event": 0,
                "Price": 63.0,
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
        }


class PredictionOutput(BaseModel):
    """Schéma pour la sortie de prédiction"""
    
    prediction: int = Field(..., description="Prédiction (0: non annulé, 1: annulé)")
    probability: float = Field(..., description="Probabilité d'annulation (0.0 à 1.0)")
    threshold: float = Field(..., description="Seuil de décision utilisé")
    risk_level: str = Field(..., description="Niveau de risque (faible/modéré/élevé)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "prediction": 1,
                "probability": 0.73,
                "threshold": 0.5,
                "risk_level": "élevé"
            }
        }


class ModelInfo(BaseModel):
    """Informations sur le modèle"""
    
    model_type: str
    model_version: str
    created_at: str
    num_features: int
    performance: dict
    
    class Config:
        json_schema_extra = {
            "example": {
                "model_type": "RandomForestClassifier",
                "model_version": "1.0",
                "created_at": "2025-01-26T10:00:00",
                "num_features": 50,
                "performance": {
                    "test": {
                        "accuracy": 0.85,
                        "roc_auc": 0.90
                    }
                }
            }
        }


class HealthCheck(BaseModel):
    """Statut de santé de l'API"""
    
    status: str = Field(..., description="Statut de l'API")
    model_loaded: bool = Field(..., description="Modèle chargé avec succès")
    message: Optional[str] = Field(None, description="Message additionnel")


class CategoricalValues(BaseModel):
    """Valeurs possibles pour les variables catégorielles"""
    
    hotCode: list = Field(..., description="Codes hôtels disponibles")
    RoomTypesAgr: list = Field(..., description="Types de chambre disponibles")
    NbEtoiles: list = Field(..., description="Nombres d'étoiles disponibles")
    RoomCount: list = Field(..., description="Nombres de chambres disponibles")
    
    class Config:
        json_schema_extra = {
            "example": {
                "hotCode": ["0DX", "0GW", "1H3", "..."],
                "RoomTypesAgr": ["AUTRES", "DOUBLE", "LODGE", "..."],
                "NbEtoiles": [1, 2, 3, 4, 5],
                "RoomCount": [0, 1, 2]
            }
        }

