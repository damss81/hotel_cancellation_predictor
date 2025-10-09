"""
Fonctions de visualisation réutilisables
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from typing import Optional


def plot_reservations_by_month(monthly_data: pd.DataFrame) -> go.Figure:
    """
    Crée un histogramme des réservations par mois

    Args:
        monthly_data: DataFrame avec colonnes 'year_month' et 'count'

    Returns:
        Figure plotly
    """
    fig = px.bar(
        monthly_data,
        x='year_month',
        y='count',
        title='Évolution des réservations par mois',
        labels={'year_month': 'Mois', 'count': 'Nombre de réservations'},
        color='count',
        color_continuous_scale='Blues'
    )

    fig.update_layout(
        xaxis_tickangle=-45,
        hovermode='x unified',
        showlegend=False
    )

    return fig


def plot_cancellation_pie(cancellation_stats: dict) -> go.Figure:
    """
    Crée un graphique camembert du taux d'annulation

    Args:
        cancellation_stats: Dictionnaire avec les comptages

    Returns:
        Figure plotly
    """
    labels = list(cancellation_stats.keys())
    values = list(cancellation_stats.values())

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.3,
        marker=dict(colors=['#2ecc71', '#e74c3c'])
    )])

    fig.update_layout(
        title='Répartition des réservations (Confirmées vs Annulées)',
        annotations=[dict(text='Statut', x=0.5, y=0.5, font_size=20, showarrow=False)]
    )

    return fig


def plot_categorical_analysis(df: pd.DataFrame, category_col: str, cancel_col: str) -> go.Figure:
    """
    Analyse le taux d'annulation par catégorie

    Args:
        df: DataFrame source
        category_col: Colonne catégorielle à analyser
        cancel_col: Colonne d'annulation

    Returns:
        Figure plotly
    """
    # Calcule le taux d'annulation par catégorie
    grouped = df.groupby(category_col)[cancel_col].agg(['sum', 'count']).reset_index()
    grouped['cancellation_rate'] = (grouped['sum'] / grouped['count']) * 100
    grouped = grouped.sort_values('cancellation_rate', ascending=False).head(15)

    fig = px.bar(
        grouped,
        x=category_col,
        y='cancellation_rate',
        title=f'Taux d\'annulation moyen par {category_col}',
        labels={category_col: category_col, 'cancellation_rate': 'Taux d\'annulation (%)'},
        color='cancellation_rate',
        color_continuous_scale='RdYlGn_r'
    )

    fig.update_layout(
        xaxis_tickangle=-45,
        hovermode='closest'
    )

    return fig


def plot_numerical_boxplot(df: pd.DataFrame, num_col: str, cancel_col: str) -> go.Figure:
    """
    Crée un boxplot d'une variable numérique selon le statut d'annulation

    Args:
        df: DataFrame source
        num_col: Colonne numérique à analyser
        cancel_col: Colonne d'annulation

    Returns:
        Figure plotly
    """
    df_copy = df.copy()
    df_copy['Statut'] = df_copy[cancel_col].map({0: 'Confirmé', 1: 'Annulé'})

    fig = px.box(
        df_copy,
        x='Statut',
        y=num_col,
        title=f'Distribution de {num_col} selon le statut',
        labels={'Statut': 'Statut de réservation', num_col: num_col},
        color='Statut',
        color_discrete_map={'Confirmé': '#2ecc71', 'Annulé': '#e74c3c'}
    )

    fig.update_layout(
        showlegend=False
    )

    return fig


def plot_correlation_heatmap(df: pd.DataFrame, numerical_cols: list) -> plt.Figure:
    """
    Crée une heatmap des corrélations entre variables numériques

    Args:
        df: DataFrame source
        numerical_cols: Liste des colonnes numériques

    Returns:
        Figure matplotlib
    """
    # Limite à 15 colonnes pour la lisibilité
    cols_to_use = numerical_cols[:15]

    # Calcule la matrice de corrélation
    corr_matrix = df[cols_to_use].corr()

    # Crée la figure
    fig, ax = plt.subplots(figsize=(12, 10))

    # Crée la heatmap
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt='.2f',
        cmap='coolwarm',
        center=0,
        square=True,
        linewidths=1,
        cbar_kws={"shrink": 0.8},
        ax=ax
    )

    ax.set_title('Matrice de corrélation des variables numériques', fontsize=16, pad=20)

    plt.tight_layout()

    return fig


def plot_feature_importance(feature_names: list, importances: list, top_n: int = 20) -> go.Figure:
    """
    Crée un graphique des importances des features

    Args:
        feature_names: Noms des features
        importances: Valeurs d'importance
        top_n: Nombre de features à afficher

    Returns:
        Figure plotly
    """
    # Crée un DataFrame et trie
    importance_df = pd.DataFrame({
        'feature': feature_names,
        'importance': importances
    }).sort_values('importance', ascending=False).head(top_n)

    fig = px.bar(
        importance_df,
        x='importance',
        y='feature',
        orientation='h',
        title=f'Top {top_n} variables les plus importantes',
        labels={'importance': 'Importance', 'feature': 'Variable'},
        color='importance',
        color_continuous_scale='Viridis'
    )

    fig.update_layout(
        yaxis={'categoryorder': 'total ascending'},
        showlegend=False
    )

    return fig


def plot_distribution_comparison(df: pd.DataFrame, num_col: str, cancel_col: str) -> go.Figure:
    """
    Compare la distribution d'une variable numérique entre annulés et confirmés

    Args:
        df: DataFrame source
        num_col: Colonne numérique
        cancel_col: Colonne d'annulation

    Returns:
        Figure plotly
    """
    df_copy = df.copy()
    df_copy['Statut'] = df_copy[cancel_col].map({0: 'Confirmé', 1: 'Annulé'})

    fig = px.histogram(
        df_copy,
        x=num_col,
        color='Statut',
        barmode='overlay',
        title=f'Distribution de {num_col} par statut',
        labels={num_col: num_col, 'count': 'Fréquence'},
        color_discrete_map={'Confirmé': '#2ecc71', 'Annulé': '#e74c3c'},
        opacity=0.7
    )

    fig.update_layout(
        hovermode='x unified'
    )

    return fig
