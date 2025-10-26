"""
Page d'entraînement et d'évaluation du modèle
Avec curseur dynamique pour ajuster le seuil de décision
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder, OneHotEncoder
from sklearn.metrics import (
    confusion_matrix, classification_report, roc_auc_score, 
    accuracy_score, precision_score, recall_score, f1_score,
    roc_curve, precision_recall_curve
)
import joblib
from pathlib import Path

# Configuration de la page
st.set_page_config(
    page_title="Training - Prédiction d'Annulation",
    page_icon="",
    layout="wide"
)

st.title(" Entraînement & Évaluation du Modèle")

# Initialiser les variables de session
if 'model_trained' not in st.session_state:
    st.session_state.model_trained = False
if 'model' not in st.session_state:
    st.session_state.model = None
if 'X_test' not in st.session_state:
    st.session_state.X_test = None
if 'y_test' not in st.session_state:
    st.session_state.y_test = None
if 'y_proba' not in st.session_state:
    st.session_state.y_proba = None
if 'feature_names' not in st.session_state:
    st.session_state.feature_names = None
if 'scaler' not in st.session_state:
    st.session_state.scaler = None
if 'one_hot_encoders' not in st.session_state:
    st.session_state.one_hot_encoders = {}
if 'label_encoders' not in st.session_state:
    st.session_state.label_encoders = {}


def load_and_prepare_data(data_path):
    """Charge et prépare les données"""
    df = pd.read_csv(data_path)
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
    return df


def split_train_test(df, train_ratio=0.7):
    """Split par date"""
    unique_dates = df['Date'].dropna().unique()
    unique_dates = np.sort(unique_dates)
    split_index = int(len(unique_dates) * train_ratio)
    split_date = unique_dates[split_index]
    
    df_train = df[df['Date'] < split_date].copy()
    df_test = df[df['Date'] >= split_date].copy()
    
    return df_train, df_test


def encode_categorical(df_train, df_test):
    """Encode les variables catégorielles - retourne deux dictionnaires séparés"""
    variables_nominales = ['hotCode', 'RoomTypesAgr']
    variables_ordinales = ['NbEtoiles', 'RoomCount']
    
    df_train_final = df_train.copy()
    df_test_final = df_test.copy()
    one_hot_encoders = {}
    label_encoders = {}
    
    # One-Hot Encoding
    for col in variables_nominales:
        if col in df_train_final.columns:
            df_train_final[col] = df_train_final[col].fillna('Unknown')
            df_test_final[col] = df_test_final[col].fillna('Unknown')
            
            ohe = OneHotEncoder(sparse_output=False, drop='first', handle_unknown='ignore')
            train_encoded = ohe.fit_transform(df_train_final[[col]])
            test_encoded = ohe.transform(df_test_final[[col]])
            
            feature_names = [f"{col}_{cat}" for cat in ohe.categories_[0][1:]]
            
            train_encoded_df = pd.DataFrame(train_encoded, columns=feature_names, index=df_train_final.index)
            test_encoded_df = pd.DataFrame(test_encoded, columns=feature_names, index=df_test_final.index)
            
            df_train_final = pd.concat([df_train_final, train_encoded_df], axis=1)
            df_test_final = pd.concat([df_test_final, test_encoded_df], axis=1)
            
            df_train_final.drop(col, axis=1, inplace=True)
            df_test_final.drop(col, axis=1, inplace=True)
            
            one_hot_encoders[col] = ohe
    
    # Label Encoding
    for col in variables_ordinales:
        if col in df_train_final.columns:
            le = LabelEncoder()
            df_train_final[col] = df_train_final[col].fillna('Unknown')
            df_test_final[col] = df_test_final[col].fillna('Unknown')
            
            df_train_final[col] = le.fit_transform(df_train_final[col])
            df_test_final[col] = le.transform(df_test_final[col])
            
            label_encoders[col] = le
    
    return df_train_final, df_test_final, one_hot_encoders, label_encoders


def add_date_features(df):
    """Ajoute des features temporelles"""
    df = df.copy()
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
        df['Date_year'] = df['Date'].dt.year
        df['Date_month'] = df['Date'].dt.month
        df['Date_day'] = df['Date'].dt.day
        df['Date_dayofweek'] = df['Date'].dt.dayofweek
        df['Date_quarter'] = df['Date'].dt.quarter
        df['Date_is_weekend'] = (df['Date'].dt.dayofweek >= 5).astype(int)
        
        reference_date = pd.Timestamp('2020-01-01')
        df['Date_timestamp'] = (df['Date'] - reference_date).dt.days
        
        df = df.drop('Date', axis=1)
    return df


def standardize_features(df_train, df_test):
    """Standardise les features"""
    columns_to_scale = [
        'CompPrixMedian_median', 'price_ratio_median', 'Pm', 'Price',
        'NbHotel', 'Dispo', 'Vendu', 'OccupationRate', 'Duration', 'lead_time'
    ]
    columns_to_scale = [col for col in columns_to_scale if col in df_train.columns]
    
    scaler = StandardScaler()
    df_train_scaled = df_train.copy()
    df_test_scaled = df_test.copy()
    
    df_train_scaled[columns_to_scale] = scaler.fit_transform(df_train[columns_to_scale])
    df_test_scaled[columns_to_scale] = scaler.transform(df_test[columns_to_scale])
    
    return df_train_scaled, df_test_scaled, scaler


def calculate_metrics(y_true, y_pred):
    """Calcule toutes les métriques"""
    return {
        'accuracy': accuracy_score(y_true, y_pred),
        'precision': precision_score(y_true, y_pred, zero_division=0),
        'recall': recall_score(y_true, y_pred, zero_division=0),
        'f1': f1_score(y_true, y_pred, zero_division=0)
    }


def plot_confusion_matrix(cm, threshold):
    """Crée une matrice de confusion interactive"""
    # cm original de sklearn : lignes=réel, colonnes=prédiction
    # [[TN, FP],
    #  [FN, VP]]
    
    fig = go.Figure(data=go.Heatmap(
        z=cm,
        x=['Prédiction: Non Annulé', 'Prédiction: Annulé'],
        y=['Réel: Non Annulé', 'Réel: Annulé'],
        text=cm,
        texttemplate='%{text}',
        textfont={"size": 20},
        colorscale='Blues',
        showscale=True
    ))
    
    fig.update_layout(
        title=f'Matrice de Confusion (Seuil: {threshold:.2f})',
        xaxis_title='Prédiction',
        yaxis_title='Réalité',
        height=400,
        width=500
    )
    
    return fig


def plot_metrics_evolution(y_test, y_proba):
    """Trace l'évolution des métriques en fonction du seuil"""
    thresholds = np.linspace(0, 1, 100)
    metrics_data = {
        'threshold': [],
        'accuracy': [],
        'precision': [],
        'recall': [],
        'f1': []
    }
    
    for t in thresholds:
        y_pred = (y_proba >= t).astype(int)
        metrics = calculate_metrics(y_test, y_pred)
        metrics_data['threshold'].append(t)
        metrics_data['accuracy'].append(metrics['accuracy'])
        metrics_data['precision'].append(metrics['precision'])
        metrics_data['recall'].append(metrics['recall'])
        metrics_data['f1'].append(metrics['f1'])
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=metrics_data['threshold'], y=metrics_data['accuracy'], 
                             mode='lines', name='Accuracy', line=dict(width=2)))
    fig.add_trace(go.Scatter(x=metrics_data['threshold'], y=metrics_data['precision'], 
                             mode='lines', name='Precision', line=dict(width=2)))
    fig.add_trace(go.Scatter(x=metrics_data['threshold'], y=metrics_data['recall'], 
                             mode='lines', name='Recall', line=dict(width=2)))
    fig.add_trace(go.Scatter(x=metrics_data['threshold'], y=metrics_data['f1'], 
                             mode='lines', name='F1-Score', line=dict(width=2)))
    
    fig.update_layout(
        title='Évolution des Métriques en Fonction du Seuil',
        xaxis_title='Seuil de Décision',
        yaxis_title='Score',
        height=400,
        hovermode='x unified'
    )
    
    return fig


