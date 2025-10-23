"""
Page Modélisation - Présentation des modèles et résultats

Cette page présente les différents modèles testés, leurs performances
et une analyse approfondie du meilleur modèle.
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Import des fonctions utilitaires
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from utils import load_data

# Configuration de la page
st.set_page_config(
    page_title="Modélisation",
    page_icon="",
    layout="wide"
)

# Titre de la page
st.title("Modélisation")
st.markdown("---")

# Chargement automatique des résultats des modèles
# Remplacez "model_results.parquet" par le nom de votre fichier
'''try:
    df_results = load_data("model_results.parquet")
except:
    st.warning("Fichier 'model_results.parquet' non trouvé. Utilisation de données d'exemple.")
    # Créer un DataFrame d'exemple pour la démo
    df_results = pd.DataFrame({
        'Modèle': ['Logistic Regression', 'Random Forest', 'XGBoost', 'SVM', 'Neural Network'],
        'Accuracy': [0.82, 0.89, 0.92, 0.85, 0.91],
        'Precision': [0.80, 0.88, 0.91, 0.83, 0.90],
        'Recall': [0.78, 0.87, 0.90, 0.82, 0.89],
        'F1-Score': [0.79, 0.875, 0.905, 0.825, 0.895],
        'Temps_entrainement': [2.5, 45.3, 120.5, 30.2, 180.7]
    })
'''
# ========================================
# Section 1: Vue d'ensemble des modèles
# ========================================
st.header("Comparaison des Modèles")

st.markdown("""
**[À compléter avec votre contenu]**

