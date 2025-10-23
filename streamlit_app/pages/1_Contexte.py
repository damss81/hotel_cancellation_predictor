"""
Page Contexte - Présentation du projet

Cette page présente le contexte général du projet, les enjeux
et la problématique métier.
"""

import streamlit as st

# Configuration de la page
st.set_page_config(
    page_title="Contexte du Projet",
    page_icon="",
    layout="wide"
)

# Titre de la page
st.title("Présentation du Projet EAXESS")
st.markdown("---")

# Section 1: Présentation du projet
st.header("Contexte du Projet")

st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <b>Contexte général du projet :</b><br>
    La société <b>E-axess</b>, appartenant au groupe Septeo (https://www.septeo.com), est spécialisée dans le développement de solutions logicielles et de services dédiés aux hôteliers (https://www.e-axess.com), et édite le logiciel de revenue management E-axess du même nom.  Dans le cadre de son développement, la société cherche à intégrer des outils de prédiction des annulations pour optimiser la gestion de ses revenus<br>
    """, unsafe_allow_html=True)

st.markdown("")

st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <b>Origine de la problématique :</b><br>
    La prédiction des annulations dans l’hôtellerie soulève un double enjeu : <br>
    - sur le plan analytique, il s’agit de développer des modèles capables de représenter avec précision la probabilité qu’une réservation soit annulée<br>
    - sur le plan économique, il s’agit de transformer ces probabilités en décisions opérationnelles alignées sur la maximisation du profit<br>
    </div>
""", unsafe_allow_html=True)

st.markdown("")

st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <b>Objectifs principaux de ce travail :</b><br>
   - Construire un jeu de données consolidé à partir des réservations de 22 hôtels répartis en France métropolitaine<br>
   - Expérimenter plusieurs modèles de machine learning, comparer leurs performances et calibrer les probabilités produites<br>
   - Proposer une intégration opérationnelle de ces prédictions dans la stratégie de revenue management, en soulignant les bénéfices et limites du modèle développé<br>
    </div>
""", unsafe_allow_html=True)

# Section 2: Enjeux
st.header("Enjeux")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Enjeux Métier")

    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    1. Identifier les réservations à haut risque d'annulation, et les variables explicatives influentes<br>
    2. Déterminer un seuil de décision optimal, conciliant précision prédictive et maximisation du revenu<br>
    3. Évaluer les modèles selon des critères économiques (profit curves, EMP) plutôt que purement statistiques (AUC, précision,...)<br>
    </div>
""", unsafe_allow_html=True)

with col2:
    st.subheader("Enjeux Techniques")
   
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    1. Consolidation des données issues des différentes sources de fichiers<br>
    2. Comparer plusieurs modèles prédictifs selon leurs performances et leur calibration probabiliste<br>
    3. Intégrer la dimension temporelle : la probabilité d'annulation évolue jusqu'à l'arrivée<br>
    </div>
""", unsafe_allow_html=True)

# Section 3: Problématique
st.header("Problématique")

st.info("## Comment concevoir et évaluer un modèle prédictif des annulations de réservation en hôtellerie, de manière à maximiser le profit attendu dans une logique de revenue management, tout en limitant les risques opérationnels liés aux faux positifs et faux négatifs ?")

# Section 4: Données disponibles (optionnel)
st.header("Données Disponibles")

st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    Données utilisées : <br>
    - Source des données : plusieurs fichiers .csv relatifs aux réservations, aux événements, aux données concurrents et du marché issues des PMS, du scrapping des concurrents, d'API météo<br>
    - Nature des données : plusieurs fichiers fournis par hôtels, sauf un fichier commun Marchés.csv<br>
    - Volume approximatif : 6,11 Go<br>
    </div>
""", unsafe_allow_html=True)

# Exemple d'encadré informatif
st.success("Ce projet s'inscrit dans le cadre du programme continu Datascientist Cohorte JANV_2025")
