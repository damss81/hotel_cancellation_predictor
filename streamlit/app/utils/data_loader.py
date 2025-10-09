"""
Fonctions de chargement et de traitement des données
"""

import pandas as pd
import streamlit as st
from typing import Dict, Any


def load_parquet_data(uploaded_file) -> pd.DataFrame:
    """
    Charge un fichier parquet uploadé

    Args:
        uploaded_file: Fichier uploadé via st.file_uploader

    Returns:
        DataFrame pandas contenant les données
    """
    try:
        df = pd.read_parquet(uploaded_file)
        return df
    except Exception as e:
        st.error(f"Erreur lors du chargement du fichier : {str(e)}")
        return None


def get_data_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Génère un résumé statistique des données

    Args:
        df: DataFrame à analyser

    Returns:
        Dictionnaire contenant les métriques clés
    """
    summary = {}

    # Nombre total de réservations
    summary['total_reservations'] = len(df)

    # Taux d'annulation (suppose une colonne 'is_canceled' ou similaire)
    cancellation_cols = [col for col in df.columns if 'cancel' in col.lower() or 'annul' in col.lower()]

    if cancellation_cols:
        cancel_col = cancellation_cols[0]
        summary['cancellation_rate'] = (df[cancel_col].sum() / len(df)) * 100
        summary['cancel_column'] = cancel_col
    else:
        summary['cancellation_rate'] = 0
        summary['cancel_column'] = None

    # Période couverte (cherche des colonnes de date)
    date_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
    if not date_cols:
        # Cherche des colonnes qui pourraient contenir des dates
        date_cols = [col for col in df.columns if 'date' in col.lower() or 'year' in col.lower()]

    if date_cols:
        try:
            if df[date_cols[0]].dtype == 'object':
                df[date_cols[0]] = pd.to_datetime(df[date_cols[0]], errors='coerce')
            summary['date_range'] = f"{df[date_cols[0]].min()} - {df[date_cols[0]].max()}"
            summary['date_column'] = date_cols[0]
        except:
            summary['date_range'] = "Non disponible"
            summary['date_column'] = None
    else:
        summary['date_range'] = "Non disponible"
        summary['date_column'] = None

    # Colonnes catégorielles et numériques
    summary['categorical_cols'] = df.select_dtypes(include=['object', 'category']).columns.tolist()
    summary['numerical_cols'] = df.select_dtypes(include=['int64', 'float64']).columns.tolist()

    # Valeurs manquantes
    summary['missing_values'] = df.isnull().sum().to_dict()
    summary['total_missing'] = df.isnull().sum().sum()

    return summary


def get_monthly_data(df: pd.DataFrame, date_column: str = None) -> pd.DataFrame:
    """
    Agrège les données par mois

    Args:
        df: DataFrame source
        date_column: Nom de la colonne de date

    Returns:
        DataFrame agrégé par mois
    """
    if date_column is None:
        # Cherche une colonne de date
        date_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
        if not date_cols:
            date_cols = [col for col in df.columns if 'date' in col.lower()]

        if date_cols:
            date_column = date_cols[0]
        else:
            # Si pas de colonne de date, cherche année et mois
            if 'arrival_date_year' in df.columns and 'arrival_date_month' in df.columns:
                df['date'] = pd.to_datetime(df['arrival_date_year'].astype(str) + '-' +
                                           df['arrival_date_month'].astype(str) + '-01',
                                           errors='coerce')
                date_column = 'date'
            else:
                return None

    if date_column not in df.columns:
        return None

    # Convertit en datetime si nécessaire
    if df[date_column].dtype == 'object':
        df[date_column] = pd.to_datetime(df[date_column], errors='coerce')

    # Agrège par mois
    df['year_month'] = df[date_column].dt.to_period('M')
    monthly_data = df.groupby('year_month').size().reset_index(name='count')
    monthly_data['year_month'] = monthly_data['year_month'].astype(str)

    return monthly_data


def get_cancellation_stats(df: pd.DataFrame, cancel_column: str) -> Dict[str, int]:
    """
    Calcule les statistiques d'annulation

    Args:
        df: DataFrame source
        cancel_column: Nom de la colonne d'annulation

    Returns:
        Dictionnaire avec les comptages
    """
    if cancel_column not in df.columns:
        return {'Confirmé': len(df), 'Annulé': 0}

    canceled_count = df[cancel_column].sum()
    confirmed_count = len(df) - canceled_count

    return {
        'Confirmé': confirmed_count,
        'Annulé': canceled_count
    }
