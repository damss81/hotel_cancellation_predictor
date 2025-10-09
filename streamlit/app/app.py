"""
Application Streamlit principale
Prédiction des annulations de réservations d'hôtel
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

# Ajoute le dossier app au path pour les imports
sys.path.insert(0, str(Path(__file__).parent))

from utils.data_loader import load_parquet_data, get_data_summary

# Configuration de la page
st.set_page_config(
    page_title="Prédiction des annulations",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Styles CSS personnalisés
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stAlert {
        margin-top: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)


def initialize_session_state():
    """Initialise les variables de session"""
    if 'data' not in st.session_state:
        st.session_state.data = None
    if 'data_summary' not in st.session_state:
        st.session_state.data_summary = None
    if 'data_loaded' not in st.session_state:
        st.session_state.data_loaded = False


def main():
    """Fonction principale de l'application"""

    # Initialise la session
    initialize_session_state()

    # === SIDEBAR ===
    with st.sidebar:
        # Logo du projet (placeholder)
        st.image("https://via.placeholder.com/300x100/3498db/ffffff?text=Prediction+Annulations",
                 use_container_width=True)

        st.markdown("---")

        # Section de chargement de données
        st.header("Chargement des données")

        uploaded_file = st.file_uploader(
            "Charger un fichier .parquet",
            type=["parquet"],
            help="Sélectionnez un fichier .parquet contenant les données de réservations"
        )

        if uploaded_file is not None:
            # Affiche un spinner pendant le chargement
            with st.spinner("Chargement des données en cours..."):
                df = load_parquet_data(uploaded_file)

                if df is not None:
                    st.session_state.data = df
                    st.session_state.data_summary = get_data_summary(df)
                    st.session_state.data_loaded = True

                    st.success(f"Données chargées : {len(df)} lignes")

                    # Affiche quelques infos
                    st.info(f"""
                    **Informations :**
                    - Lignes : {len(df):,}
                    - Colonnes : {len(df.columns)}
                    - Mémoire : {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB
                    """)

        st.markdown("---")

        # Navigation
        st.header("Navigation")
        st.markdown("""
        **Pages disponibles :**
        - Accueil
        - Exploration des données
        - Modélisation *(à venir)*
        - Interprétation *(à venir)*
        - Impact business *(à venir)*
        """)

        st.markdown("---")

        # Informations sur l'application
        with st.expander("À propos"):
            st.markdown("""
            **Application développée avec :**
            - Python 3.8+
            - Streamlit
            - Pandas
            - Plotly
            - Scikit-learn

            **Version :** 1.0.0
            """)

    # === CONTENU PRINCIPAL ===
    if not st.session_state.data_loaded:
        # Message d'accueil si pas de données
        st.title("Prédiction des annulations de réservations d'hôtel")

        st.markdown("""
        ### Bienvenue sur l'application d'analyse et de prédiction des annulations

        Pour commencer, veuillez charger un fichier de données au format `.parquet`
        via le menu latéral gauche.

        ---

        #### Fonctionnalités de l'application :

        1. **Exploration des données** : Visualisations interactives et statistiques descriptives
        2. **Modélisation** : Entraînement de modèles de machine learning
        3. **Interprétation** : Analyse des prédictions et importance des variables
        4. **Impact business** : Évaluation de l'impact économique

        ---

        #### Objectif du projet :

        Prédire la probabilité d'annulation d'une réservation d'hôtel en utilisant
        des techniques de machine learning, afin d'optimiser la gestion des réservations
        et réduire les pertes financières.
        """)

        # Colonnes pour afficher des exemples
        col1, col2, col3 = st.columns(3)

        with col1:
            st.info("** Format attendu**\n\nFichier `.parquet` contenant les données de réservations")

        with col2:
            st.info("** Données requises**\n\nVariables clients, séjour, et statut d'annulation")

        with col3:
            st.info("** Performance**\n\nChargement rapide et visualisations interactives")

    else:
        # Si les données sont chargées, affiche un message de confirmation
        st.success(" Données chargées avec succès ! Utilisez la navigation pour explorer les différentes pages.")

        # Affiche un aperçu rapide
        with st.expander(" Aperçu rapide des données"):
            st.dataframe(st.session_state.data.head(10), use_container_width=True)


if __name__ == "__main__":
    main()
