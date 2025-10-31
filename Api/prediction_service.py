"""
Service de prédiction pour l'API d'annulation de réservations hôtelières

Ce module gère le chargement du modèle ML et l'exécution des prédictions,
avec toute la logique de transformation et d'encodage des données.
"""

import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, Tuple
import logging

# Configuration du logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PredictionService:
    """
    Service centralisé pour gérer les prédictions d'annulation de réservations.
    
    Attributes:
        model: Modèle de machine learning entraîné
        scaler: Scaler pour la normalisation des features numériques
        one_hot_encoders: Encodeurs one-hot pour les variables catégorielles
        label_encoders: Encodeurs label pour les variables ordinales
        feature_columns: Liste ordonnée des colonnes attendues par le modèle
    """
    
    def __init__(self, model_dir: str = None):
        """
        Initialise le service de prédiction en chargeant tous les artefacts du modèle.
        
        Args:
            model_dir: Chemin vers le dossier contenant les artefacts du modèle
                      Si None, utilise le chemin par défaut relatif au projet
        
        Raises:
            FileNotFoundError: Si les fichiers du modèle sont introuvables
            Exception: Pour toute autre erreur de chargement
        """
        # Si model_dir n'est pas spécifié, utiliser le chemin relatif au fichier
        if model_dir is None:
            # Le fichier est dans Api/, on remonte d'un niveau vers data/models
            current_file = Path(__file__).resolve()
            project_root = current_file.parent.parent
            model_dir = project_root / "data" / "models"
        
        self.model_dir = Path(model_dir)
        self.model = None
        self.scaler = None
        self.one_hot_encoders = None
        self.label_encoders = None
        self.feature_columns = None
        self._is_loaded = False
        
        self.load_model_artifacts()
    
    def load_model_artifacts(self) -> None:
        """
        Charge tous les artefacts nécessaires pour la prédiction.
        
        Raises:
            FileNotFoundError: Si un fichier requis est manquant
            Exception: Pour toute autre erreur de chargement
        """
        try:
            logger.info(f"Chargement des artefacts depuis {self.model_dir}")
            
            # Charger le modèle principal
            model_path = self.model_dir / "model_annulation_hotel.joblib"
            if not model_path.exists():
                raise FileNotFoundError(f"Modèle non trouvé: {model_path}")
            self.model = joblib.load(model_path)
            logger.info("✓ Modèle chargé")
            
            # Charger le scaler
            scaler_path = self.model_dir / "scaler.joblib"
            if not scaler_path.exists():
                raise FileNotFoundError(f"Scaler non trouvé: {scaler_path}")
            self.scaler = joblib.load(scaler_path)
            logger.info("✓ Scaler chargé")
            
            # Charger les encodeurs
            ohe_path = self.model_dir / "one_hot_encoders.joblib"
            if not ohe_path.exists():
                raise FileNotFoundError(f"One-hot encoders non trouvés: {ohe_path}")
            self.one_hot_encoders = joblib.load(ohe_path)
            logger.info("✓ One-hot encoders chargés")
            
            le_path = self.model_dir / "label_encoders.joblib"
            if not le_path.exists():
                raise FileNotFoundError(f"Label encoders non trouvés: {le_path}")
            self.label_encoders = joblib.load(le_path)
            logger.info("✓ Label encoders chargés")
            
            # Charger les colonnes de features
            fc_path = self.model_dir / "feature_columns.joblib"
            if not fc_path.exists():
                raise FileNotFoundError(f"Feature columns non trouvées: {fc_path}")
            self.feature_columns = joblib.load(fc_path)
            logger.info(f"✓ Feature columns chargées ({len(self.feature_columns)} features)")
            
            self._is_loaded = True
            logger.info("✅ Tous les artefacts ont été chargés avec succès")
            
        except FileNotFoundError as e:
            logger.error(f" Erreur: {e}")
            raise
        except Exception as e:
            logger.error(f"Erreur lors du chargement des artefacts: {str(e)}")
            raise
    
    def is_loaded(self) -> bool:
        """Vérifie si le modèle est chargé et prêt à l'emploi."""
        return self._is_loaded
    
    def _prepare_input_dict(self, reservation_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prépare le dictionnaire d'entrée avec les transformations nécessaires.
        
        Args:
            reservation_data: Données de la réservation depuis l'API
            
        Returns:
            Dictionnaire préparé pour l'encodage
        """
        # Extraire le département du code postal
        postcode = reservation_data.get('postcode', '00000')
        dept = str(postcode).strip()[:2] if postcode else "00"
        
        # Calculer le timestamp depuis une date de référence
        reference_date = pd.Timestamp('2020-01-01')
        current_date = pd.Timestamp(
            year=reservation_data['Date_year'],
            month=reservation_data['Date_month'],
            day=reservation_data['Date_day']
        )
        Date_timestamp = (current_date - reference_date).days
        
        # Construire le dictionnaire complet
        input_dict = {
            'dept': dept,
            'RoomTypesAgr': reservation_data['RoomTypesAgr'],
            'NbEtoiles': reservation_data['NbEtoiles'],
            'RoomCount': reservation_data['RoomCount'],
            'CompPrixMedian_median': reservation_data['CompPrixMedian_median'],
            'price_ratio_median': reservation_data['price_ratio_median'],
            'Duration': reservation_data['Duration'],
            'Pm': reservation_data['Pm'],
            'Flex': int(reservation_data['Flex']),
            'Promo': int(reservation_data['Promo']),
            'Web': int(reservation_data['Web']),
            'Direct': int(reservation_data['Direct']),
            'Corpo': int(reservation_data['Corpo']),
            'Dayuse': int(reservation_data['Dayuse']),
            'Groupe': int(reservation_data['Groupe']),
            'Indiv': int(reservation_data['Indiv']),
            'Loisir': int(reservation_data['Loisir']),
            'OTA': int(reservation_data['OTA']),
            'lead_time': reservation_data['lead_time'],
            'is_no_show': int(reservation_data.get('is_no_show', False)),
            'is_WeekDay': int(reservation_data['is_WeekDay']),
            'is_WeekEndDay': int(reservation_data['is_WeekEndDay']),
            'is_DayOff': int(reservation_data['is_DayOff']),
            'is_Holidays': int(reservation_data['is_Holidays']),
            'is_event': int(reservation_data['is_event']),
            'Price': reservation_data['Price'],
            'NbHotel': reservation_data['NbHotel'],
            'Dispo': reservation_data['Dispo'],
            'Vendu': reservation_data['Vendu'],
            'OccupationRate': reservation_data['OccupationRate'],
            'Date_year': reservation_data['Date_year'],
            'Date_month': reservation_data['Date_month'],
            'Date_day': reservation_data['Date_day'],
            'Date_dayofweek': reservation_data['Date_dayofweek'],
            'Date_quarter': reservation_data['Date_quarter'],
            'Date_is_weekend': int(reservation_data['Date_is_weekend']),
            'Date_timestamp': Date_timestamp
        }
        
        # Ajouter hotCode seulement s'il est fourni
        if 'hotCode' in reservation_data and reservation_data['hotCode'] is not None:
            input_dict['hotCode'] = reservation_data['hotCode']
        
        return input_dict
    
    def _encode_input_data(self, input_dict: Dict[str, Any]) -> pd.DataFrame:
        """
        Encode les données d'entrée selon les transformations du modèle.
        
        Args:
            input_dict: Dictionnaire des données préparées
            
        Returns:
            DataFrame encodé prêt pour la prédiction
        """
        encoded_features = {}
        
        # One-Hot Encoding pour dept
        if 'dept' in self.one_hot_encoders and 'dept' in input_dict:
            ohe = self.one_hot_encoders['dept']
            try:
                encoded = ohe.transform([[input_dict['dept']]])
                feature_names = [f"dept_{cat}" for cat in ohe.categories_[0][1:]]  # drop='first'
                for i, fname in enumerate(feature_names):
                    encoded_features[fname] = encoded[0][i]
            except Exception:
                # Catégorie inconnue -> tout à 0
                feature_names = [f"dept_{cat}" for cat in ohe.categories_[0][1:]]
                for fname in feature_names:
                    encoded_features[fname] = 0
        
        # One-Hot Encoding pour hotCode
        if 'hotCode' in self.one_hot_encoders and 'hotCode' in input_dict:
            ohe = self.one_hot_encoders['hotCode']
            try:
                encoded = ohe.transform([[input_dict['hotCode']]])
                feature_names = [f"hotCode_{cat}" for cat in ohe.categories_[0][1:]]
                for i, fname in enumerate(feature_names):
                    encoded_features[fname] = encoded[0][i]
            except Exception:
                feature_names = [f"hotCode_{cat}" for cat in ohe.categories_[0][1:]]
                for fname in feature_names:
                    encoded_features[fname] = 0
        
        # One-Hot Encoding pour RoomTypesAgr
        if 'RoomTypesAgr' in self.one_hot_encoders and 'RoomTypesAgr' in input_dict:
            ohe = self.one_hot_encoders['RoomTypesAgr']
            try:
                encoded = ohe.transform([[input_dict['RoomTypesAgr']]])
                feature_names = [f"RoomTypesAgr_{cat}" for cat in ohe.categories_[0][1:]]
                for i, fname in enumerate(feature_names):
                    encoded_features[fname] = encoded[0][i]
            except Exception:
                feature_names = [f"RoomTypesAgr_{cat}" for cat in ohe.categories_[0][1:]]
                for fname in feature_names:
                    encoded_features[fname] = 0
        
        # Label Encoding pour NbEtoiles et RoomCount
        if 'NbEtoiles' in self.label_encoders and 'NbEtoiles' in input_dict:
            le = self.label_encoders['NbEtoiles']
            try:
                encoded_features['NbEtoiles'] = le.transform([str(input_dict['NbEtoiles'])])[0]
            except Exception:
                encoded_features['NbEtoiles'] = 0
        
        if 'RoomCount' in self.label_encoders and 'RoomCount' in input_dict:
            le = self.label_encoders['RoomCount']
            try:
                encoded_features['RoomCount'] = le.transform([str(input_dict['RoomCount'])])[0]
            except Exception:
                encoded_features['RoomCount'] = 0
        
        # Ajouter les features numériques directement
        numeric_features = [
            'CompPrixMedian_median', 'price_ratio_median', 'Duration', 'Pm',
            'Flex', 'Promo', 'Web', 'Direct', 'Corpo', 'Dayuse', 'Groupe', 
            'Indiv', 'Loisir', 'OTA', 'lead_time', 'is_no_show', 'is_WeekDay',
            'is_WeekEndDay', 'is_DayOff', 'is_Holidays', 'is_event', 'Price',
            'NbHotel', 'Dispo', 'Vendu', 'OccupationRate',
            'Date_year', 'Date_month', 'Date_day', 'Date_dayofweek',
            'Date_quarter', 'Date_is_weekend', 'Date_timestamp'
        ]
        
        for feat in numeric_features:
            if feat in input_dict:
                encoded_features[feat] = input_dict[feat]
        
        # Créer un DataFrame
        df = pd.DataFrame([encoded_features])
        
        # Ajouter les colonnes manquantes avec 0
        for col in self.feature_columns:
            if col not in df.columns:
                df[col] = 0
        
        # Réordonner selon l'ordre des features du modèle
        df = df[self.feature_columns]
        
        return df
    
    def _scale_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Applique le scaling sur les features numériques.
        
        Args:
            df: DataFrame encodé
            
        Returns:
            DataFrame avec features scalées
        """
        df_scaled = df.copy()
        
        # Colonnes à scaler (définies lors de l'entraînement)
        columns_to_scale = [
            'CompPrixMedian_median', 'price_ratio_median', 'Pm', 'Price',
            'NbHotel', 'Dispo', 'Vendu', 'OccupationRate', 'Duration', 'lead_time'
        ]
        
        # Ne garder que les colonnes présentes dans le DataFrame
        columns_to_scale = [col for col in columns_to_scale if col in df_scaled.columns]
        
        if columns_to_scale:
            df_scaled[columns_to_scale] = self.scaler.transform(df[columns_to_scale])
        
        return df_scaled
    
    def _get_risk_level(self, probability: float) -> str:
        """
        Détermine le niveau de risque en fonction de la probabilité.
        
        Args:
            probability: Probabilité d'annulation (0.0 à 1.0)
            
        Returns:
            Niveau de risque: "Faible", "Modéré", "Élevé", ou "Très Élevé"
        """
        if probability < 0.3:
            return "Faible"
        elif probability < 0.5:
            return "Modéré"
        elif probability < 0.8:
            return "Élevé"
        else:
            return "Très Élevé"
    
    def _get_recommendation(self, probability: float, prediction: int) -> str:
        """
        Génère une recommandation basée sur la prédiction.
        
        Args:
            probability: Probabilité d'annulation
            prediction: Prédiction binaire (0 ou 1)
            
        Returns:
            Recommandation textuelle
        """
        if prediction == 1:
            if probability > 0.8:
                return (
                    "Risque Très Élevé d'Annulation (>80%): "
                    "Appliquer une politique d'annulation stricte, "
                    "exiger un paiement complet et contacter le client pour confirmation. "
                    "Surréservation recommandée sur ce créneau."
                )
            elif probability > 0.6:
                return (
                    "Risque Élevé d'Annulation (60-80%): "
                    "Envoyer un email de confirmation, "
                    "proposer une offre pour sécuriser la réservation, "
                    "et mettre en place des rappels automatiques."
                )
            else:
                return (
                    "Risque Modéré d'Annulation (50-60%): "
                    "Envoyer un email de bienvenue avec informations pratiques "
                    "et proposer des services additionnels."
                )
        else:
            return (
                "Réservation Fiable (<50%): "
                "Traitement standard de la réservation. "
                "Opportunité d'upselling - proposer des upgrades ou services premium."
            )
    
    def predict(
        self,
        reservation_data: Dict[str, Any],
        threshold: float = 0.5
    ) -> Dict[str, Any]:
        """
        Effectue une prédiction pour une réservation.
        
        Args:
            reservation_data: Dictionnaire contenant les données de la réservation
            threshold: Seuil de décision pour la classification (par défaut 0.5)
            
        Returns:
            Dictionnaire contenant la prédiction et les métadonnées
            
        Raises:
            ValueError: Si le modèle n'est pas chargé ou si les données sont invalides
        """
        if not self.is_loaded():
            raise ValueError("Le modèle n'est pas chargé. Impossible de faire une prédiction.")
        
        try:
            # Étape 1: Préparer les données
            input_dict = self._prepare_input_dict(reservation_data)
            
            # Étape 2: Encoder les données
            df_encoded = self._encode_input_data(input_dict)
            
            # Étape 3: Scaler les features
            df_scaled = self._scale_features(df_encoded)
            
            # Étape 4: Prédiction
            probability = float(self.model.predict_proba(df_scaled.values)[0, 1])
            prediction = 1 if probability >= threshold else 0
            
            # Étape 5: Calculer la confiance
            confidence = abs(probability - 0.5) * 2
            
            # Étape 6: Déterminer le niveau de risque et la recommandation
            risk_level = self._get_risk_level(probability)
            recommendation = self._get_recommendation(probability, prediction)
            
            # Extraire l'IdResa des données de réservation
            id_resa = reservation_data.get("IdResa", "")
            
            return {
                "IdResa": id_resa,
                "prediction": prediction,
                "probability": probability,
                "confidence": confidence,
                "risk_level": risk_level,
                "recommendation": recommendation,
                "threshold_used": threshold
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la prédiction: {str(e)}")
            raise ValueError(f"Erreur lors de la prédiction: {str(e)}")
    
    def predict_batch(
        self,
        reservations: list[Dict[str, Any]],
        threshold: float = 0.5
    ) -> Tuple[list[Dict[str, Any]], int]:
        """
        Effectue des prédictions pour un lot de réservations.
        
        Args:
            reservations: Liste de dictionnaires de réservations
            threshold: Seuil de décision pour la classification
            
        Returns:
            Tuple contenant la liste des prédictions et le nombre de réservations à haut risque
        """
        predictions = []
        high_risk_count = 0
        
        for reservation in reservations:
            try:
                pred = self.predict(reservation, threshold)
                predictions.append(pred)
                
                if pred["prediction"] == 1 and pred["probability"] > 0.6:
                    high_risk_count += 1
                    
            except Exception as e:
                logger.error(f"Erreur pour une réservation: {str(e)}")
                # Ajouter une prédiction par défaut en cas d'erreur
                id_resa = reservation.get("IdResa", "")
                predictions.append({
                    "IdResa": id_resa,
                    "prediction": 0,
                    "probability": 0.0,
                    "confidence": 0.0,
                    "risk_level": "Inconnu",
                    "recommendation": f"Erreur lors de la prédiction: {str(e)}",
                    "threshold_used": threshold
                })
        
        return predictions, high_risk_count
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Retourne les informations sur le modèle chargé.
        
        Returns:
            Dictionnaire contenant les métadonnées du modèle
        """
        if not self.is_loaded():
            return {"error": "Modèle non chargé"}
        
        return {
            "model_type": str(type(self.model).__name__),
            "features_count": len(self.feature_columns),
            "feature_names": self.feature_columns,
            "training_date": None,  # À compléter si disponible
            "performance_metrics": None  # À compléter si disponible
        }

