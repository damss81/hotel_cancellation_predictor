"""
Utilitaires pour le chargement des données

Ce module gère le chargement automatique et le cache des fichiers Parquet
utilisés dans l'application Streamlit.
"""
import joblib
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
        st.error(f"Fichier non trouvé : {file_path}")
        st.stop()

    try:
        df = pd.read_parquet(file_path)
        return df
    except Exception as e:
        st.error(f"Erreur lors du chargement de {filename}: {str(e)}")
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


@st.cache_data
def load_model():
    return joblib.load("data/models/model_annulation_hotel.joblib")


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


def display_data_info(df: pd.DataFrame, title: str = ""):
    """
    Affiche les informations d'un DataFrame dans Streamlit.

    Args:
        df: DataFrame à afficher
        title: Titre de la section
    """
    st.subheader("Volumétrie des données")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Nombre de lignes", f"{len(df):,}")
    
    with col2:
        st.metric("Nombre de colonnes", len(df.columns))

    with col3:
        memory_mb = df.memory_usage(deep=True).sum() / 1024**2
        st.metric("Mémoire utilisée", f"{memory_mb:.2f} MB")
       # Deuxième ligne : informations métier
    
    st.subheader("Informations générales sur les réservations")

    col4, col5, col6 = st.columns(3)
    
    with col4:
        n_reservations = df['Id'].nunique()
        st.metric("Réservations uniques", f"{n_reservations:,}")
    
    with col5:
        n_hotels = df['hotCode'].nunique()
        st.metric("Nombre d'hôtels", f"{n_hotels:,}")
    
    with col6:
        # Convertir en datetime si nécessaire
        if not pd.api.types.is_datetime64_any_dtype(df['Date']):
            dates = pd.to_datetime(df['Date'])
        else:
            dates = df['Date']
        
        date_min = dates.min()
        date_max = dates.max()
        duree_jours = (date_max - date_min).days
        duree_mois = duree_jours / 30.44  # Moyenne de jours par mois
        
        st.metric(
            "Étendue temporelle", 
            f"{duree_jours:,} jours ({duree_mois:.1f} mois)",
            delta=f"{date_min.strftime('%d/%m/%Y')} → {date_max.strftime('%d/%m/%Y')}"
        )
    
@st.cache_data
def train_test_split(df_train, df_test):
    X_train = df_train.drop(columns='is_cancelled')
    y_train = df_train['is_cancelled']
    X_test = df_test.drop(columns='is_cancelled')
    y_test = df_test['is_cancelled']

    return X_train, y_train, X_test, y_test


@st.cache_data
def load_artifacts():
    explainer = joblib.load("data/models//shap_explainer.joblib")
    selector = joblib.load("data/models//selector_skb.joblib")
    cols = joblib.load("data/models/selected_cols.joblib")
    shap_values = joblib.load("data/models/shap_values.joblib")
    model_rf = joblib.load("data/models/model_rf.joblib")
    bg_waterfall = joblib.load("data/models/background_wf.joblib")
    return explainer, selector, cols, shap_values, model_rf, bg_waterfall


def highlight_best(s):
    is_best = s['rank_test_score'] == 1
    return ['background-color: #C6F6D5' if is_best else '' for _ in s]