def plot_roc_curve(y_test, y_proba):
    """Trace la courbe ROC"""
    fpr, tpr, _ = roc_curve(y_test, y_proba)
    auc = roc_auc_score(y_test, y_proba)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=fpr, y=tpr, mode='lines', 
                             name=f'ROC (AUC={auc:.3f})', line=dict(width=2)))
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode='lines', 
                             name='Random', line=dict(dash='dash', color='gray')))
    
    fig.update_layout(
        title='Courbe ROC',
        xaxis_title='Taux de Faux Positifs',
        yaxis_title='Taux de Vrais Positifs',
        height=400
    )
    
    return fig


def plot_feature_importance(model, feature_names, top_n=20):
    """Affiche l'importance des features"""
    importance_df = pd.DataFrame({
        'feature': feature_names,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False).head(top_n)
    
    fig = px.bar(importance_df, x='importance', y='feature', orientation='h',
                 title=f'Top {top_n} Features Importantes')
    fig.update_layout(height=500, yaxis={'categoryorder': 'total ascending'})
    
    return fig


# Interface principale
st.markdown("---")

# Section 1: Entraînement du modèle
st.header("1. Entraînement du Modèle")

col1, col2 = st.columns([2, 1])

with col1:
    data_path = st.text_input("Chemin du fichier CSV", value="../data_prepared_step11.csv")

with col2:
    st.markdown("###")
    train_button = st.button(" Entraîner le Modèle", type="primary", use_container_width=True)

if train_button:
    with st.spinner("Entraînement en cours... Cela peut prendre quelques minutes ⏳"):
        try:
            # 1. Chargement des données
            progress_bar = st.progress(0)
            st.info(" Chargement des données...")
            df = load_and_prepare_data(data_path)
            progress_bar.progress(10)
            
            # 2. Split
            st.info(" Split train/test...")
            df_train, df_test = split_train_test(df, train_ratio=0.7)
            progress_bar.progress(20)
            
            # 3. Encodage
            st.info("🔢 Encodage des variables catégorielles...")
            df_train, df_test, one_hot_encoders, label_encoders = encode_categorical(df_train, df_test)
            st.session_state.one_hot_encoders = one_hot_encoders
            st.session_state.label_encoders = label_encoders
            progress_bar.progress(30)
            
            # 4. Features temporelles
            st.info(" Ajout des features temporelles...")
            df_train = add_date_features(df_train)
            df_test = add_date_features(df_test)
            progress_bar.progress(40)
            
            # 5. Standardisation
            st.info(" Standardisation des features...")
            df_train, df_test, scaler = standardize_features(df_train, df_test)
            st.session_state.scaler = scaler
            progress_bar.progress(50)
            
            # 6. Préparation X, y
            st.info(" Préparation des données...")
            y_train = df_train['is_cancelled'].values
            y_test = df_test['is_cancelled'].values
            X_train = df_train.drop('is_cancelled', axis=1)
            X_test = df_test.drop('is_cancelled', axis=1)
            
            st.session_state.feature_names = X_train.columns.tolist()
            progress_bar.progress(60)
            
            # 7. Entraînement
            st.info(" Entraînement du RandomForest...")
            model = RandomForestClassifier(
                n_estimators=500,
                max_depth=82,
                min_samples_split=40,
                max_features='sqrt',
                criterion='gini',
                bootstrap=True,
                random_state=42,
                n_jobs=-1
            )
            model.fit(X_train.values, y_train)
            progress_bar.progress(90)
            
            # 8. Prédictions
            st.info(" Génération des prédictions...")
            y_proba = model.predict_proba(X_test.values)[:, 1]
            
            # Sauvegarde dans session_state
            st.session_state.model = model
            st.session_state.X_test = X_test.values
            st.session_state.y_test = y_test
            st.session_state.y_proba = y_proba
            st.session_state.model_trained = True
            
            progress_bar.progress(100)
            
            st.success(" Modèle entraîné avec succès!")
            st.balloons()
            
            # Afficher les statistiques de base
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Observations Train", len(X_train))
            with col2:
                st.metric("Observations Test", len(X_test))
            with col3:
                st.metric("Nombre de Features", len(st.session_state.feature_names))
            with col4:
                auc = roc_auc_score(y_test, y_proba)
                st.metric("ROC-AUC", f"{auc:.3f}")
        
        except Exception as e:
            st.error(f" Erreur lors de l'entraînement: {str(e)}")

st.markdown("---")

# Section 2: Évaluation avec seuil dynamique
if st.session_state.model_trained:
    st.header("2. Évaluation du Modèle avec Seuil Dynamique")
    
    # Curseur de seuil
    st.subheader(" Ajustement du Seuil de Décision")
    threshold = st.slider(
        "Seuil de probabilité pour classer comme 'Annulé'",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.01,
        help="Un seuil plus bas détecte plus d'annulations (plus de rappel), un seuil plus haut est plus prudent (plus de précision)"
    )
    
    # Calculer les prédictions avec le seuil choisi
    y_pred = (st.session_state.y_proba >= threshold).astype(int)
    metrics = calculate_metrics(st.session_state.y_test, y_pred)
    cm = confusion_matrix(st.session_state.y_test, y_pred)
    
    # Afficher les métriques
    st.subheader(" Métriques de Performance")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Accuracy", f"{metrics['accuracy']:.3f}")
    with col2:
        st.metric("Precision", f"{metrics['precision']:.3f}")
    with col3:
        st.metric("Recall", f"{metrics['recall']:.3f}")
    with col4:
        st.metric("F1-Score", f"{metrics['f1']:.3f}")
    
    # Visualisations
    st.markdown("###")
    col1, col2 = st.columns(2)
    
    with col1:
        # Matrice de confusion
        fig_cm = plot_confusion_matrix(cm, threshold)
        st.plotly_chart(fig_cm, use_container_width=True)
        
        # Détails de la matrice
        st.markdown("**Détails de la Matrice:**")
        st.write(f" Vrais Négatifs: {cm[0,0]} (Non annulé correctement prédit)")
        st.write(f" Faux Positifs: {cm[0,1]} (Fausse alarme d'annulation)")
        st.write(f" Faux Négatifs: {cm[1,0]} (Annulation manquée)")
        st.write(f" Vrais Positifs: {cm[1,1]} (Annulation correctement détectée)")
    
    with col2:
        # Courbe ROC
        fig_roc = plot_roc_curve(st.session_state.y_test, st.session_state.y_proba)
        st.plotly_chart(fig_roc, use_container_width=True)
    
    # Évolution des métriques
    st.markdown("###")
    st.subheader(" Impact du Seuil sur les Métriques")
    fig_metrics = plot_metrics_evolution(st.session_state.y_test, st.session_state.y_proba)
    st.plotly_chart(fig_metrics, use_container_width=True)
    
    # Feature importance
    st.markdown("---")
    st.subheader(" Features Importantes")
    fig_importance = plot_feature_importance(st.session_state.model, st.session_state.feature_names, top_n=20)
    st.plotly_chart(fig_importance, use_container_width=True)
    
    # Section de sauvegarde
    st.markdown("---")
    st.header(" Sauvegarde du Modèle")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        save_path = st.text_input("Dossier de sauvegarde", value="PKL")
    with col2:
        st.markdown("###")
        if st.button(" Sauvegarder", type="primary", use_container_width=True):
            try:
                Path(save_path).mkdir(exist_ok=True)
                
                joblib.dump(st.session_state.model, f"{save_path}/random_forest_model.pkl")
                joblib.dump(st.session_state.scaler, f"{save_path}/scaler.pkl")
                joblib.dump(st.session_state.one_hot_encoders, f"{save_path}/one_hot_encoders.pkl")
                joblib.dump(st.session_state.label_encoders, f"{save_path}/label_encoders.pkl")
                joblib.dump(st.session_state.feature_names, f"{save_path}/feature_columns.pkl")
                
                st.success(f" Modèle sauvegardé dans {save_path}")
            except Exception as e:
                st.error(f" Erreur lors de la sauvegarde: {str(e)}")

else:
    st.info("👆 Veuillez d'abord entraîner le modèle pour voir les résultats d'évaluation")

