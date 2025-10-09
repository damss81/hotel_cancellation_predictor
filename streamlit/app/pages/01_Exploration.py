"""
Page d'exploration des données : Analyse statistique et visualisations
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Ajoute le dossier app au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.visuals import (
    plot_categorical_analysis,
    plot_numerical_boxplot,
    plot_correlation_heatmap,
    plot_distribution_comparison
)

# Configuration de la page
st.set_page_config(
    page_title="Exploration - Prédiction des annulations",
    page_icon="🔍",
    layout="wide"
)


def display_exploration():
    """Affiche la page d'exploration"""

    st.title("Exploration des données")
    st.markdown("Analyse approfondie des variables et de leurs relations avec les annulations")

    st.markdown("---")

    # Vérifie si les données sont chargées
    if not st.session_state.get('data_loaded', False):
        st.warning("Aucune donnée chargée. Veuillez charger un fichier .parquet via le menu latéral.")
        st.stop()

    # Récupère les données
    df = st.session_state.data
    summary = st.session_state.data_summary

    # Vérifie qu'il y a une colonne d'annulation
    cancel_col = summary.get('cancel_column')

    if not cancel_col:
        st.error("Aucune colonne d'annulation détectée dans le dataset. Impossible de continuer l'analyse.")
        st.stop()

    # === SECTION INFORMATIONS GÉNÉRALES ===
    st.header("Informations générales")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total lignes", f"{len(df):,}")

    with col2:
        st.metric("Variables catégorielles", len(summary['categorical_cols']))

    with col3:
        st.metric("Variables numériques", len(summary['numerical_cols']))

    with col4:
        st.metric("Valeurs manquantes", f"{summary['total_missing']:,}")

    st.markdown("---")

    # === VALEURS MANQUANTES ===
    st.header("Analyse des valeurs manquantes")

    # Filtre les colonnes avec valeurs manquantes
    missing_data = pd.DataFrame({
        'Colonne': df.columns,
        'Valeurs manquantes': df.isnull().sum(),
        '% manquantes': (df.isnull().sum() / len(df) * 100).round(2)
    })
    missing_data = missing_data[missing_data['Valeurs manquantes'] > 0].sort_values(
        'Valeurs manquantes', ascending=False
    )

    if len(missing_data) > 0:
        col1, col2 = st.columns([2, 1])

        with col1:
            st.dataframe(missing_data, use_container_width=True)

        with col2:
            st.info(f"""
            **Résumé :**
            - Colonnes avec données manquantes : {len(missing_data)}
            - Total de valeurs manquantes : {missing_data['Valeurs manquantes'].sum():,}
            - Pourcentage moyen : {missing_data['% manquantes'].mean():.2f}%
            """)
    else:
        st.success("Aucune valeur manquante détectée dans le dataset !")

    st.markdown("---")

    # === ANALYSE DES VARIABLES CATÉGORIELLES ===
    st.header("Analyse des variables catégorielles")

    if len(summary['categorical_cols']) > 0:
        col1, col2 = st.columns([1, 3])

        with col1:
            selected_cat = st.selectbox(
                "Sélectionnez une variable catégorielle",
                options=summary['categorical_cols'],
                help="Choisissez une variable pour analyser son impact sur les annulations"
            )

            # Affiche les statistiques de la variable
            if selected_cat:
                unique_count = df[selected_cat].nunique()
                most_common = df[selected_cat].value_counts().index[0]
                most_common_count = df[selected_cat].value_counts().values[0]

                st.info(f"""
                **Statistiques :**
                - Valeurs uniques : {unique_count}
                - Plus fréquente : {most_common}
                - Occurrences : {most_common_count:,}
                - % : {(most_common_count/len(df)*100):.1f}%
                """)

        with col2:
            if selected_cat:
                try:
                    # Graphique du taux d'annulation par catégorie
                    st.subheader(f"Taux d'annulation par {selected_cat}")
                    fig = plot_categorical_analysis(df, selected_cat, cancel_col)
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Erreur lors de la création du graphique : {str(e)}")

        # Tableau de fréquences
        with st.expander(f"Tableau de fréquences - {selected_cat}"):
            freq_table = pd.DataFrame({
                'Valeur': df[selected_cat].value_counts().index,
                'Fréquence': df[selected_cat].value_counts().values,
                '% Total': (df[selected_cat].value_counts().values / len(df) * 100).round(2)
            }).head(20)
            st.dataframe(freq_table, use_container_width=True)
    else:
        st.info("Aucune variable catégorielle détectée dans le dataset.")

    st.markdown("---")

    # === ANALYSE DES VARIABLES NUMÉRIQUES ===
    st.header("Analyse des variables numériques")

    if len(summary['numerical_cols']) > 0:
        # Filtre la colonne d'annulation de la liste
        num_cols_filtered = [col for col in summary['numerical_cols'] if col != cancel_col]

        if len(num_cols_filtered) > 0:
            col1, col2 = st.columns([1, 3])

            with col1:
                selected_num = st.selectbox(
                    "Sélectionnez une variable numérique",
                    options=num_cols_filtered,
                    help="Choisissez une variable pour analyser sa distribution"
                )

                # Affiche les statistiques de la variable
                if selected_num:
                    mean_val = df[selected_num].mean()
                    median_val = df[selected_num].median()
                    std_val = df[selected_num].std()
                    min_val = df[selected_num].min()
                    max_val = df[selected_num].max()

                    st.info(f"""
                    **Statistiques :**
                    - Moyenne : {mean_val:.2f}
                    - Médiane : {median_val:.2f}
                    - Écart-type : {std_val:.2f}
                    - Min : {min_val:.2f}
                    - Max : {max_val:.2f}
                    """)

                # Type de visualisation
                viz_type = st.radio(
                    "Type de visualisation",
                    options=["Boxplot", "Distribution"],
                    help="Choisissez le type de graphique"
                )

            with col2:
                if selected_num:
                    try:
                        if viz_type == "Boxplot":
                            st.subheader(f"Distribution de {selected_num} selon le statut")
                            fig = plot_numerical_boxplot(df, selected_num, cancel_col)
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.subheader(f"Distribution comparative de {selected_num}")
                            fig = plot_distribution_comparison(df, selected_num, cancel_col)
                            st.plotly_chart(fig, use_container_width=True)
                    except Exception as e:
                        st.error(f"Erreur lors de la création du graphique : {str(e)}")

            # Statistiques comparatives
            with st.expander(f"Statistiques comparatives - {selected_num}"):
                stats_by_status = df.groupby(cancel_col)[selected_num].agg([
                    'count', 'mean', 'median', 'std', 'min', 'max'
                ]).round(2)
                stats_by_status.index = ['Confirmé', 'Annulé']
                st.dataframe(stats_by_status, use_container_width=True)
        else:
            st.info("Toutes les variables numériques sont utilisées comme variables cibles.")
    else:
        st.info("Aucune variable numérique détectée dans le dataset.")

    st.markdown("---")

    # === MATRICE DE CORRÉLATION ===
    st.header("Analyse des corrélations")

    if len(summary['numerical_cols']) > 1:
        with st.spinner("Calcul de la matrice de corrélation..."):
            try:
                # Filtre les colonnes numériques avec au moins 2 valeurs uniques
                num_cols_for_corr = [
                    col for col in summary['numerical_cols']
                    if df[col].nunique() > 1
                ]

                if len(num_cols_for_corr) > 1:
                    fig = plot_correlation_heatmap(df, num_cols_for_corr)
                    st.pyplot(fig)

                    # Affiche les corrélations les plus fortes
                    with st.expander("🔝 Top 10 corrélations"):
                        corr_matrix = df[num_cols_for_corr].corr()

                        # Extrait les corrélations (hors diagonal)
                        correlations = []
                        for i in range(len(corr_matrix.columns)):
                            for j in range(i+1, len(corr_matrix.columns)):
                                correlations.append({
                                    'Variable 1': corr_matrix.columns[i],
                                    'Variable 2': corr_matrix.columns[j],
                                    'Corrélation': corr_matrix.iloc[i, j]
                                })

                        corr_df = pd.DataFrame(correlations).sort_values(
                            'Corrélation', key=abs, ascending=False
                        ).head(10)

                        st.dataframe(corr_df, use_container_width=True)
                else:
                    st.info("Pas assez de variables numériques pour calculer une matrice de corrélation.")
            except Exception as e:
                st.error(f"Erreur lors du calcul des corrélations : {str(e)}")
    else:
        st.info("Pas assez de variables numériques pour calculer une matrice de corrélation.")

    st.markdown("---")

    # === DISTRIBUTION DE LA VARIABLE CIBLE ===
    st.header("Distribution de la variable cible")

    col1, col2, col3 = st.columns(3)

    total_count = len(df)
    canceled_count = df[cancel_col].sum()
    confirmed_count = total_count - canceled_count

    with col1:
        st.metric(
            "Total réservations",
            f"{total_count:,}"
        )

    with col2:
        st.metric(
            "Réservations annulées",
            f"{canceled_count:,}",
            delta=f"{(canceled_count/total_count*100):.1f}%"
        )

    with col3:
        st.metric(
            "Réservations confirmées",
            f"{confirmed_count:,}",
            delta=f"{(confirmed_count/total_count*100):.1f}%"
        )

    # Barre de progression pour visualiser le déséquilibre
    st.progress(canceled_count / total_count)
    st.caption(f"Ratio d'annulation : {canceled_count}/{total_count} ({(canceled_count/total_count*100):.2f}%)")

    # Alerte si déséquilibre important
    if canceled_count / total_count < 0.3 or canceled_count / total_count > 0.7:
        st.warning("""
        **Déséquilibre des classes détecté !**

        Le dataset présente un déséquilibre significatif entre les classes.
        Lors de la modélisation, il sera important de :
        - Utiliser des métriques appropriées (F1-score, ROC-AUC)
        - Appliquer des techniques de rééchantillonnage (SMOTE, undersampling)
        - Ajuster les poids des classes dans les modèles
        """)

    st.markdown("---")

    # === RÉSUMÉ ET INSIGHTS ===
    st.header("Résumé et insights")

    insights_col1, insights_col2 = st.columns(2)

    with insights_col1:
        st.success("""
        ** Points clés de l'exploration :**
        - Dataset chargé et prêt pour la modélisation
        - Variables catégorielles et numériques identifiées
        - Corrélations calculées entre les variables
        - Distribution de la variable cible analysée
        """)

    with insights_col2:
        st.info("""
        ** Prochaines étapes :**
        1. Feature engineering pour créer de nouvelles variables
        2. Traitement des valeurs manquantes
        3. Encodage des variables catégorielles
        4. Normalisation/standardisation si nécessaire
        5. Entraînement des modèles de machine learning
        """)


if __name__ == "__main__":
    display_exploration()
