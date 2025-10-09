"""
Page d'accueil : Contexte du projet et vue d'ensemble
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import sys

# Ajoute le dossier app au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.data_loader import get_monthly_data, get_cancellation_stats
from utils.visuals import plot_reservations_by_month, plot_cancellation_pie

# Configuration de la page
st.set_page_config(
    page_title="Accueil - Prédiction des annulations",
    page_icon="",
    layout="wide"
)


def display_home():
    """Affiche la page d'accueil"""

    # Titre principal
    st.title("Projet de prédiction des annulations")
    st.subheader("Application interactive de visualisation et d'analyse")

    st.markdown("---")

    # Vérifie si les données sont chargées
    if not st.session_state.get('data_loaded', False):
        st.warning("⚠️ Aucune donnée chargée. Veuillez charger un fichier .parquet via le menu latéral.")
        st.stop()

    # Récupère les données
    df = st.session_state.data
    summary = st.session_state.data_summary

    # === SECTION CONTEXTE ===
    st.header("Contexte du projet")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("""
        ### Objectif

        Ce projet vise à **prédire la probabilité d'annulation** d'une réservation d'hôtel
        en utilisant des techniques de machine learning avancées.

        ### Enjeux business

        - **Optimiser la gestion des réservations** et réduire les pertes liées aux annulations
        - **Anticiper les annulations** pour mieux gérer le planning et le personnel
        - **Améliorer le taux d'occupation** grâce à une meilleure prévision
        - **Identifier les facteurs clés** qui influencent les annulations

        ### Méthodologie

        1. **Exploration des données** : Analyse statistique et visualisations
        2. **Préparation** : Nettoyage, transformation et feature engineering
        3. **Modélisation** : Entraînement de plusieurs algorithmes (Random Forest, XGBoost, etc.)
        4. **Évaluation** : Comparaison des performances et sélection du meilleur modèle
        5. **Interprétation** : Analyse SHAP et importance des variables
        """)

    with col2:
        st.info(f"""
        ### Source des données

        **Dataset** : Réservations d'hôtel

        **Taille** : {summary['total_reservations']:,} réservations

        **Période** : {summary['date_range']}

        **Variables** :
        - Catégorielles : {len(summary['categorical_cols'])}
        - Numériques : {len(summary['numerical_cols'])}

        **Technologies** :
        - Python 3.8+
        - Streamlit
        - Pandas, NumPy
        - Scikit-learn
        - Plotly, Seaborn
        """)

    st.markdown("---")

    # === INDICATEURS CLÉS ===
    st.header("Indicateurs clés")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total des réservations",
            value=f"{summary['total_reservations']:,}",
            help="Nombre total de réservations dans le dataset"
        )

    with col2:
        cancellation_rate = summary['cancellation_rate']
        st.metric(
            label="❌ Taux d'annulation",
            value=f"{cancellation_rate:.2f}%",
            delta=f"{cancellation_rate - 50:.2f}% vs moyenne",
            delta_color="inverse",
            help="Pourcentage de réservations annulées"
        )

    with col3:
        confirmed_rate = 100 - cancellation_rate
        st.metric(
            label="✅ Taux de confirmation",
            value=f"{confirmed_rate:.2f}%",
            help="Pourcentage de réservations confirmées"
        )

    with col4:
        st.metric(
            label="Période couverte",
            value=summary['date_range'].split(' - ')[0][:7] if summary['date_range'] != "Non disponible" else "N/A",
            help="Début de la période analysée"
        )

    st.markdown("---")

    # === VISUALISATIONS ===
    st.header("Vue d'ensemble des données")

    # Deux colonnes pour les graphiques
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Évolution des réservations")

        # Obtient les données mensuelles
        if summary['date_column']:
            monthly_data = get_monthly_data(df, summary['date_column'])

            if monthly_data is not None and len(monthly_data) > 0:
                fig = plot_reservations_by_month(monthly_data)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Les données de date ne permettent pas une agrégation mensuelle.")
        else:
            st.info("Aucune colonne de date détectée dans le dataset.")

    with col2:
        st.subheader("Répartition des annulations")

        # Obtient les statistiques d'annulation
        if summary['cancel_column']:
            cancellation_stats = get_cancellation_stats(df, summary['cancel_column'])
            fig = plot_cancellation_pie(cancellation_stats)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucune colonne d'annulation détectée dans le dataset.")

    st.markdown("---")

    # === APERÇU DES DONNÉES ===
    st.header("Aperçu des données")

    # Options d'affichage
    col1, col2 = st.columns([3, 1])

    with col2:
        n_rows = st.select_slider(
            "Nombre de lignes à afficher",
            options=[5, 10, 20, 50, 100],
            value=10
        )

    # Affiche le dataframe
    st.dataframe(df.head(n_rows), use_container_width=True, height=400)

    # Statistiques descriptives
    with st.expander("Statistiques descriptives"):
        st.write("### Variables numériques")
        st.dataframe(df.describe(), use_container_width=True)

    # Informations sur les colonnes
    with st.expander("Informations sur les colonnes"):
        col_info = pd.DataFrame({
            'Colonne': df.columns,
            'Type': df.dtypes.astype(str),
            'Valeurs manquantes': df.isnull().sum(),
            '% manquantes': (df.isnull().sum() / len(df) * 100).round(2),
            'Valeurs uniques': df.nunique()
        })
        st.dataframe(col_info, use_container_width=True)

    st.markdown("---")

    # === PROCHAINES ÉTAPES ===
    st.header("Prochaines étapes")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.success("""
        **1. Exploration approfondie** 
        - Distributions des variables
        - Corrélations
        - Détection d'anomalies
        """)

    with col2:
        st.info("""
        **2. Modélisation** 
        - Feature engineering
        - Entraînement des modèles
        - Optimisation des hyperparamètres
        """)

    with col3:
        st.warning("""
        **3. Déploiement** s
        - Interprétation des résultats
        - Analyse d'impact business
        - Recommandations
        """)


if __name__ == "__main__":
    display_home()
