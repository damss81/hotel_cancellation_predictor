"""
Page de test du modèle avec saisie de paramètres
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import joblib
from pathlib import Path

# Configuration de la page
st.set_page_config(
    page_title="Simulation - Prédiction d'Annulation",
    page_icon="",
    layout="wide"
)

st.title("Prédiction du Risque d'Annulation")
st.markdown("---")

# Initialiser les variables de session
if 'model_loaded' not in st.session_state:
    st.session_state.model_loaded = False
if 'threshold' not in st.session_state:
    st.session_state.threshold = 0.5


def load_model_artifacts(model_dir):
    """Charge le modèle et tous les artefacts"""
    try:
        model = joblib.load(f"data/{model_dir}/model_annulation_hotel.joblib")
        scaler = joblib.load(f"data/{model_dir}/scaler.joblib")
        one_hot_encoders = joblib.load(f"data/{model_dir}/one_hot_encoders.joblib")
        label_encoders = joblib.load(f"data/{model_dir}/label_encoders.joblib")
        feature_columns = joblib.load(f"data/{model_dir}/feature_columns.joblib")
        
        return model, scaler, one_hot_encoders, label_encoders, feature_columns
    except Exception as e:
        st.error(f" Erreur lors du chargement: {str(e)}")
        return None, None, None, None, None


def encode_input_data(input_dict, one_hot_encoders, label_encoders, feature_columns):
    """Encode les données d'entrée selon les mêmes transformations"""
    # Créer un dictionnaire pour stocker toutes les features
    encoded_features = {}

    if 'dept' in one_hot_encoders and 'dept' in input_dict:
        ohe = one_hot_encoders['dept']
        try:
            encoded = ohe.transform([[input_dict['dept']]])
            feature_names = [f"dept_{cat}" for cat in ohe.categories_[0][1:]]  # drop='first'
            for i, fname in enumerate(feature_names):
                encoded_features[fname] = encoded[0][i]
        except Exception:
            # Catégorie inconnue -> tout à 0
            feature_names = [f"dept_{cat}" for cat in ohe.categories_[0][1:]]
            for fname in feature_names:
                encoded_features[fname] = 0

    # One-Hot Encoding pour hotCode
    if 'hotCode' in one_hot_encoders and 'hotCode' in input_dict:
        ohe = one_hot_encoders['hotCode']
        try:
            encoded = ohe.transform([[input_dict['hotCode']]])
            feature_names = [f"hotCode_{cat}" for cat in ohe.categories_[0][1:]]
            for i, fname in enumerate(feature_names):
                encoded_features[fname] = encoded[0][i]
        except:
            # Si la valeur n'est pas dans les catégories, mettre tout à 0
            feature_names = [f"hotCode_{cat}" for cat in ohe.categories_[0][1:]]
            for fname in feature_names:
                encoded_features[fname] = 0
    
    # One-Hot Encoding pour RoomTypesAgr
    if 'RoomTypesAgr' in one_hot_encoders and 'RoomTypesAgr' in input_dict:
        ohe = one_hot_encoders['RoomTypesAgr']
        try:
            encoded = ohe.transform([[input_dict['RoomTypesAgr']]])
            feature_names = [f"RoomTypesAgr_{cat}" for cat in ohe.categories_[0][1:]]
            for i, fname in enumerate(feature_names):
                encoded_features[fname] = encoded[0][i]
        except:
            feature_names = [f"RoomTypesAgr_{cat}" for cat in ohe.categories_[0][1:]]
            for fname in feature_names:
                encoded_features[fname] = 0
    
    # Label Encoding pour NbEtoiles et RoomCount
    if 'NbEtoiles' in label_encoders and 'NbEtoiles' in input_dict:
        le = label_encoders['NbEtoiles']
        try:
            encoded_features['NbEtoiles'] = le.transform([str(input_dict['NbEtoiles'])])[0]
        except:
            encoded_features['NbEtoiles'] = 0
    
    if 'RoomCount' in label_encoders and 'RoomCount' in input_dict:
        le = label_encoders['RoomCount']
        try:
            encoded_features['RoomCount'] = le.transform([str(input_dict['RoomCount'])])[0]
        except:
            encoded_features['RoomCount'] = 0
    
    # Ajouter les autres features numériques directement
    numeric_features = [
        'CompPrixMedian_median', 'price_ratio_median', 'Duration', 'Pm',
        'Flex', 'Promo', 'Web', 'Direct', 'Corpo', 'Dayuse', 'Groupe', 
        'Indiv', 'Loisir', 'OTA', 'lead_time', 'is_no_show', 'is_WeekDay',
        'is_WeekEndDay', 'is_DayOff', 'is_Holidays', 'is_event', 'Price',
        'NbHotel', 'Dispo', 'Vendu', 'OccupationRate',
        'Date_year', 'Date_month', 'Date_day', 'Date_dayofweek',
        'Date_quarter', 'Date_is_weekend', 'Date_timestamp'
    ]
    
    for feat in numeric_features:
        if feat in input_dict:
            encoded_features[feat] = input_dict[feat]
    
    # Créer un DataFrame avec toutes les features dans le bon ordre
    df = pd.DataFrame([encoded_features])
    
    # Ajouter les colonnes manquantes avec 0
    for col in feature_columns:
        if col not in df.columns:
            df[col] = 0
    
    # Réordonner selon l'ordre des features du modèle
    df = df[feature_columns]

    #st.subheader("Données encodées")
    #st.dataframe(df)

    return df


