import streamlit as st

st.set_page_config(
    page_title="Contexte du Projet",
    page_icon="",
    layout="wide"
)

# Titre
st.title("Projet Revenue Pilot (ex EAXESS) - Prédiction d'Annulations Hôtelières")
st.markdown("*Revenue Management augmenté par Machine Learning*")
st.success("""
**Projet DataScientest - Cohorte JANV_2025 - Format Continu**
Mathieu De Boisvilliers • Karim Saci • Damien Ségur • Jean Vallet
""")
st.markdown("---")


# CONTEXTE

st.header("Contexte du projet")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    **E-axess** (groupe Septeo) édite le logiciel de revenue management **Revenue Pilot**
    pour l'hôtellerie. Le secteur fait face à un défi majeur : **le taux d'annulation des réservations est trop important**,
     entraînant des pertes de revenu significatives si elles sont mal gérées.

    **Besoin métier**: Anticiper les annulations pour permettre aux Hoteliers/Revenue Managers de:
    - Réagir de manière proactive (relances clients, réouverture inventory)
    - Optimiser l'overbooking stratégique
    - Maximiser le RevPAR (Revenue Per Available Room)
    """)

with col2:
    st.metric(
        label="Dataset",
        value="22 hôtels",
        delta="4.6 Go de données",
        help="Réservations + événements + concurrence + météo"
    )

st.markdown("---")


# ENJEUX

st.header("Enjeux du Projet")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Métier")
    st.markdown("""
    - Identifier les réservations à haut risque **avant annulation**
    - Calibrer le seuils de décision selon le contexte hotelier
    """)

with col2:
    st.subheader("Techniques")
    st.markdown("""
    - Consolidation données multi-sources (PMS, scraping)
    - Comparaison modèles ML
    - Gestion déséquilibre classes (79% maintenues / 21% annulées)
    """)

st.markdown("---")


# PROBLÉMATIQUE

st.header("Problématique")

st.info("""
### Question Centrale

**Comment concevoir et évaluer un modèle prédictif des annulations de réservation en hôtellerie,
de manière à maximiser le profit attendu dans une logique de revenue management, tout en
limitant les risques opérationnels liés aux faux positifs et faux négatifs ?**

**Trade-off clé**:
- **Faux Positif** = Prédire les annulation à tort → Overbooking excessif → Risque de relogement client couteux
- **Faux Négatif** = Manquer une annulation → Chambre vide → Perte de revenu
""")

st.markdown("---")


# DATASET & OBJECTIFS

st.header("Dataset & Objectifs")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📊 Données Disponibles")
    st.markdown("""
    **Sources multiples:**
    - Réservations (PMS hôteliers)
    - Indicateur d'occupation, Chiffre d'Affaires
    - Reputation des hôtels
    - Événements locaux
    - Prix des concurrents
    - Données météo

    **Volume**: environ 4 Go pour 22 hôtels France métropolitaine
    """)

with col2:
    st.subheader("🎯 Objectifs du Projet")
    st.markdown("""
    1. **Construire** un jeu de données consolidé multi-sources
    2. **Comparer** plusieurs modèles ML
    3. **Expliciter** les bénéfices ET limites pour usage réel
    4. **Proposer** une intégration opérationnelle dans Revenue Pilot
    """)
