"""
Script de préparation des données pour la modélisation ML
Pipeline complet de preprocessing des données de réservations hôtelières

Étapes:
1. Chargement des données mergées
2. Filtrage des données Marchés par nombre d'étoiles
3. Déduplication avec statistiques de prix
4. Calcul du OccupationRate
5. Suppression des hôtels à faible couverture
6. Intégration des données météo
7. Suppression des colonnes inutiles
8. Gestion des valeurs manquantes
9. Filtrage des outliers
10. Transformation des booléens en 0/1
11. Filtrage des réservations (lead_time < 60 jours)
12. Encodage des variables catégorielles
13. Split train/test (70/30 par date)
14. Featuring des dates
15. Standardisation
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler, LabelEncoder, OneHotEncoder
from typing import List, Dict, Tuple


class DataPreparationPipeline:
    """Pipeline de préparation des données pour ML"""
    
    def __init__(self, data_path: str, meteo_path: str = None):
        """
        Initialise le pipeline
        
        Args:
            data_path: Chemin vers le fichier de données principal
            meteo_path: Chemin vers le fichier de données météo
        """
        self.data_path = data_path
        self.meteo_path = meteo_path
        self.scaler = None
        self.one_hot_encoders = {}
        self.label_encoders = {}
        
    def load_data(self) -> pd.DataFrame:
        """Charge les données depuis le fichier parquet"""
        print("=" * 60)
        print("CHARGEMENT DES DONNÉES")
        print("=" * 60)
        df = pd.read_parquet(self.data_path)
        print(f"[OK] Données chargées: {len(df)} lignes, {len(df.columns)} colonnes")
        return df
    
    def filter_marches_by_hotel_stars(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Filtre les données de marchés pour chaque hôtel selon le même nombre d'étoiles
        
        Args:
            df: DataFrame source
            
        Returns:
            DataFrame filtré avec uniquement les marchés correspondants
        """
        print("\n" + "=" * 60)
        print("FILTRAGE DES DONNÉES MARCHÉS PAR NOMBRE D'ÉTOILES")
        print("=" * 60)
        
        # Vérifier les colonnes nécessaires
        required_cols = ['hotCode', 'CodePostal', 'NbEtoiles']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            print(f"[ERREUR] Colonnes manquantes: {missing_cols}")
            return df
        
        # Filtrer les lignes où les données de marchés sont présentes
        mask_marches = df['NbHotel'].notna()
        df_filtered = df[mask_marches].copy()
        
        print(f"[OK] Après filtrage: {len(df_filtered)} lignes")
        print(f"[-]  Lignes supprimées: {len(df) - len(df_filtered)}")
        
        # Renommer la colonne no_show
        if 'no_show' in df_filtered.columns:
            df_filtered.rename(columns={'no_show': 'is_no_show'}, inplace=True)
            print("[OK] Colonne 'no_show' renommée en 'is_no_show'")
        
        # Simplifier le code postal (garder les 2 premiers chiffres)
        df_filtered['CodePostal'] = df_filtered['CodePostal'].apply(lambda x: x[:2])
        
        return df_filtered
    
    def deduplicate_with_price_stats(self, df: pd.DataFrame, 
                                     stats_to_add: List[str] = ['mean', 'median']) -> pd.DataFrame:
        """
        Déduplique les lignes en gardant une seule ligne par combinaison 
        (hotCode, RoomTypesAgr, Date, ArrivalDate) et calcule les statistiques des prix
        
        Args:
            df: DataFrame source
            stats_to_add: Liste des statistiques à calculer ['mean', 'median']
            
        Returns:
            DataFrame dédupliqué avec statistiques des prix
        """
        print("\n" + "=" * 60)
        print(f"DÉDUPLICATION AVEC STATISTIQUES DE PRIX: {stats_to_add}")
        print("=" * 60)
        
        groupby_cols = ['hotCode', 'RoomTypesAgr', 'Date', 'ArrivalDate']
        price_cols = ['CompPrixMin', 'CompPrixMax', 'CompPrixMedian', 'price_ratio']
        
        # Filtrer les lignes avec type de chambre valide
        mask_valid = (df['RoomTypesAgr'].notna()) & (df['RoomTypesAgr'] != '')
        df_valid = df[mask_valid].copy()
        
        print(f"Lignes avec type de chambre valide: {len(df_valid)}")
        
        # Identifier les combinaisons en doublon
        duplicates_count = df_valid.groupby(groupby_cols).size()
        duplicates = duplicates_count[duplicates_count > 1]
        
        print(f"Combinaisons uniques: {len(duplicates_count)}")
        print(f"Combinaisons dupliquées: {len(duplicates)}")
        
        # Préparer l'agrégation
        agg_dict = {}
        
        # Statistiques pour les colonnes de prix
        available_price_cols = [col for col in price_cols if col in df_valid.columns]
        for col in available_price_cols:
            agg_dict[col] = stats_to_add
        
        # Première valeur pour les autres colonnes
        other_cols = [col for col in df_valid.columns if col not in groupby_cols + available_price_cols]
        for col in other_cols:
            agg_dict[col] = 'first'
        
        # Agrégation
        df_result = df_valid.groupby(groupby_cols).agg(agg_dict).round(2)
        
        # Aplatir les colonnes multi-niveaux
        new_columns = []
        for col in df_result.columns:
            if isinstance(col, tuple):
                if col[1] == 'first':
                    new_columns.append(col[0])
                else:
                    new_columns.append(f"{col[0]}_{col[1]}")
            else:
                new_columns.append(col)
        
        df_result.columns = new_columns
        df_result = df_result.reset_index()
        
        print(f"[OK] Déduplication terminée: {len(df_result)} lignes (était {len(df_valid)})")
        
        return df_result
    
    def calculate_occupation_rate(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcule le taux d'occupation: OccupationRate = 1 - available_rate
        
        Args:
            df: DataFrame source
            
        Returns:
            DataFrame avec colonne OccupationRate
        """
        print("\n" + "=" * 60)
        print("CALCUL DU TAUX D'OCCUPATION")
        print("=" * 60)
        
        df['OccupationRate'] = 1 - df['available_rate']
        print("[OK] Colonne 'OccupationRate' créée")
        
        return df
    
    def remove_low_coverage_hotels(self, df: pd.DataFrame, 
                                   hotels_to_remove: List[str] = ['25R', 'DHN']) -> pd.DataFrame:
        """
        Supprime les hôtels avec faible couverture temporelle
        
        Args:
            df: DataFrame source
            hotels_to_remove: Liste des codes hôtels à supprimer
            
        Returns:
            DataFrame filtré
        """
        print("\n" + "=" * 60)
        print("SUPPRESSION DES HÔTELS À FAIBLE COUVERTURE")
        print("=" * 60)
        
        size_before = len(df)
        df_filtered = df[~df['hotCode'].isin(hotels_to_remove)].copy()
        size_after = len(df_filtered)
        
        print(f"Hôtels supprimés: {hotels_to_remove}")
        print(f"[OK] Lignes avant: {size_before}")
        print(f"[OK] Lignes après: {size_after}")
        print(f"[-]  Lignes supprimées: {size_before - size_after}")
        
        return df_filtered
    
    def integrate_meteo_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Intègre les données météo avec gestion des prévisions et valeurs manquantes
        
        Args:
            df: DataFrame principal
            
        Returns:
            DataFrame avec données météo intégrées
        """
        if self.meteo_path is None:
            print("\n[AVERTISSEMENT]  Pas de fichier météo fourni, étape ignorée")
            return df
        
        print("\n" + "=" * 60)
        print("INTÉGRATION DES DONNÉES MÉTÉO")
        print("=" * 60)
        
        # Charger les données météo
        df_meteo = pd.read_parquet(self.meteo_path)
        df_meteo['Date'] = pd.to_datetime(df_meteo['Date'])
        df_meteo['DateImport'] = pd.to_datetime(df_meteo['DateImport'])
        
        # Renommer les colonnes
        df_meteo = df_meteo.rename(columns={
            'Date': 'ArrivalDate',
            'DateImport': 'latest_status_date',
            'HotCode': 'hotCode'
        })
        
        # Conversion Kelvin vers Celsius
        df_meteo['Temperature'] = df_meteo['Temperature'] - 273.15
        df_meteo.drop(['hotel', 'Station'], axis=1, inplace=True, errors='ignore')
        
        # Initialiser latest_status_date
        df['latest_status_date'] = df['ArrivalDate']
        
        # Gérer les annulations
        df_cancelled = df[df['is_cancelled'] == True].copy()
        if len(df_cancelled) > 0:
            df_cancelled['cancellation_date'] = df_cancelled['Date'] + pd.to_timedelta(
                df_cancelled['cancellation_time'], unit='D'
            )
            df_cancelled = df_cancelled[['Id', 'cancellation_date']].drop_duplicates()
            
            df = pd.merge(df, df_cancelled, on='Id', how='left')
            df['latest_status_date'] = df['cancellation_date'].where(
                df['cancellation_date'].notna(), df['latest_status_date']
            )
            df.drop('cancellation_date', axis=1, inplace=True)
        
        # Merger avec les données météo
        df = df.merge(
            df_meteo,
            how='left',
            left_on=['hotCode', 'ArrivalDate', 'latest_status_date'],
            right_on=['hotCode', 'ArrivalDate', 'latest_status_date']
        )
        
        # Feature indiquant si la météo est une prévision
        df['forecast_weather'] = df['Temperature'].notna()
        
        # Remplacer les valeurs manquantes par la médiane mensuelle
        df["mois"] = df["ArrivalDate"].dt.month
        medianes_meteo = df.groupby(["hotCode", "mois"])[
            ["Temperature", "Pluie", "Nuages"]
        ].median().reset_index()
        
        df = df.merge(medianes_meteo, on=["hotCode", "mois"], 
                     how="left", suffixes=("", "_median"))
        
        df["Pluie"] = df["Pluie"].fillna(df["Pluie_median"])
        df["Temperature"] = df["Temperature"].fillna(df["Temperature_median"])
        df["Nuages"] = df["Nuages"].fillna(df["Nuages_median"])
        
        df = df.drop(["mois", "Temperature_median", "Pluie_median", 
                     "Nuages_median", "latest_status_date"], axis=1)
        
        # Supprimer les lignes sans données météo
        df = df.dropna(subset=['Temperature'])
        
        print(f"[OK] Données météo intégrées: {len(df)} lignes")
        
        return df
    
    def drop_useless_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Supprime les colonnes inutiles pour la modélisation
        
        Args:
            df: DataFrame source
            
        Returns:
            DataFrame avec colonnes supprimées
        """
        print("\n" + "=" * 60)
        print("SUPPRESSION DES COLONNES INUTILES")
        print("=" * 60)
        
        col_to_drop = [
            'Id', 'Status', 'cancellation_time', 'RoomTypes', 'RateShopperID',
            'ShortName', 'EventType', 'available_rate', 'available_weightratio',
            'CompPrixMin_mean', 'CompPrixMin_median', 'CompPrixMax_mean',
            'CompPrixMax_median', 'CompPrixMedian_mean', 'price_ratio_mean',
            'NbEtoiles_y', 'Ville', 'CodePostal'
        ]
        
        existing_cols = [col for col in col_to_drop if col in df.columns]
        df = df.drop(existing_cols, axis=1)
        
        print(f"[OK] Colonnes supprimées: {len(existing_cols)}")
        print(f"   {existing_cols}")
        
        return df
    
    def handle_missing_values(self, df: pd.DataFrame, 
                             columns_to_check: List[str] = None) -> pd.DataFrame:
        """
        Gère les valeurs manquantes
        
        Args:
            df: DataFrame source
            columns_to_check: Colonnes critiques où supprimer les NaN
            
        Returns:
            DataFrame sans valeurs manquantes dans les colonnes spécifiées
        """
        print("\n" + "=" * 60)
        print("GESTION DES VALEURS MANQUANTES")
        print("=" * 60)
        
        if columns_to_check is None:
            columns_to_check = ['Price', 'CompPrixMedian_median', 'price_ratio_median']
        
        existing_cols = [col for col in columns_to_check if col in df.columns]
        
        size_before = len(df)
        df = df.dropna(subset=existing_cols)
        size_after = len(df)
        
        print(f"Colonnes vérifiées: {existing_cols}")
        print(f"[OK] Lignes avant: {size_before}")
        print(f"[OK] Lignes après: {size_after}")
        print(f"[-]  Lignes supprimées: {size_before - size_after} "
              f"({(size_before - size_after) / size_before * 100:.1f}%)")
        
        return df
    
    def filter_outliers(self, df: pd.DataFrame, 
                       numeric_cols: List[str] = None) -> pd.DataFrame:
        """
        Filtre les outliers sur les colonnes numériques (méthode IQR)
        
        Args:
            df: DataFrame source
            numeric_cols: Liste des colonnes à traiter
            
        Returns:
            DataFrame sans outliers
        """
        print("\n" + "=" * 60)
        print("FILTRAGE DES OUTLIERS (IQR)")
        print("=" * 60)
        
        if numeric_cols is None:
            numeric_cols = [
                'CompPrixMedian_median', 'price_ratio_median', 'Pm', 'Price',
                'Dispo', 'Vendu', 'OccupationRate'
            ]
        
        # Ne garder que les colonnes existantes
        numeric_cols = [col for col in numeric_cols if col in df.columns]
        
        size_before = len(df)
        
        # Comptage des outliers par colonne
        print("\nDétection des outliers par colonne:")
        for col in numeric_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
            print(f"  {col}: {len(outliers)} outliers "
                  f"({len(outliers) / len(df) * 100:.1f}%)")
        
        # Filtrage
        for col in numeric_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
        
        size_after = len(df)
        
        print(f"\n[OK] Lignes avant: {size_before}")
        print(f"[OK] Lignes après: {size_after}")
        print(f"[-]  Outliers supprimés: {size_before - size_after}")
        
        return df
    
    def convert_boolean_to_int(self, df: pd.DataFrame, 
                               boolean_cols: List[str] = None) -> pd.DataFrame:
        """
        Convertit les colonnes booléennes en 0/1
        
        Args:
            df: DataFrame source
            boolean_cols: Liste des colonnes booléennes
            
        Returns:
            DataFrame avec booléens convertis
        """
        print("\n" + "=" * 60)
        print("CONVERSION DES BOOLÉENS EN 0/1")
        print("=" * 60)
        
        if boolean_cols is None:
            boolean_cols = [
                'is_cancelled', 'is_no_show', 'is_WeekDay', 'is_WeekEndDay',
                'is_DayOff', 'is_Holidays', 'is_event', 'Flex', 'Promo', 'Web',
                'Direct', 'Corpo', 'Dayuse', 'Groupe', 'Indiv', 'Loisir', 'OTA',
                'forecast_weather'
            ]
        
        existing_cols = [col for col in boolean_cols if col in df.columns]
        df[existing_cols] = df[existing_cols].astype(int)
        
        print(f"[OK] Colonnes converties: {len(existing_cols)}")
        
        return df
    
    def filter_by_lead_time(self, df: pd.DataFrame, max_days: int = 60) -> pd.DataFrame:
        """
        Filtre les réservations avec lead_time <= max_days
        
        Args:
            df: DataFrame source
            max_days: Nombre maximum de jours de lead time
            
        Returns:
            DataFrame filtré
        """
        print("\n" + "=" * 60)
        print(f"FILTRAGE PAR LEAD TIME (<= {max_days} JOURS)")
        print("=" * 60)
        
        size_before = len(df)
        df = df[df['lead_time'] <= max_days].copy()
        size_after = len(df)
        
        # Suppression de ArrivalDate si présente
        if 'ArrivalDate' in df.columns:
            df = df.drop('ArrivalDate', axis=1)
            print("[OK] Colonne 'ArrivalDate' supprimée")
        
        print(f"[OK] Lignes avant: {size_before}")
        print(f"[OK] Lignes après: {size_after}")
        print(f"[-]  Lignes supprimées: {size_before - size_after} "
              f"({(size_before - size_after) / size_before * 100:.1f}%)")
        print(f"[INFO] Lead time max: {df['lead_time'].max()}")
        
        return df
    
    def encode_categorical_variables(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Encode les variables catégorielles (One-Hot et Label Encoding)
        
        Args:
            df: DataFrame source
            
        Returns:
            DataFrame avec variables encodées
        """
        print("\n" + "=" * 60)
        print("ENCODAGE DES VARIABLES CATÉGORIELLES")
        print("=" * 60)
        
        # Variables nominales et ordinales
        variables_nominales = ['hotCode', 'RoomTypesAgr', 'Ville', 'CodePostal']
        variables_ordinales = ['NbEtoiles', 'RoomCount']
        
        df_final = df.copy()
        
        # One-Hot Encoding pour variables nominales
        for col in variables_nominales:
            if col in df_final.columns:
                # Gérer les NaN
                df_final[col] = df_final[col].fillna('Unknown')
                
                # Créer et ajuster OneHotEncoder
                ohe = OneHotEncoder(sparse_output=False, drop='first')
                encoded_data = ohe.fit_transform(df_final[[col]])
                
                # Créer les noms de colonnes
                feature_names = [f"{col}_{cat}" for cat in ohe.categories_[0][1:]]
                
                # Créer DataFrame avec les nouvelles colonnes
                encoded_df = pd.DataFrame(encoded_data, columns=feature_names, 
                                         index=df_final.index)
                
                # Ajouter au DataFrame principal
                df_final = pd.concat([df_final, encoded_df], axis=1)
                df_final.drop(col, axis=1, inplace=True)
                
                # Sauvegarder l'encoder
                self.one_hot_encoders[col] = ohe
                print(f"  One-hot: {col} → {len(feature_names)} colonnes")
        
        # Label Encoding pour variables ordinales
        for col in variables_ordinales:
            if col in df_final.columns:
                le = LabelEncoder()
                df_final[col] = df_final[col].fillna('Unknown')
                df_final[col] = le.fit_transform(df_final[col])
                self.label_encoders[col] = le
                print(f"  Label encoding: {col}")
        
        print(f"[OK] Encodage terminé: {len(df_final.columns)} colonnes")
        
        return df_final
    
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
                            df_test: pd.DataFrame,
                            columns_to_scale: List[str] = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Standardise les features numériques (fit sur train, transform sur train et test)
        
        Args:
            df_train: DataFrame d'entraînement
            df_test: DataFrame de test
            columns_to_scale: Colonnes à standardiser
            
        Returns:
            Tuple (df_train_scaled, df_test_scaled)
        """
        print("\n" + "=" * 60)
        print("STANDARDISATION DES FEATURES")
        print("=" * 60)
        
        if columns_to_scale is None:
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
    
    def run_full_pipeline(self, output_dir: str = "output") -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Exécute le pipeline complet de préparation des données
        
        Args:
            output_dir: Répertoire de sortie pour les fichiers
            
        Returns:
            Tuple (df_train, df_test)
        """
        print("\n" + "=" * 60)
        print("DÉMARRAGE DU PIPELINE COMPLET")
        print("=" * 60)
        
        # 1. Chargement
        df = self.load_data()
        
        # 2. Filtrage marchés
        df = self.filter_marches_by_hotel_stars(df)
        
        # 3. Déduplication
        df = self.deduplicate_with_price_stats(df, stats_to_add=['mean', 'median'])
        
        # 4. Calcul OccupationRate
        df = self.calculate_occupation_rate(df)
        
        # 5. Suppression hôtels faible couverture
        df = self.remove_low_coverage_hotels(df)
        
        # 6. Intégration météo
        df = self.integrate_meteo_data(df)
        
        # 7. Suppression colonnes inutiles
        df = self.drop_useless_columns(df)
        
        # 8. Gestion valeurs manquantes
        df = self.handle_missing_values(df)
        
        # 9. Filtrage outliers
        df = self.filter_outliers(df)
        
        # 10. Conversion booléens
        df = self.convert_boolean_to_int(df)
        
        # 11. Filtrage lead_time
        df = self.filter_by_lead_time(df, max_days=60)
        
        # 12. Encodage variables catégorielles
        df = self.encode_categorical_variables(df)
        
        # 13. Split train/test
        df_train, df_test = self.split_train_test(df, train_ratio=0.7)
        
        # 14. Standardisation
        df_train, df_test = self.standardize_features(df_train, df_test)
        
        # 15. Features temporelles
        df_train = self.add_date_features(df_train)
        df_test = self.add_date_features(df_test)
        
        # 16. Sauvegarde
        Path(output_dir).mkdir(exist_ok=True)
        
        train_path = f"{output_dir}/train_prepared.parquet"
        test_path = f"{output_dir}/test_prepared.parquet"
        
        df_train.to_parquet(train_path, index=False)
        df_test.to_parquet(test_path, index=False)
        
        print("\n" + "=" * 60)
        print("PIPELINE TERMINÉ AVEC SUCCÈS")
        print("=" * 60)
        print(f"[OK] Train: {len(df_train)} lignes, {len(df_train.columns)} colonnes")
        print(f"[OK] Test: {len(df_test)} lignes, {len(df_test.columns)} colonnes")
        print(f" Fichiers sauvegardés:")
        print(f"   - {train_path}")
        print(f"   - {test_path}")
        
        return df_train, df_test


    def run_pipeline_until_step11(self, output_dir: str = "output", output_filename: str = "data_prepared_step11.csv") -> pd.DataFrame:
        """
        Exécute le pipeline jusqu'à l'étape 11 (Filtrage lead_time) et sauvegarde en CSV
        
        Args:
            output_dir: Répertoire de sortie pour le fichier
            output_filename: Nom du fichier CSV de sortie
            
        Returns:
            DataFrame préparé jusqu'à l'étape 11
        """
        print("\n" + "=" * 60)
        print("PIPELINE JUSQU'À L'ÉTAPE 11 (FILTRAGE LEAD_TIME)")
        print("=" * 60)
        
        # 1. Chargement
        df = self.load_data()
        
        # 2. Filtrage marchés
        df = self.filter_marches_by_hotel_stars(df)
        
        # 3. Déduplication
        df = self.deduplicate_with_price_stats(df, stats_to_add=['mean', 'median'])
        
        # 4. Calcul OccupationRate
        df = self.calculate_occupation_rate(df)
        
        # 5. Suppression hôtels faible couverture
        df = self.remove_low_coverage_hotels(df)
        
        # 6. Intégration météo
        df = self.integrate_meteo_data(df)
        
        # 7. Suppression colonnes inutiles
        df = self.drop_useless_columns(df)
        
        # 8. Gestion valeurs manquantes
        df = self.handle_missing_values(df)
        
        # 9. Filtrage outliers
        df = self.filter_outliers(df)
        
        # 10. Conversion booléens
        df = self.convert_boolean_to_int(df)
        
        # 11. Filtrage lead_time
        df = self.filter_by_lead_time(df, max_days=60)
        
        # Sauvegarde en CSV
        Path(output_dir).mkdir(exist_ok=True)
        output_path = f"{output_dir}/{output_filename}"
        df.to_csv(output_path, index=False)
        
        print("\n" + "=" * 60)
        print("PIPELINE TERMINÉ JUSQU'À L'ÉTAPE 11")
        print("=" * 60)
        print(f"[OK] Données: {len(df)} lignes, {len(df.columns)} colonnes")
        print(f" Fichier sauvegardé: {output_path}")
        
        if 'is_cancelled' in df.columns:
            print(f"\n[INFO] Taux d'annulation: {df['is_cancelled'].mean()*100:.2f}%")
        
        print("\nColonnes disponibles:")
        print(df.columns.tolist())
        
        return df


def main():
    """Fonction principale pour exécuter le pipeline"""
    
    # Chemins des fichiers
    data_path = "../streamlit_app/data/DataCompleteExactFiltered_H22.parquet"
    meteo_path = None  # À définir si disponible
    
    # Créer le pipeline
    pipeline = DataPreparationPipeline(data_path, meteo_path)
    
    # Exécuter le pipeline jusqu'à l'étape 11 et sauvegarder en CSV dans le dossier models
    df = pipeline.run_pipeline_until_step11(output_dir=".")
    
    # Afficher quelques statistiques finales
    print("\n" + "=" * 60)
    print("STATISTIQUES FINALES")
    print("=" * 60)
    
    print(f"\nNombre de lignes: {len(df)}")
    print(f"Nombre de colonnes: {len(df.columns)}")
    
    if 'is_cancelled' in df.columns:
        print(f"\nTaux d'annulation: {df['is_cancelled'].mean()*100:.2f}%")


if __name__ == "__main__":
    main()

