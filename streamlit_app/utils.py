"""
Utilitaires pour le chargement des données

Ce module gère le chargement automatique et le cache des fichiers Parquet
utilisés dans l'application Streamlit.
"""

import streamlit as st
import pandas as pd
from pathlib import Path

# Chemin vers le dossier contenant les données
DATA_DIR = Path(__file__).parent / "data"


@st.cache_data
def load_data(filename: str) -> pd.DataFrame:
    """
    Charge un fichier Parquet avec mise en cache automatique.

    Args:
        filename: Nom du fichier Parquet (ex: "data_exploration.parquet")

    Returns:
        DataFrame pandas contenant les données

    Example:
        df = load_data("data_exploration.parquet")
    """
    file_path = DATA_DIR / filename

    if not file_path.exists():
        st.error(f"❌ Fichier non trouvé : {file_path}")
        st.stop()

    try:
        df = pd.read_parquet(file_path)
        return df
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement de {filename}: {str(e)}")
        st.stop()


@st.cache_data
def load_multiple_data(filenames: list) -> dict:
    """
    Charge plusieurs fichiers Parquet simultanément.

    Args:
        filenames: Liste des noms de fichiers à charger

    Returns:
        Dictionnaire {filename: DataFrame}

    Example:
        data = load_multiple_data(["train.parquet", "test.parquet"])
        df_train = data["train.parquet"]
    """
    data_dict = {}
    for filename in filenames:
        data_dict[filename] = load_data(filename)
    return data_dict


@st.cache_data
def load_model_results(filename: str = "model_results.parquet") -> pd.DataFrame:
    """
    Charge les résultats des modèles entraînés.

    Args:
        filename: Nom du fichier contenant les résultats des modèles

    Returns:
        DataFrame avec les métriques des modèles
    """
    return load_data(filename)


# Fonctions supplémentaires pour faciliter l'intégration

def get_data_info(df: pd.DataFrame) -> dict:
    """
    Retourne des informations générales sur un DataFrame.

    Args:
        df: DataFrame à analyser

    Returns:
        Dictionnaire contenant les informations de base
    """
    return {
        "n_rows": len(df),
        "n_columns": len(df.columns),
        "memory_usage": df.memory_usage(deep=True).sum() / 1024**2,  # en MB
        "columns": list(df.columns),
        "dtypes": df.dtypes.to_dict()
    }


def display_data_info(df: pd.DataFrame, title: str = "Informations sur les données"):
    """
    Affiche les informations d'un DataFrame dans Streamlit.

    Args:
        df: DataFrame à afficher
        title: Titre de la section
    """
    st.subheader(title)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Nombre de lignes", f"{len(df):,}")

    with col2:
        st.metric("Nombre de colonnes", len(df.columns))

    with col3:
        memory_mb = df.memory_usage(deep=True).sum() / 1024**2
        st.metric("Mémoire utilisée", f"{memory_mb:.2f} MB")
