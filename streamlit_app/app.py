"""
Application Streamlit Multi-Pages pour Projet Prédiction Hotellière

Architecture:
- Page d'accueil avec navigation automatique
- Système de chargement automatique des données au démarrage
- Navigation via sidebar
"""

import streamlit as st

# Configuration de la page principale
st.set_page_config(
    page_title="Projet de prédiction d'annulations de réservations hôtellières",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Page d'accueil
st.title("Projet EAXESS - Cohorte Datascientist JANV2025 Format Continu \n Mathieu De Boisvilliers, Karim Saci, Damien Ségur, Jean Vallet")
st.markdown("---")

st.markdown("""
## Bienvenue dans cette application de présentation

Cette application présente un projet de data science dans le secteur de l'hotellerie pour lequel la prédiction des annulations de réservations est une problématique importante. Cette application est structurée en plusieurs sections :

- **Contexte** : Présentation du projet et des enjeux
- **Exploration** : Analyse exploratoire des données
- **Modélisation** : Présentation des modèles et résultats
- **Conclusion & Perspectives** : Synthèse des résultats
- **Perspectives** : Améliorations et évolutions futures

### Navigation
Utilisez le menu dans la barre latérale pour naviguer entre les différentes pages.
""")

st.info("Les données sont chargées automatiquement au démarrage de chaque page pour une expérience fluide.")