def plot_prediction_gauge(probability, tresh):
    """Crée une jauge pour afficher la probabilité"""
    tresh = round((tresh * 100), 2)
    probability = round((probability * 100), 2)
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=probability,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Probabilité d'Annulation (%)"},
        delta={'reference': tresh},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkred" if probability > tresh else "darkgreen"},
            'steps': [
                {'range': [0, 25], 'color': "lightgreen"},
                {'range': [25, 50], 'color': "lightyellow"},
                {'range': [50, 75], 'color': "orange"},
                {'range': [75, 100], 'color': "lightcoral"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': tresh
            }
        }
    ))
    
    fig.update_layout(height=300)
    return fig


# Section de chargement du modèle
st.header("1. Chargement du Modèle")



st.markdown("""
Cette page permet de simuler des réservations afin d’évaluer leur risque d’annulation.  
Ajustez les paramètres (dates, prix, type de séjour…) et obtenez une estimation instantanée du risque d’annulation.
""")

if st.button(" Charger le Modèle", type="primary", use_container_width=True):
    with st.spinner("Chargement du modèle..."):
        model, scaler, one_hot_encoders, label_encoders, feature_columns = load_model_artifacts('models')

        if model is not None:
            st.session_state.model = model
            st.session_state.scaler = scaler
            st.session_state.one_hot_encoders = one_hot_encoders
            st.session_state.label_encoders = label_encoders
            st.session_state.feature_columns = feature_columns
            st.session_state.model_loaded = True
            st.success(" Modèle chargé avec succès!")

st.markdown("---")