Présentez ici la stratégie de modélisation :
- Critères de sélection des modèles
- Méthodologie d'entraînement (cross-validation, etc.)
- Métriques d'évaluation choisies
""")

# Affichage du tableau récapitulatif
st.subheader("Tableau Récapitulatif des Performances")
st.dataframe(
    df_results.style.highlight_max(axis=0, subset=['Accuracy', 'Precision', 'Recall', 'F1-Score'], color='lightgreen'),
    use_container_width=True
)

# Visualisation comparative des performances
st.subheader("Comparaison Visuelle des Performances")

col1, col2 = st.columns(2)

with col1:
    # Graphique en barres des métriques
    metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
    if all(metric in df_results.columns for metric in metrics):
        df_melted = df_results.melt(
            id_vars=['Modèle'],
            value_vars=metrics,
            var_name='Métrique',
            value_name='Score'
        )

        fig, ax = plt.subplots(figsize=(10, 6))
        x_pos = np.arange(len(df_results['Modèle']))
        width = 0.2

        for i, metric in enumerate(metrics):
            metric_data = df_results[metric]
            ax.bar(x_pos + i * width, metric_data, width, label=metric)

        ax.set_xlabel('Modèle')
        ax.set_ylabel('Score')
        ax.set_title('Comparaison des Métriques par Modèle')
        ax.set_xticks(x_pos + width * 1.5)
        ax.set_xticklabels(df_results['Modèle'], rotation=45, ha='right')
        ax.legend()
        ax.set_ylim(0, 1)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

with col2:
    # Graphique radar pour comparaison globale
    if all(metric in df_results.columns for metric in metrics):
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))

        # Nombre de variables
        num_vars = len(metrics)
        angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
        angles += angles[:1]  # Fermer le cercle

        # Tracer chaque modèle
        for idx, row in df_results.iterrows():
            values = [row['Accuracy'], row['Precision'], row['Recall'], row['F1-Score']]
            values += values[:1]  # Fermer le cercle
            ax.plot(angles, values, 'o-', linewidth=2, label=row['Modèle'])
            ax.fill(angles, values, alpha=0.15)

        # Configuration
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metrics)
        ax.set_ylim(0, 1)
        ax.set_title('Radar Chart - Performance Globale', size=14, weight='bold', pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
        ax.grid(True)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

st.markdown("---")

# ========================================
# Section 2: Sélection du meilleur modèle
# ========================================
st.header("Meilleur Modèle")

# Identification automatique du meilleur modèle (basé sur F1-Score)
if 'F1-Score' in df_results.columns:
    best_model_idx = df_results['F1-Score'].idxmax()
    best_model_name = df_results.loc[best_model_idx, 'Modèle']
    best_model_f1 = df_results.loc[best_model_idx, 'F1-Score']

    st.success(f"**Meilleur modèle sélectionné** : {best_model_name} (F1-Score: {best_model_f1:.3f})")

    # Afficher les performances du meilleur modèle
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Accuracy",
            f"{df_results.loc[best_model_idx, 'Accuracy']:.3f}" if 'Accuracy' in df_results.columns else "N/A"
        )

    with col2:
        st.metric(
            "Precision",
            f"{df_results.loc[best_model_idx, 'Precision']:.3f}" if 'Precision' in df_results.columns else "N/A"
        )

    with col3:
        st.metric(
            "Recall",
            f"{df_results.loc[best_model_idx, 'Recall']:.3f}" if 'Recall' in df_results.columns else "N/A"
        )

    with col4:
        st.metric(
            "F1-Score",
            f"{df_results.loc[best_model_idx, 'F1-Score']:.3f}" if 'F1-Score' in df_results.columns else "N/A"
        )

st.markdown("---")

# ========================================
# Section 3: Analyse approfondie du meilleur modèle
# ========================================
st.header("Analyse Approfondie du Meilleur Modèle")

# Tabs pour organiser les analyses
tab1, tab2, tab3, tab4 = st.tabs([
    "Matrice de Confusion",
    "Feature Importance",
    "Courbes d'Apprentissage",
    "Erreurs de Prédiction"
])

with tab1:
    st.subheader("Matrice de Confusion")

    # ============================================================
    # INTÉGREZ ICI votre matrice de confusion
    # ============================================================
    # Exemple:
    # try:
    #     confusion_matrix_data = load_data("confusion_matrix.parquet")
    #     fig, ax = plt.subplots(figsize=(10, 8))
    #     sns.heatmap(confusion_matrix_data, annot=True, fmt='d', cmap='Blues', ax=ax)
    #     ax.set_title('Matrice de Confusion')
    #     ax.set_xlabel('Prédictions')
    #     ax.set_ylabel('Valeurs Réelles')
    #     st.pyplot(fig)
    #     plt.close()
    # except:
    #     st.info("Chargez vos données de matrice de confusion")

    st.info("**Intégrez ici** : Votre matrice de confusion (heatmap)")

    st.markdown("""
    **[Interprétation de la matrice de confusion]**

    - Vrais Positifs :
    - Vrais Négatifs :
    - Faux Positifs :
    - Faux Négatifs :
    """)

with tab2:
    st.subheader("Importance des Variables")

    # ============================================================
    # INTÉGREZ ICI votre feature importance
    # ============================================================
    # Exemple:
    # try:
    #     feature_importance = load_data("feature_importance.parquet")
    #     top_features = feature_importance.sort_values('importance', ascending=True).tail(20)
    #     fig, ax = plt.subplots(figsize=(10, 8))
    #     ax.barh(top_features['feature'], top_features['importance'])
    #     ax.set_xlabel('Importance')
    #     ax.set_ylabel('Feature')
    #     ax.set_title('Top 20 Features les plus importantes')
    #     plt.tight_layout()
    #     st.pyplot(fig)
    #     plt.close()
    # except:
    #     st.info("Chargez vos données d'importance des features")

    st.info("**Intégrez ici** : Votre graphique de feature importance")

    st.markdown("""
    **[Analyse de l'importance des variables]**

    - Variable la plus importante :
    - Insights métier :
    - Variables surprenantes :
    """)

with tab3:
    st.subheader("Courbes d'Apprentissage")

    # ============================================================
    # INTÉGREZ ICI vos courbes d'apprentissage
    # ============================================================

    st.info("**Intégrez ici** : Courbes d'apprentissage (train vs validation)")

    st.markdown("""
    **[Analyse des courbes d'apprentissage]**

    - Présence d'overfitting/underfitting :
    - Stabilité du modèle :
    - Besoin de plus de données :
    """)

with tab4:
    st.subheader("Analyse des Erreurs de Prédiction")

    # ============================================================
    # INTÉGREZ ICI votre analyse des erreurs
    # ============================================================

    st.info("**Intégrez ici** : Analyse des erreurs (distribution, patterns, exemples)")

    st.markdown("""
    **[Analyse des erreurs]**

    - Types d'erreurs les plus fréquentes :
    - Patterns identifiés :
    - Pistes d'amélioration :
    """)

st.markdown("---")

# ========================================
# Section 4: Hyperparamètres et Configuration
# ========================================
st.header("Hyperparamètres et Configuration")

with st.expander("Configuration du meilleur modèle"):
    st.markdown("""
    **[À compléter avec votre contenu]**

    Présentez ici :
    - Les hyperparamètres optimaux
    - La méthode d'optimisation utilisée (GridSearch, RandomSearch, etc.)
    - Les paramètres testés
    """)

    # Exemple de structure
    st.code("""
    # Exemple de configuration
    best_params = {
        'param_1': value_1,
        'param_2': value_2,
        ...
    }
    """, language='python')

# Note finale
st.info("**Note**: Cette analyse permet de comprendre en détail le comportement du modèle et d'identifier les axes d'amélioration")
