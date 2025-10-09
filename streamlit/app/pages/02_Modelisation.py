"""
Page de modélisation : Entraînement et évaluation des modèles
(pour développement futur)
"""

import streamlit as st

# Configuration de la page
st.set_page_config(
    page_title="Modélisation - Prédiction des annulations",
    page_icon="",
    layout="wide"
)

st.title("Modélisation")
st.subheader("Entraînement et évaluation des modèles de machine learning")

st.markdown("---")

st.info("""
### Page en cours de développement

Cette page contiendra :

#### 1. Préparation des données
- Feature engineering
- Encodage des variables catégorielles
- Normalisation/standardisation
- Séparation train/test

#### 2. Entraînement des modèles
- Logistic Regression
- Random Forest
- Gradient Boosting (XGBoost, LightGBM)
- Neural Networks

#### 3. Optimisation
- Grid Search / Random Search
- Cross-validation
- Tuning des hyperparamètres

#### 4. Évaluation
- Métriques de performance (Accuracy, Precision, Recall, F1-score)
- Courbes ROC et AUC
- Matrice de confusion
- Comparaison des modèles
""")

st.markdown("---")

st.warning("Cette fonctionnalité sera disponible prochainement.")