# Section de test
if st.session_state.model_loaded:
    st.header("2. Saisie des Paramètres de la Réservation")
    
    # Exemple de réservation annulée pré-rempli
    # 0DX,DOUBLE,2022-03-01,59.0,1.07,1,68.0,1,1,0,1,0,0,0,0,0,0,0,1,2,0,1,0,0,1,3,0,63.0,1,63,27,0.43
    
    st.info(" Les champs ci-dessous sont pré-remplis avec un exemple de réservation annulée")
    
    # Créer les onglets pour organiser les inputs
    tab1, tab2, tab3, tab4 = st.tabs([" Informations Générales", " Tarification", " Statistiques Hôtel", " Temporalité"])
    
    with tab1:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            postcode = st.text_input("Code Postal", value="75006")
            RoomTypesAgr = st.selectbox("Type de Chambre", 
                                        ["DOUBLE", "SINGLE", "SUITE", "TWIN"], 
                                        index=0,
                                        help="Type de chambre réservée")
            NbEtoiles = st.selectbox("Nombre d'Étoiles", [1, 2, 3, 4, 5], index=2)
            RoomCount = st.number_input("Nombre de Chambres", min_value=1, max_value=10, value=1)
        
        with col2:
            Duration = st.number_input("Durée du Séjour (nuits)", min_value=1, max_value=30, value=1)
            lead_time = st.number_input("Lead Time (jours avant arrivée)", min_value=0, max_value=60, value=2)
            is_event = st.checkbox("Événement local", value=False)
        
        with col3:
            st.markdown("**Canal de Distribution**")
            Flex = st.checkbox("Flexible", value=True)
            Promo = st.checkbox("Promotion", value=False)
            Web = st.checkbox("Web", value=True)
            Direct = st.checkbox("Direct", value=False)
    
    with tab2:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            Price = st.number_input("Prix de la Réservation (€)", min_value=0.0, value=63.0, step=1.0)
            Pm = st.number_input("Prix Moyen (€)", min_value=0.0, value=68.0, step=1.0)
        
        with col2:
            CompPrixMedian_median = st.number_input("Prix Médian Concurrent (€)", min_value=0.0, value=59.0, step=1.0)
            price_ratio_median = st.number_input("Ratio de Prix", min_value=0.0, value=1.07, step=0.01)
        
        with col3:
            st.markdown("**Type de Client**")
            Corpo = st.checkbox("Corporate", value=False)
            Dayuse = st.checkbox("Dayuse", value=False)
            Groupe = st.checkbox("Groupe", value=False)
            Indiv = st.checkbox("Individuel", value=False)
            Loisir = st.checkbox("Loisir", value=False)
            OTA = st.checkbox("OTA", value=False)
    
    with tab3:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            NbHotel = st.number_input("Nombre d'Hôtels Concurrents", min_value=0, value=1)
            Dispo = st.number_input("Chambres Disponibles", min_value=0, value=63)
        
        with col2:
            Vendu = st.number_input("Chambres Vendues", min_value=0, value=27)
            OccupationRate = st.number_input("Taux d'Occupation", min_value=0.0, max_value=1.0, value=0.43, step=0.01)
    
    with tab4:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            Date_year = st.number_input("Année", min_value=2020, max_value=2030, value=2022)
            Date_month = st.selectbox("Mois", list(range(1, 13)), index=2)
            Date_day = st.selectbox("Jour", list(range(1, 32)), index=0)
        
        with col2:
            Date_dayofweek = st.selectbox("Jour de la Semaine", 
                                         ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"],
                                         index=0)
            Date_quarter = st.selectbox("Trimestre", [1, 2, 3, 4], index=0)
            Date_is_weekend = st.checkbox("Week-end", value=False)
        
        with col3:
            st.markdown("**Période**")
            is_WeekDay = st.checkbox("Jour de Semaine", value=True)
            is_WeekEndDay = st.checkbox("Jour de Week-end", value=False)
            is_DayOff = st.checkbox("Jour Férié", value=False)
            is_Holidays = st.checkbox("Vacances", value=True)

    # Isoler le numéro de département
    dept = str(postcode).strip()[:2] if postcode else "00"

    # Calculer le timestamp
    reference_date = pd.Timestamp('2020-01-01')
    current_date = pd.Timestamp(year=Date_year, month=Date_month, day=Date_day)
    Date_timestamp = (current_date - reference_date).days
    
    # Convertir dayofweek en nombre
    dayofweek_map = {"Lundi": 0, "Mardi": 1, "Mercredi": 2, "Jeudi": 3, 
                     "Vendredi": 4, "Samedi": 5, "Dimanche": 6}
    Date_dayofweek_num = dayofweek_map[Date_dayofweek]
    
    st.markdown("---")
    st.header("3. Prédiction")
    
    # Ajustement du seuil de décision
    st.subheader(" Seuil de Décision")
    st.session_state.threshold = st.slider(
        "Seuil de probabilité pour classer comme 'Annulé'",
        min_value=0.0,
        max_value=1.0,
        value=st.session_state.threshold,
        step=0.01,
        help="Un seuil plus bas détecte plus d'annulations (plus de rappel), un seuil plus haut est plus prudent (plus de précision)"
    )
    
    st.markdown("###")
    
    if st.button(" Prédire l'Annulation", type="primary", use_container_width=True):
        with st.spinner("Calcul de la prédiction..."):
            try:
                # Préparer les données d'entrée
                input_dict = {
                    'RoomTypesAgr': RoomTypesAgr,
                    'CompPrixMedian_median': CompPrixMedian_median,
                    'price_ratio_median': price_ratio_median,
                    'Duration': Duration,
                    'Pm': Pm,
                    'RoomCount': RoomCount,
                    'Flex': int(Flex),
                    'Promo': int(Promo),
                    'Web': int(Web),
                    'Direct': int(Direct),
                    'Corpo': int(Corpo),
                    'Dayuse': int(Dayuse),
                    'Groupe': int(Groupe),
                    'Indiv': int(Indiv),
                    'Loisir': int(Loisir),
                    'OTA': int(OTA),
                    'lead_time': lead_time,
                    'is_WeekDay': int(is_WeekDay),
                    'is_WeekEndDay': int(is_WeekEndDay),
                    'is_DayOff': int(is_DayOff),
                    'is_Holidays': int(is_Holidays),
                    'NbEtoiles': NbEtoiles,
                    'is_event': int(is_event),
                    'Price': Price,
                    'NbHotel': NbHotel,
                    'Dispo': Dispo,
                    'Vendu': Vendu,
                    'OccupationRate': OccupationRate,
                    'Date_year': Date_year,
                    'Date_month': Date_month,
                    'Date_day': Date_day,
                    'Date_dayofweek': Date_dayofweek_num,
                    'Date_quarter': Date_quarter,
                    'Date_is_weekend': int(Date_is_weekend),
                    'Date_timestamp': Date_timestamp,
                    'dept': dept
                }
                
                # Encoder les données
                df_encoded = encode_input_data(input_dict, 
                                               st.session_state.one_hot_encoders,
                                               st.session_state.label_encoders,
                                               st.session_state.feature_columns)
                
                # Standardiser les features numériques
                columns_to_scale = [
                    'CompPrixMedian_median', 'price_ratio_median', 'Pm', 'Price',
                    'NbHotel', 'Dispo', 'Vendu', 'OccupationRate', 'Duration', 'lead_time'
                ]
                columns_to_scale = [col for col in columns_to_scale if col in df_encoded.columns]
                
                df_scaled = df_encoded.copy()
                df_scaled[columns_to_scale] = st.session_state.scaler.transform(df_encoded[columns_to_scale])
                #st.subheader("Données scalées")
                #st.dataframe(df_scaled)

                tresh = st.session_state.threshold
                # Prédire
                probability = st.session_state.model.predict_proba(df_scaled.values)[0, 1]
                prediction = 1 if probability >= tresh else 0
                
                # Afficher les résultats
                st.markdown("---")

                
                col1, col2 , col3 = st.columns([1, 1, 2.6])
                
                with col1:
                    st.subheader("Probabilités")
                    # Niveau de confiance
                    facteur = 1 / max(st.session_state.threshold, 1 - st.session_state.threshold)
                    confidence = abs(probability - st.session_state.threshold) * facteur
                    # Jauge de probabilité
                    fig_gauge = plot_prediction_gauge(probability, tresh)
                    st.plotly_chart(fig_gauge, use_container_width=True)



                with col2:
                    for i in range(11):
                        st.markdown("")

                    st.markdown(f"**Probabilité prédite : {probability * 100:.1f}%**")
                    st.markdown(f"**Seuil de décision : {tresh * 100:.1f}%**")
                    st.markdown(f"**Niveau de confiance du modèle : {confidence * 100:.1f}%**")
                
                with col3:
                    st.subheader("Recommandations")
                    for i in range(3):
                        st.markdown("")


                    # 1. statut global
                    is_risky = probability >= tresh

                    # 2. calcul de l'écart relatif au seuil
                    # exemple: seuil = 0.45, proba = 0.75 → dépassement = 0.30
                    exceed = probability - tresh

                    if not is_risky:
                        header_color = "success"
                        risk_label = "Réservation FIABLE"
                        detail_range = f"< {tresh * 100:.1f}%"
                        actions = [
                            "Traitement standard de la réservation",
                            "Opportunité d'upselling",
                            "Proposer des upgrades ou services premium",
                        ]
                    else:
                        # On gradue le risque en fonction de l'écart au seuil
                        if exceed >= 0.35:  # très largement au-dessus
                            header_color = "error"
                            risk_label = "Risque ÉLEVÉ d'annulation"
                            detail_range = f"{probability * 100:.1f}% (>> seuil {tresh * 100:.1f}%)"
                            actions = [
                                "Appliquer une politique d'annulation stricte",
                                "Exiger un acompte ou paiement complet",
                                "Contacter le client pour confirmer",
                                "Surréservation recommandée sur ce créneau",
                            ]
                        elif exceed >= 0.15:
                            header_color = "warning"
                            risk_label = "Risque MODÉRÉ d'annulation"
                            detail_range = f"{probability * 100:.1f}% (> seuil {tresh * 100:.1f}%)"
                            actions = [
                                "Envoyer un email de confirmation",
                                "Proposer une offre pour sécuriser la réservation",
                                "Mettre en place des rappels automatiques",
                            ]
                        else:
                            header_color = "info"
                            risk_label = "Risque FAIBLE d'annulation"
                            detail_range = f"{probability * 100:.1f}% (juste au-dessus du seuil {tresh * 100:.1f}%)"
                            actions = [
                                "Envoyer un email de bienvenue avec infos pratiques",
                                "Proposer des services additionnels",
                            ]

                    # Construire les puces sans indentation du tout
                    actions_md = "\n\n" + "\n".join([f"- {a}" for a in actions]) + "\n"

                    # 2. Construire le bloc final sans aucun indent qui traîne
                    box_md = (f"""
                    **{risk_label} {detail_range}**

                    
                    {actions_md}
                    """)

                    # Affichage Streamlit
                    if header_color == "error":
                        st.error(box_md)
                    elif header_color == "warning":
                        st.warning(box_md)
                    elif header_color == "info":
                        st.info(box_md)
                    elif header_color == "success":
                        st.success(box_md)


            except Exception as e:
                st.error(f" Erreur lors de la prédiction: {str(e)}")
                st.exception(e)

else:
    st.warning("Pour commencer, veuillez charger le modèle...")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p> Prédiction du Risque d'Annulation | E-Axess 2025</p>
</div>
""", unsafe_allow_html=True)

