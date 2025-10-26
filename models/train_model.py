"""
Script d'entraînement du modèle de prédiction d'annulation
Charge les données préparées à l'étape 11 et entraîne un RandomForestClassifier

Étapes:
1. Chargement des données CSV
2. Split train/test (70/30 par date)
3. Encodage des variables catégorielles
4. Featuring des dates
5. Standardisation
6. Entraînement RandomForestClassifier
7. Évaluation du modèle
8. Sauvegarde du modèle et des encoders
"""

import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder, OneHotEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, accuracy_score
from typing import Tuple, Dict
import joblib
import json
from datetime import datetime


class ModelTrainer:
    """Classe pour l'entraînement du modèle de prédiction d'annulation"""
    
    def __init__(self, data_path: str):
        """
        Initialise le trainer
        
        Args:
            data_path: Chemin vers le fichier CSV des données préparées
        """
        self.data_path = data_path
        self.scaler = None
        self.one_hot_encoders = {}
        self.label_encoders = {}
        self.model = None
        self.feature_columns = None
        self.model_params = {}
        self.metrics = {}
        self.feature_importance_dict = {}
        
    def load_data(self) -> pd.DataFrame:
        """Charge les données depuis le fichier CSV"""
        print("=" * 60)
        print("CHARGEMENT DES DONNÉES")
        print("=" * 60)
        df = pd.read_csv(self.data_path)
        print(f"[OK] Données chargées: {len(df)} lignes, {len(df.columns)} colonnes")
        
        # Convertir la colonne Date en datetime
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
        
        return df
    
    def split_train_test(self, df: pd.DataFrame, 
                        train_ratio: float = 0.7) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Sépare les données en train/test par date
        
        Args:
            df: DataFrame source
            train_ratio: Proportion de données pour le train
            
        Returns:
            Tuple (df_train, df_test)
        """
        print("\n" + "=" * 60)
        print(f"SPLIT TRAIN/TEST ({int(train_ratio*100)}/{int((1-train_ratio)*100)})")
        print("=" * 60)
        
        # Récupérer les dates uniques et les trier
        unique_dates = df['Date'].dropna().unique()
        unique_dates = np.sort(unique_dates)
        
        print(f"Période totale: {unique_dates.min()} → {unique_dates.max()}")
        print(f"Nombre de dates uniques: {len(unique_dates)}")
        
        # Calculer le point de séparation
        split_index = int(len(unique_dates) * train_ratio)
        split_date = unique_dates[split_index]
        
        print(f"Date de séparation: {split_date}")
        
        # Diviser le DataFrame
        df_train = df[df['Date'] < split_date].copy()
        df_test = df[df['Date'] >= split_date].copy()
        
        print(f"\n[OK] Train: {len(df_train)} lignes ({len(df_train)/len(df)*100:.1f}%)")
        print(f"[OK] Test: {len(df_test)} lignes ({len(df_test)/len(df)*100:.1f}%)")
        print(f" Date max train: {df_train['Date'].max()}")
        print(f" Date min test: {df_test['Date'].min()}")
        
        return df_train, df_test
    
    def encode_categorical_variables(self, df_train: pd.DataFrame, 
                                     df_test: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Encode les variables catégorielles (One-Hot et Label Encoding)
        Fit sur train, transform sur train et test
        
        Args:
            df_train: DataFrame d'entraînement
            df_test: DataFrame de test
            
        Returns:
            Tuple (df_train_encoded, df_test_encoded)
        """
        print("\n" + "=" * 60)
        print("ENCODAGE DES VARIABLES CATÉGORIELLES")
        print("=" * 60)
        
        # Variables nominales et ordinales
        variables_nominales = ['hotCode', 'RoomTypesAgr']
        variables_ordinales = ['NbEtoiles', 'RoomCount']
        
        df_train_final = df_train.copy()
        df_test_final = df_test.copy()
        
        # One-Hot Encoding pour variables nominales
        for col in variables_nominales:
            if col in df_train_final.columns:
                # Gérer les NaN
                df_train_final[col] = df_train_final[col].fillna('Unknown')
                df_test_final[col] = df_test_final[col].fillna('Unknown')
                
                # Créer et ajuster OneHotEncoder sur train
                ohe = OneHotEncoder(sparse_output=False, drop='first', handle_unknown='ignore')
                train_encoded = ohe.fit_transform(df_train_final[[col]])
                test_encoded = ohe.transform(df_test_final[[col]])
                
                # Créer les noms de colonnes
                feature_names = [f"{col}_{cat}" for cat in ohe.categories_[0][1:]]
                
                # Créer DataFrames avec les nouvelles colonnes
                train_encoded_df = pd.DataFrame(train_encoded, columns=feature_names, 
                                              index=df_train_final.index)
                test_encoded_df = pd.DataFrame(test_encoded, columns=feature_names, 
                                             index=df_test_final.index)
                
                # Ajouter au DataFrame principal
                df_train_final = pd.concat([df_train_final, train_encoded_df], axis=1)
                df_test_final = pd.concat([df_test_final, test_encoded_df], axis=1)
                
                df_train_final.drop(col, axis=1, inplace=True)
                df_test_final.drop(col, axis=1, inplace=True)
                
                # Sauvegarder l'encoder
                self.one_hot_encoders[col] = ohe
                print(f"  One-hot: {col} → {len(feature_names)} colonnes")
        
        # Label Encoding pour variables ordinales
        for col in variables_ordinales:
            if col in df_train_final.columns:
                le = LabelEncoder()
                df_train_final[col] = df_train_final[col].fillna('Unknown')
                df_test_final[col] = df_test_final[col].fillna('Unknown')
                
                # Fit sur train, transform sur train et test
                df_train_final[col] = le.fit_transform(df_train_final[col])
                df_test_final[col] = le.transform(df_test_final[col])
                
                self.label_encoders[col] = le
                print(f"  Label encoding: {col}")
        
        print(f"[OK] Encodage terminé: {len(df_train_final.columns)} colonnes")
        
        return df_train_final, df_test_final
    
    def add_date_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Ajoute des features temporelles à partir de la colonne Date
        
        Args:
            df: DataFrame source
            
        Returns:
            DataFrame avec features temporelles
        """
        print("\n" + "=" * 60)
        print("AJOUT DES FEATURES TEMPORELLES")
        print("=" * 60)
        
        df = df.copy()
        
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
            
            # Extraction des composantes temporelles
            df['Date_year'] = df['Date'].dt.year
            df['Date_month'] = df['Date'].dt.month
            df['Date_day'] = df['Date'].dt.day
            df['Date_dayofweek'] = df['Date'].dt.dayofweek
            df['Date_quarter'] = df['Date'].dt.quarter
            df['Date_is_weekend'] = (df['Date'].dt.dayofweek >= 5).astype(int)
            
            # Timestamp (nombre de jours depuis une date de référence)
            reference_date = pd.Timestamp('2020-01-01')
            df['Date_timestamp'] = (df['Date'] - reference_date).dt.days
            
            print("[OK] Features temporelles créées:")
            print("   - year, month, day, dayofweek, quarter")
            print("   - is_weekend, timestamp")
            
            # Suppression de la colonne Date
            df = df.drop('Date', axis=1)
            print("[OK] Colonne 'Date' supprimée")
        
        return df
    
    def standardize_features(self, df_train: pd.DataFrame, 
                            df_test: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Standardise les features numériques (fit sur train, transform sur train et test)
        
        Args:
            df_train: DataFrame d'entraînement
            df_test: DataFrame de test
            
        Returns:
            Tuple (df_train_scaled, df_test_scaled)
        """
        print("\n" + "=" * 60)
        print("STANDARDISATION DES FEATURES")
        print("=" * 60)
        
        # Colonnes à standardiser (features numériques continues)
        columns_to_scale = [
            'CompPrixMedian_median', 'price_ratio_median', 'Pm', 'Price',
            'NbHotel', 'Dispo', 'Vendu', 'OccupationRate', 'Duration', 'lead_time'
        ]
        
        # Ne garder que les colonnes existantes
        columns_to_scale = [col for col in columns_to_scale 
                           if col in df_train.columns and col in df_test.columns]
        
        self.scaler = StandardScaler()
        
        df_train_scaled = df_train.copy()
        df_test_scaled = df_test.copy()
        
        # Fit sur train, transform sur train et test
        df_train_scaled[columns_to_scale] = self.scaler.fit_transform(df_train[columns_to_scale])
        df_test_scaled[columns_to_scale] = self.scaler.transform(df_test[columns_to_scale])
        
        print(f"[OK] Colonnes standardisées: {len(columns_to_scale)}")
        print(f"   {columns_to_scale}")
        
        return df_train_scaled, df_test_scaled
    
    def prepare_train_test_data(self, df_train: pd.DataFrame, 
                               df_test: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Sépare les features et la target
        
        Args:
            df_train: DataFrame d'entraînement
            df_test: DataFrame de test
            
        Returns:
            Tuple (X_train, X_test, y_train, y_test)
        """
        print("\n" + "=" * 60)
        print("PRÉPARATION DES DONNÉES POUR L'ENTRAÎNEMENT")
        print("=" * 60)
        
        # Target
        target_col = 'is_cancelled'
        
        if target_col not in df_train.columns:
            raise ValueError(f"Colonne target '{target_col}' non trouvée dans les données")
        
        y_train = df_train[target_col].values
        y_test = df_test[target_col].values
        
        # Features
        X_train = df_train.drop(target_col, axis=1)
        X_test = df_test.drop(target_col, axis=1)
        
        # Sauvegarder les noms des colonnes features
        self.feature_columns = X_train.columns.tolist()
        
        print(f"[OK] X_train: {X_train.shape}")
        print(f"[OK] X_test: {X_test.shape}")
        print(f"[OK] y_train: {y_train.shape} - Taux annulation: {y_train.mean()*100:.2f}%")
        print(f"[OK] y_test: {y_test.shape} - Taux annulation: {y_test.mean()*100:.2f}%")
        print(f"\n Nombre de features: {len(self.feature_columns)}")
        
        return X_train.values, X_test.values, y_train, y_test
    
    def train_random_forest(self, X_train: np.ndarray, y_train: np.ndarray,
                           n_estimators: int = 500,
                           max_depth: int = 82,
                           min_samples_split: int = 40,
                           max_features: str = 'sqrt',
                           criterion: str = 'gini',
                           bootstrap: bool = True,
                           random_state: int = 42) -> RandomForestClassifier:
        """
        Entraîne un RandomForestClassifier
        
        Args:
            X_train: Features d'entraînement
            y_train: Target d'entraînement
            n_estimators: Nombre d'arbres
            max_depth: Profondeur maximale
            min_samples_split: Nombre minimum d'échantillons pour split
            max_features: Nombre de features à considérer
            criterion: Critère de split
            bootstrap: Utiliser bootstrap
            random_state: Graine aléatoire
            
        Returns:
            Modèle RandomForest entraîné
        """
        print("\n" + "=" * 60)
        print("ENTRAÎNEMENT RANDOMFORESTCLASSIFIER")
        print("=" * 60)
        
        print("\nParamètres du modèle:")
        print(f"  - n_estimators: {n_estimators}")
        print(f"  - max_depth: {max_depth}")
        print(f"  - min_samples_split: {min_samples_split}")
        print(f"  - max_features: {max_features}")
        print(f"  - criterion: {criterion}")
        print(f"  - bootstrap: {bootstrap}")
        print(f"  - random_state: {random_state}")
        
        # Créer le modèle
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            max_features=max_features,
            criterion=criterion,
            bootstrap=bootstrap,
            random_state=random_state,
            n_jobs=-1,  # Utiliser tous les CPU
            verbose=1
        )
        
        print("\n Début de l'entraînement...")
        self.model.fit(X_train, y_train)
        print("[OK] Entraînement terminé!")
        
        # Sauvegarder les paramètres du modèle pour l'API
        self.model_params = {
            'n_estimators': n_estimators,
            'max_depth': max_depth,
            'min_samples_split': min_samples_split,
            'max_features': max_features,
            'criterion': criterion,
            'bootstrap': bootstrap,
            'random_state': random_state
        }
        
        return self.model
    
    def evaluate_model(self, X_train: np.ndarray, X_test: np.ndarray,
                      y_train: np.ndarray, y_test: np.ndarray):
        """
        Évalue le modèle sur train et test
        
        Args:
            X_train: Features d'entraînement
            X_test: Features de test
            y_train: Target d'entraînement
            y_test: Target de test
        """
        print("\n" + "=" * 60)
        print("ÉVALUATION DU MODÈLE")
        print("=" * 60)
        
        # Prédictions
        y_train_pred = self.model.predict(X_train)
        y_test_pred = self.model.predict(X_test)
        
        y_train_proba = self.model.predict_proba(X_train)[:, 1]
        y_test_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Scores train
        train_accuracy = accuracy_score(y_train, y_train_pred)
        train_roc_auc = roc_auc_score(y_train, y_train_proba)
        
        print("\n PERFORMANCE SUR TRAIN:")
        print(f"Accuracy: {train_accuracy:.4f}")
        print(f"ROC-AUC: {train_roc_auc:.4f}")
        
        # Scores test
        test_accuracy = accuracy_score(y_test, y_test_pred)
        test_roc_auc = roc_auc_score(y_test, y_test_proba)
        
        print("\n PERFORMANCE SUR TEST:")
        print(f"Accuracy: {test_accuracy:.4f}")
        print(f"ROC-AUC: {test_roc_auc:.4f}")
        
        # Sauvegarder les métriques pour l'API
        self.metrics = {
            'train': {
                'accuracy': float(train_accuracy),
                'roc_auc': float(train_roc_auc)
            },
            'test': {
                'accuracy': float(test_accuracy),
                'roc_auc': float(test_roc_auc)
            }
        }
        
        # Classification report
        print("\n CLASSIFICATION REPORT (TEST):")
        print(classification_report(y_test, y_test_pred))
        
        # Matrice de confusion (inversée: lignes=prédiction, colonnes=réalité)
        print(" MATRICE DE CONFUSION (TEST):")
        cm = confusion_matrix(y_test, y_test_pred)
        cm_transposed = cm.T
        print("                  Réel: Non Annulé    Réel: Annulé")
        print(f"Préd: Non Annulé  {cm_transposed[0,0]:16d}  {cm_transposed[0,1]:13d}")
        print(f"Préd: Annulé      {cm_transposed[1,0]:16d}  {cm_transposed[1,1]:13d}")
        print(f"\nVrai Négatif: {cm[0,0]}, Faux Positif: {cm[0,1]}")
        print(f"Faux Négatif: {cm[1,0]}, Vrai Positif: {cm[1,1]}")
        
        # Feature importance (top 20)
        if self.feature_columns:
            print("\n TOP 20 FEATURES IMPORTANTES:")
            feature_importance = pd.DataFrame({
                'feature': self.feature_columns,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            # Sauvegarder toutes les importances pour l'API
            self.feature_importance_dict = dict(zip(
                feature_importance['feature'].tolist(),
                [float(x) for x in feature_importance['importance'].tolist()]
            ))
            
            for idx, row in feature_importance.head(20).iterrows():
                print(f"  {row['feature']}: {row['importance']:.4f}")
    
    def save_model_and_encoders(self, output_dir: str = "output"):
        """
        Sauvegarde le modèle et tous les encoders/scaler
        
        Args:
            output_dir: Répertoire de sortie
        """
        print("\n" + "=" * 60)
        print("SAUVEGARDE DU MODÈLE ET DES ENCODERS")
        print("=" * 60)
        
        Path(output_dir).mkdir(exist_ok=True)
        
        # Sauvegarder le modèle
        model_path = f"{output_dir}/random_forest_model.pkl"
        joblib.dump(self.model, model_path)
        print(f"[OK] Modèle sauvegardé: {model_path}")
        
        # Sauvegarder le scaler
        if self.scaler:
            scaler_path = f"{output_dir}/scaler.pkl"
            joblib.dump(self.scaler, scaler_path)
            print(f"[OK] Scaler sauvegardé: {scaler_path}")
        
        # Sauvegarder les OneHotEncoders
        if self.one_hot_encoders:
            ohe_path = f"{output_dir}/one_hot_encoders.pkl"
            joblib.dump(self.one_hot_encoders, ohe_path)
            print(f"[OK] OneHotEncoders sauvegardés: {ohe_path}")
        
        # Sauvegarder les LabelEncoders
        if self.label_encoders:
            le_path = f"{output_dir}/label_encoders.pkl"
            joblib.dump(self.label_encoders, le_path)
            print(f"[OK] LabelEncoders sauvegardés: {le_path}")
        
        # Sauvegarder les noms de colonnes features
        if self.feature_columns:
            features_path = f"{output_dir}/feature_columns.pkl"
            joblib.dump(self.feature_columns, features_path)
            print(f"[OK] Feature columns sauvegardées: {features_path}")
        
        # Sauvegarder les métadonnées pour l'API REST
        self._save_api_metadata(output_dir)
        
        print("\n[OK] Tous les artefacts ont été sauvegardés!")
    
    def _save_api_metadata(self, output_dir: str):
        """
        Sauvegarde les métadonnées nécessaires pour l'API REST
        
        Args:
            output_dir: Répertoire de sortie
        """
        # Collecter les catégories des variables catégorielles
        categorical_info = {}
        
        # OneHotEncoders
        for col, encoder in self.one_hot_encoders.items():
            categorical_info[col] = {
                'type': 'one_hot',
                'categories': [str(cat) for cat in encoder.categories_[0].tolist()]
            }
        
        # LabelEncoders
        for col, encoder in self.label_encoders.items():
            categorical_info[col] = {
                'type': 'label',
                'categories': [str(cat) for cat in encoder.classes_.tolist()]
            }
        
        # Colonnes à standardiser
        columns_to_scale = [
            'CompPrixMedian_median', 'price_ratio_median', 'Pm', 'Price',
            'NbHotel', 'Dispo', 'Vendu', 'OccupationRate', 'Duration', 'lead_time'
        ]
        
        # Créer un exemple de données d'entrée
        example_input = {
            'hotCode': '0DX',
            'RoomTypesAgr': 'DOUBLE',
            'CompPrixMedian_median': 59.0,
            'price_ratio_median': 1.07,
            'Duration': 1,
            'Pm': 68.0,
            'RoomCount': 1,
            'Flex': 1,
            'Promo': 0,
            'Web': 1,
            'Direct': 0,
            'Corpo': 0,
            'Dayuse': 0,
            'Groupe': 0,
            'Indiv': 0,
            'Loisir': 0,
            'OTA': 1,
            'lead_time': 2,
            'is_no_show': 0,
            'is_WeekDay': 1,
            'is_WeekEndDay': 0,
            'is_DayOff': 0,
            'is_Holidays': 1,
            'NbEtoiles': 3,
            'is_event': 0,
            'Price': 63.0,
            'NbHotel': 1,
            'Dispo': 63,
            'Vendu': 27,
            'OccupationRate': 0.43,
            'Date_year': 2022,
            'Date_month': 3,
            'Date_day': 1,
            'Date_dayofweek': 1,
            'Date_quarter': 1,
            'Date_is_weekend': 0,
            'Date_timestamp': 790
        }
        
        # Créer le dictionnaire de métadonnées
        metadata = {
            'model_info': {
                'model_type': 'RandomForestClassifier',
                'model_version': '1.0',
                'created_at': datetime.now().isoformat(),
                'data_source': self.data_path,
                'parameters': self.model_params
            },
            'performance': self.metrics,
            'features': {
                'feature_names': self.feature_columns,
                'num_features': len(self.feature_columns) if self.feature_columns else 0,
                'feature_importance': self.feature_importance_dict
            },
            'preprocessing': {
                'categorical_variables': categorical_info,
                'columns_to_scale': columns_to_scale,
                'scaler_type': 'StandardScaler'
            },
            'input_schema': {
                'required_fields': list(example_input.keys()),
                'example': example_input
            },
            'output_schema': {
                'prediction': 'int (0: non_cancelled, 1: cancelled)',
                'probability': 'float (0.0 to 1.0)',
                'threshold_default': 0.5
            }
        }
        
        # Sauvegarder en JSON
        metadata_path = f"{output_dir}/api_metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        print(f"[OK] Métadonnées API sauvegardées: {metadata_path}")
    
    def run_full_training_pipeline(self, output_dir: str = "output"):
        """
        Exécute le pipeline complet d'entraînement
        
        Args:
            output_dir: Répertoire de sortie
        """
        print("\n" + "=" * 60)
        print("DÉMARRAGE DU PIPELINE D'ENTRAÎNEMENT")
        print("=" * 60)
        
        # 1. Chargement des données
        df = self.load_data()
        
        # 2. Split train/test
        df_train, df_test = self.split_train_test(df, train_ratio=0.7)
        
        # 3. Encodage des variables catégorielles
        df_train, df_test = self.encode_categorical_variables(df_train, df_test)
        
        # 4. Featuring des dates
        df_train = self.add_date_features(df_train)
        df_test = self.add_date_features(df_test)
        
        # 5. Standardisation
        df_train, df_test = self.standardize_features(df_train, df_test)
        
        # 6. Préparation des données
        X_train, X_test, y_train, y_test = self.prepare_train_test_data(df_train, df_test)
        
        # 7. Entraînement du modèle
        self.train_random_forest(
            X_train, y_train,
            n_estimators=500,
            max_depth=82,
            min_samples_split=40,
            max_features='sqrt',
            criterion='gini',
            bootstrap=True
        )
        
        # 8. Évaluation
        self.evaluate_model(X_train, X_test, y_train, y_test)
        
        # 9. Sauvegarde
        self.save_model_and_encoders(output_dir)
        
        print("\n" + "=" * 60)
        print("PIPELINE TERMINÉ AVEC SUCCÈS!")
        print("=" * 60)


def main():
    """Fonction principale pour exécuter l'entraînement"""
    
    # Chemin vers le fichier CSV préparé (dans le dossier models)
    data_path = "data_prepared_step11.csv"
    
    # Créer le trainer
    trainer = ModelTrainer(data_path)
    
    # Exécuter le pipeline complet et sauvegarder dans le dossier PKL
    trainer.run_full_training_pipeline(output_dir="PKL")


if __name__ == "__main__":
    main()

