"""
Chargeur de modèle et préprocesseur pour les prédictions
"""

import joblib
import pandas as pd
import numpy as np
import json
from pathlib import Path
from typing import Dict, Tuple


class ModelPredictor:
    """Classe pour charger et utiliser le modèle de prédiction"""
    
    def __init__(self, model_dir: str = "../PKL"):
        """
        Initialise le préprocesseur avec les artefacts du modèle
        
        Args:
            model_dir: Chemin vers le dossier contenant les artefacts
        """
        self.model_dir = Path(model_dir)
        self.model = None
        self.scaler = None
        self.one_hot_encoders = None
        self.label_encoders = None
        self.feature_columns = None
        self.metadata = None
        
        self._load_all_artifacts()
    
    def _load_all_artifacts(self):
        """Charge tous les artefacts nécessaires"""
        try:
            # Charger le modèle
            self.model = joblib.load(self.model_dir / "random_forest_model.pkl")
            print(f"[OK] Modèle chargé")
            
            # Charger le scaler
            self.scaler = joblib.load(self.model_dir / "scaler.pkl")
            print(f"[OK] Scaler chargé")
            
            # Charger les encoders
            self.one_hot_encoders = joblib.load(self.model_dir / "one_hot_encoders.pkl")
            print(f"[OK] OneHotEncoders chargés")
            
            self.label_encoders = joblib.load(self.model_dir / "label_encoders.pkl")
            print(f"[OK] LabelEncoders chargés")
            
            # Charger les noms de colonnes
            self.feature_columns = joblib.load(self.model_dir / "feature_columns.pkl")
            print(f"[OK] Feature columns chargées ({len(self.feature_columns)} features)")
            
            # Charger les métadonnées
            metadata_path = self.model_dir / "api_metadata.json"
            if metadata_path.exists():
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    self.metadata = json.load(f)
                print(f"[OK] Métadonnées chargées")
            
            print("\n[✓] Tous les artefacts chargés avec succès!")
            
        except Exception as e:
            print(f"[✗] Erreur lors du chargement des artefacts: {str(e)}")
            raise
    
    def preprocess_input(self, input_dict: Dict) -> np.ndarray:
        """
        Prétraite les données d'entrée pour la prédiction
        
        Args:
            input_dict: Dictionnaire contenant les données de la réservation
            
        Returns:
            Array numpy prêt pour la prédiction
        """
        # Créer un dictionnaire pour stocker toutes les features encodées
        encoded_features = {}
        
        # One-Hot Encoding pour hotCode
        if 'hotCode' in self.one_hot_encoders and 'hotCode' in input_dict:
            ohe = self.one_hot_encoders['hotCode']
            try:
                encoded = ohe.transform([[input_dict['hotCode']]])
                feature_names = [f"hotCode_{cat}" for cat in ohe.categories_[0][1:]]
                for i, fname in enumerate(feature_names):
                    encoded_features[fname] = encoded[0][i]
            except:
                # Si la valeur n'est pas dans les catégories, mettre tout à 0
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
            except:
                feature_names = [f"RoomTypesAgr_{cat}" for cat in ohe.categories_[0][1:]]
                for fname in feature_names:
                    encoded_features[fname] = 0
        
        # Label Encoding pour NbEtoiles et RoomCount
        if 'NbEtoiles' in self.label_encoders and 'NbEtoiles' in input_dict:
            le = self.label_encoders['NbEtoiles']
            try:
                encoded_features['NbEtoiles'] = le.transform([str(input_dict['NbEtoiles'])])[0]
            except:
                encoded_features['NbEtoiles'] = 0
        
        if 'RoomCount' in self.label_encoders and 'RoomCount' in input_dict:
            le = self.label_encoders['RoomCount']
            try:
                encoded_features['RoomCount'] = le.transform([str(input_dict['RoomCount'])])[0]
            except:
                encoded_features['RoomCount'] = 0
        
        # Ajouter les autres features numériques directement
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
        
        # Créer un DataFrame avec toutes les features dans le bon ordre
        df = pd.DataFrame([encoded_features])
        
        # Ajouter les colonnes manquantes avec 0
        for col in self.feature_columns:
            if col not in df.columns:
                df[col] = 0
        
        # Réordonner selon l'ordre des features du modèle
        df = df[self.feature_columns]
        
        # Standardiser les features numériques
        columns_to_scale = [
            'CompPrixMedian_median', 'price_ratio_median', 'Pm', 'Price',
            'NbHotel', 'Dispo', 'Vendu', 'OccupationRate', 'Duration', 'lead_time'
        ]
        columns_to_scale = [col for col in columns_to_scale if col in df.columns]
        
        df_scaled = df.copy()
        df_scaled[columns_to_scale] = self.scaler.transform(df[columns_to_scale])
        
        return df_scaled.values
    
    def predict(self, input_dict: Dict, threshold: float = 0.5) -> Tuple[int, float, str]:
        """
        Fait une prédiction d'annulation
        
        Args:
            input_dict: Dictionnaire contenant les données de la réservation
            threshold: Seuil de décision pour la classification
            
        Returns:
            Tuple (prediction, probability, risk_level)
        """
        # Prétraiter les données
        X = self.preprocess_input(input_dict)
        
        # Prédire la probabilité
        probability = float(self.model.predict_proba(X)[0, 1])
        
        # Classifier selon le seuil
        prediction = 1 if probability >= threshold else 0
        
        # Déterminer le niveau de risque
        if probability < 0.3:
            risk_level = "faible"
        elif probability < 0.5:
            risk_level = "faible-modéré"
        elif probability < 0.7:
            risk_level = "modéré"
        elif probability < 0.85:
            risk_level = "élevé"
        else:
            risk_level = "très élevé"
        
        return prediction, probability, risk_level
    
    def get_model_info(self) -> Dict:
        """Retourne les informations sur le modèle"""
        if self.metadata:
            return {
                'model_type': self.metadata['model_info']['model_type'],
                'model_version': self.metadata['model_info']['model_version'],
                'created_at': self.metadata['model_info']['created_at'],
                'num_features': self.metadata['features']['num_features'],
                'performance': self.metadata['performance']
            }
        return {}

