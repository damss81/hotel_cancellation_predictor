"""
Application Streamlit - Prédiction d'Annulation de Réservations Hôtelières
Page d'accueil
"""

import streamlit as st

# Configuration de la page
st.set_page_config(
    page_title="Prédiction d'Annulation",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Titre principal
st.title(" Prédiction d'Annulation de Réservations Hôtelières")

# Sidebar
st.sidebar.title("Navigation")
st.sidebar.info("Utilisez le menu ci-dessus pour naviguer entre les pages")

# Contenu principal
st.markdown("""

###  Page 1 : Entraînement & Évaluation
- **Entraîner** un modèle RandomForest sur vos données
- **Visualiser** les performances avec la matrice de confusion
- **Ajuster** le seuil de décision avec un curseur dynamique
- **Observer** l'impact du seuil sur les métriques en temps réel

###  Page 2 : Test & Prédiction
- **Tester** le modèle avec de nouvelles données
- **Saisir** manuellement les paramètres d'une réservation
- **Obtenir** une prédiction d'annulation instantanée
- **Visualiser** la probabilité de prédiction

---

##  Pour commencer

1. Naviguez vers la page **"1_Training"** pour entraîner le modèle
2. Utilisez le curseur de seuil pour optimiser les performances
3. Passez à la page **"2_Test"** pour tester le modèle

---

##  Données utilisées

- **Source** : `data_prepared_step11.csv`
- **Split** : 70% Train / 30% Test (par date)
- **Modèle** : RandomForestClassifier
  - n_estimators: 500
  - max_depth: 82
  - min_samples_split: 40
  - max_features: 'sqrt'
  - criterion: 'gini'
  - bootstrap: True

---

##  Métriques disponibles

- **Accuracy** : Taux de bonnes prédictions
- **Precision** : Parmi les annulations prédites, combien sont vraies
- **Recall** : Parmi les vraies annulations, combien sont détectées
- **F1-Score** : Moyenne harmonique de Precision et Recall
- **ROC-AUC** : Performance globale du classifieur
- **Matrice de Confusion** : Visualisation des prédictions

""")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p> E-Axess Hotel Cancellation Prediction | 2025</p>
</div>
""", unsafe_allow_html=True)

