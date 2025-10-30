"""
Page Conclusion - Synthèse Orientée Product Management & Revenue Management

Cette page présente la synthèse du projet avec un focus sur la valeur ajoutée
métier et les recommandations pour le déploiement en production.
Version condensée pour soutenance (4-5 minutes de lecture).
"""

import streamlit as st
import pandas as pd

# Configuration de la page
st.set_page_config(
    page_title="Conclusion & Recommandations",
    page_icon="",
    layout="wide"
)

# Titre
st.title("Conclusion & Recommandations")
st.markdown("*Prédiction d'annulations de réservations hôtelières - Revenue Management*")
st.markdown("---")


# PERFORMANCES

st.header("Performances du Modèle")

st.markdown("""
### Modèle Retenu: Random Forest

- **F1-Score**: 50.7% (meilleur résultat parmi 8 modèles comparés)
- **Seuil technique F1-optimal**: 0.473
- **Features principales**: Lead Time, Politique Flex, Durée séjour, Nature réservation (groupe)
- **Interprétabilité**: SHAP pour explicabilité des prédictions
""")

st.warning("""
**Message Clé:**

L'optimum économique dépend de:
- Coût d'une fausse alerte (temps RM gaspillé, risque overbooking excessif)
- Coût d'une annulation manquée (chambre vide, perte de revenu)
- Contexte saisonnier (haute/basse saison, événements)
- Profil de l'hôtel (urbain, resort, gamme de prix)

→ **Calibration contextuelle obligatoire**
""")

st.markdown("---")


# VALEUR AJOUTÉE RM

st.header("Valeur Ajoutée Revenue Management")

st.subheader("Différenciation Compétitive")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    **🚀 Revenue Pilot + ML**
    - Scoring probabiliste
    - Seuils adaptatifs
    - Explicabilité SHAP
    """)

with col2:
    st.markdown("""
    **👤 Intuition Manuelle RM**
    - Biais cognitifs
    - Pas de priorisation
    - Subjectif
    """)

with col3:
    st.markdown("""
    **📋 Règles Métier Simples**
    - Manque de nuances
    - Statique
    - Pas de contexte
    """)

st.info("→ **Avantage compétitif majeur pour Revenue Pilot**")

st.markdown("---")


# LIMITES

st.header("Limites & Précautions Métier")

st.subheader("Le Dilemme du Seuil de Décision")

st.warning("""
**⚖Trade-off Inévitable:**

- **Seuil Bas (0.30)**: 89% détection MAIS 70% fausses alertes → Submersion des Hoteliers/RMs
- **Seuil Élevé (0.75)**: 81% précision MAIS 19% détection → 8/10 annulations manquées

**→ Il n'existe PAS de seuil "optimal" universel**

Chaque hôtel doit calibrer selon:
- Coût faux positif vs faux négatif
- Contexte saisonnier (haute/basse saison)
- Capacité opérationnelle des RMs

**Risque**: Seuil inapproprié => Décisions erronées => Pénalités/Pertes
""")

st.subheader("Limites Principales")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    **Techniques:**
    - Modèle statique (1 prédiction/réservation)
    - 22 hôtels uniquement (généralisation limitée)
    - Interprétabilité partielle
    """)

with col2:
    st.markdown("""
    **Organisationnelles:**
    - Adoption RMs incertaine
    - Change management critique
    - Formation nécessaire
    """)

st.markdown("---")


# ROADMAP

st.header("🗺Roadmap Opérationnelle")

st.markdown("Plan de déploiement progressif du modèle en production")

# COURT TERME
with st.expander("⏱️ **COURT TERME (3-6 mois)**", expanded=False):
    st.markdown("""
    **1. Refonte de l'extraction de données**

    Obtenir un jeu de données complet et fiable pour améliorer la qualité des prédictions.

    ---

    **2. Intégrer le modèle dans un workflow de revenue management structuré**

    - **Scoring quotidien** des réservations avec probabilités d'annulation
    - **Segmentation automatique** en 3 niveaux de risque (faible/moyen/élevé)
    - **Recommandations d'actions ciblées** par niveau de risque:
        - Risque faible: monitoring passif
        - Risque moyen: email de confirmation J-7
        - Risque élevé: relance téléphonique + proposition upgrade/modification

    ---

    **3. Déployer le modèle actuel en pilote sur 3-5 hôtels**

    Sélection de profils variés (urbain, resort, différentes gammes) pour validation terrain.

    ---

    **4. Former les équipes revenue management**

    Formation sur l'interprétation des scores, l'utilisation du dashboard et la calibration des seuils selon le contexte.

    ---

    **5. Quantifier le ROI potentiel par hôtels pilotes**

    Mesure d'impact réel: annulations détectées vs manquées, amélioration du taux d'occupancy et du RevPAR.
    """)

# MOYEN TERME
with st.expander("📅 **MOYEN TERME (6-12 mois)**", expanded=False):
    st.markdown("""
    **1. Enrichir les features avec des sources de données externes**

    - Intégration **données météo** (prévisions J+7) pour destinations balnéaires/ski
    - Ajout **indicateurs touristiques** (événements locaux, taux d'occupation zone)
    - **Prix concurrence** et sentiment reviews pour contexte marché

    **Impact attendu** : +5-10% amélioration F1-Score

    ---

    **2. Réentraîner le modèle sur plusieurs centaines d'hôtels**

    Extension du dataset pour améliorer la généralisation et permettre des modèles spécialisés par typologie hôtelière.

    ---

    **3. Industrialiser le pipeline MLOps**

    - **Réentraînement automatique** mensuel/trimestriel
    - **Monitoring continu** de la dérive (concept drift detection)
    - **Alertes automatiques** en cas de dégradation des performances (F1-Score <45%)
    - **A/B Testing** des seuils optimaux par contexte hôtelier

    **Tools** : MLflow pour versioning + Prometheus pour monitoring
    """)

st.markdown("---")

# ========================================
# SECTION 6: RECOMMANDATION FINALE
# ========================================
st.header("Recommandation Finale")

st.info("""
### Décision: GO avec 4 Conditions

**1. Pilote 3-5 Hôtels**
- Sélection de profils variés (urbain, resort, différentes gammes)
- Mesure d'impact réel: annulations détectées vs manquées
- Durée minimum 6 mois pour couvrir haute + basse saison

**2. Transparence Totale sur les Limites de l'approche**
- Formation Hoteliers et RMs
- Documentation "Quand utiliser quel seuil" (guide opérationnel)
- Pas de "pilote automatique" sans supervision humaine

**3. Calibration Contextuelle Obligatoire**
- Pas de seuil fixe universel
- Dashboard doit proposer seuil recommandé dynamique selon contexte
- Revenue Manager garde le contrôle avec possibilité d'override manuel

**4. Feedback Loop Obligatoire**
- Suivi systématique annulations réelles vs prédictions
- Réentraînement trimestriel minimum du modèle
- Alertes automatiques en cas de dérive
""")

st.markdown("---")

# Footer
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
<p><strong>Projet EAXESS - Cohorte Datascientist JANV2025</strong></p>
<p>Mathieu De Boisvilliers, Karim Saci, Damien Ségur, Jean Vallet</p>
</div>
""", unsafe_allow_html=True)
