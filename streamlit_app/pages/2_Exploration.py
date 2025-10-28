"""
Page Exploration - Analyse exploratoire des données

Cette page présente l'analyse exploratoire avec visualisations,
statistiques descriptives et justification des preprocessings.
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
from utils import load_data, display_data_info

# Configuration des figures
# Configuration globale matplotlib
plt.rcParams.update({
    'font.size': 10,           # Taille par défaut
    'axes.titlesize': 12,      # Titres des axes
    'axes.labelsize': 11,      # Labels des axes
    'xtick.labelsize': 9,      # Labels des ticks x
    'ytick.labelsize': 9,      # Labels des ticks y
    'legend.fontsize': 9,      # Légende
    'figure.titlesize': 14     # Titre de la figure
})

def create_figure(figsize=(8, 5), dpi=100):
    # Crée une figure avec des paramètres optimisés pour Streamlit
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    
    # Marges optimisées
    plt.tight_layout(pad=2.0)
    
    return fig, ax

# Configuration seaborn
sns.set_context("notebook", font_scale=0.9)
sns.set_style("whitegrid")

# Configuration de la page
st.set_page_config(
    page_title="Pre-Processing, Exploration et Featuring des Données",
    page_icon="",
    layout="wide"
)

# Titre de la page
st.title("Pre-Processing, Exploration et Featuring des Données")
st.markdown("---")

# Chargement automatique des données
# Remplacez "data_exploration.parquet" par le nom de votre fichier
try:
    df = load_data("DataCompleteExactFiltered_H22.parquet")#data_exploration.parquet")
except:
    st.warning("Fichier 'data_exploration.parquet' non trouvé. Utilisation de données d'exemple.")
    # Créer un DataFrame d'exemple pour la démo
    df = pd.DataFrame({
        'colonne_1': range(100),
        'colonne_2': range(100, 200),
        'categorie': ['A', 'B', 'C'] * 33 + ['A']
    })


# Fonctions avec cache pour optimisation
@st.cache_data
def compute_statistics(_df):
    """Calcule les statistiques descriptives (mise en cache)"""
    return _df.describe()

@st.cache_data
def compute_missing_values(_df):
    """Calcule les valeurs manquantes (mise en cache)"""
    missing = _df.isnull().sum()
    if missing.sum() > 0:
        missing_df = pd.DataFrame({
            'Colonne': missing.index,
            'Valeurs Manquantes': missing.values,
            'Pourcentage': (missing.values / len(_df) * 100).round(2)
        }).query('`Valeurs Manquantes` > 0')
        return missing_df
    return None

@st.cache_resource
def plot_distribution_histbox(_df, column_name):
    """Crée un histogramme et un boxplot (mise en cache)"""
    df = _df
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
    sns.histplot(data=df, x=column_name, kde=True, ax=ax1)
    ax1.set_title(f"Distribution de {column_name}")
    ax1.set_xlabel(column_name)
    ax1.set_ylabel("Fréquence")
    sns.boxplot(data=df, x=column_name, ax=ax2)
    ax2.set_title(f"Boxplot de {column_name}")
    ax2.set_xlabel(column_name)
    plt.tight_layout()
    return fig

@st.cache_resource
def plot_correlation_heatmap(_df):
    """Crée une heatmap de corrélation (mise en cache)"""
    df = _df
    numeric_df = df.select_dtypes(include=['int64', 'float64'])
    corr_matrix = numeric_df.corr()
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='RdBu_r', 
                center=0, square=True, linewidths=1, 
                cbar_kws={"shrink": 0.8}, ax=ax)
    ax.set_title("Matrice de Corrélation", fontsize=14, fontweight='bold')
    plt.tight_layout()
    return fig


# ========================================
# Section 0 : Pre-processing des données brutes
# ========================================
st.header("Pre-processing des données brutes - création d'un pipeline")

st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
   Les données brutes étant réparties dans plusieurs fichiers, une première étape de jointures et de pré-traitements a été réalisée pour permettre d'explorer les données et corréler les différentes variables.<br>
    </div>
    """, unsafe_allow_html=True)

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Création d'un pipeline de traitement ")

    with st.expander("Objectif 1 - Standardiser les traitements des données brutes"):
        st.markdown("""
        **Description** : Chargement, nettoyage, enrichissement et fusionner les données des différents hôtels

        **Fonctionnalités** :
        - Nettoyage de base
        - Enrichir les données de réservations
        - Merger avec les données marchés
        - disposer d'un code robuste pour intégrer de nouveaux hôtels
        
        **Effort estimé** : Elevé

        """)

    with st.expander("Objectif 2 : Performance"):
        st.markdown("""
        **Description** : Au fur et à mesure, le code a été optimisé pour permettre permettre d'inclure de nouveaux hôtels de façon robuste

        **Optimisations** :
        - Merges vectorisés, zéro boucle Python critique.
        - Format Parquet compressé pour les sorties.
        - DuckDB pour le join Marchés volumineux (~77M lignes).       
        - Logging détaillé et gestion d’erreurs.

        **Effort estimé** : Élevé

        """)

with col2:
    st.subheader("Préprocessing principaux")

    with st.expander("Enrichissement des données réservations"):
        st.markdown("""
        **Description** : création d'un dataset reservations consolidées et enrichies

        **Fonctionnalités** :
        - Normalisation des nombreux formats de dates (heure, fuseaux)
        - Logique d'annulation consolidée avec détection d'une date d'annulation postérieure à la création
        - Agrégation des données hotels
        - Featuring : lead time, is_noshow, delai_annulation
        - Nettoyage et mapping des types de chambres en catégories lisibles
        - Ajout de colonnes calendrier is_WeekEnd, is_DayOff, is_Holidays ...
        - Nettoyage des évements et création d'une variable booléenne is_events
        - Merge : resa + hotelsInfos + events sortie : ResaEnhanced.parquet


        **Effort estimé** : Moyen

        """)

    with st.expander("Merge et featuring des données Marchés et concurrents"):
        st.markdown("""
        **Description** : Merge des données ResaEnhanced avec les données marchés et concurrences locales

        **Fonctionnalités** :
        - Filtrage temporel entre les dates des différents fichiers pour étendue commune
        - Fusion multi-sources alignée sur Date / ArrivalDate / CodePostal.
        - Optimisation Merge avec Marchés car gros fichiers
        - Calcul de métriques : ratios de prix concurrence, taux de disponibilité du marché
        - Création d'un dataset : DataCompleteExactFiltered.parquet par hôtels puis agrégé DataCompleteExactFiltered_H22.parquet

        **Effort estimé** : Elevé

        """)




st.markdown("---")


# Conclusion
#st.success("""
#**Ces perspectives sont des pistes d'amélioration à discuter et prioriser
#en fonction des besoins métier et des ressources disponibles.**
#""")


# ========================================
# Section 1: Volumétrie des données
# ========================================
st.header("Informations sur les données issues du Pipeline de traitement")

st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    Le dataset analysé dans cette application correspond à une version mergée des différents fichiers, des nettoyages de base ont déjà effectués. De plus, nous avons procéder à une consolidation des annulations en vérifiant que chaque réservations correspondait à deux lignes avec le même identifiant et un statut différent 'C' puis 'S' à une date de réservation postérieure. <br>
    </div>
    """, unsafe_allow_html=True)

display_data_info(df)

with st.expander("Aperçu des données brutes"):
    st.dataframe(df.head(20), use_container_width=True)

st.markdown("---")

# ========================================
# Section 2: Analyse Descriptive
# ========================================
st.header("Analyse Descriptive")

# Tabs pour organiser les analyses
tab1, tab2 = st.tabs(["Statistiques", "Distributions"])

with tab1:
    st.subheader("Statistiques Descriptives")
    
    # Utilisation de la fonction avec cache
    stats_df = compute_statistics(df)
    st.dataframe(stats_df, use_container_width=True)

    # Informations sur les valeurs manquantes
    st.subheader("Valeurs Manquantes")
    missing_df = compute_missing_values(df)
    
    if missing_df is not None:
        st.dataframe(missing_df, use_container_width=True)
    else:
        st.success("Aucune valeur manquante détectée")

with tab2:
    st.subheader("Distributions des Variables")
    
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    if numeric_cols:
        selected_col = st.selectbox("Sélectionnez une variable numérique", numeric_cols)
        
        # Utilisation de la fonction avec cache
        fig = plot_distribution_histbox(df, selected_col)
        st.pyplot(fig)
        plt.close()

st.markdown("---")

# ========================================
# Section 3: Visualisations Personnalisées
# ========================================
st.header("Exploration et Visualisations Approfondies")

@st.cache_resource
def plot_reservation_status_distribution(_df, col="is_cancelled"):
   # Trace la répartition des réservations annulées et maintenues.
    df = _df
    print("CALCUL EN COURS")
    # Comptes et pourcentages
    counts = df[col].value_counts()
    percentages = df[col].value_counts(normalize=True) * 100

    print("Nombre de réservations annulées / maintenues :")
    print(counts)
    print("\nPourcentages :")
    print(percentages.round(2))

    # Tracé
    fig, ax = create_figure()
    ax = sns.barplot(x=counts.index, y=counts.values, palette=["#66c2a5", "#fc8d62"])

    for i, v in enumerate(counts.values):
        pct = percentages.iloc[i]
        ax.text(i, v + max(counts.values)*0.01, f"{v}\n({pct:.1f}%)", ha="center", fontsize=10)

    plt.xticks([0, 1], ["Maintenues", "Annulées"])
    plt.title("Répartition des réservations (annulées vs maintenues)")
    plt.ylabel("Nombre")
    plt.tight_layout()

    return fig

@st.cache_resource
def plot_lead_time_cancellation(_df, col_lead="lead_time", col_cancel="is_cancelled"):
    # Trace un histogramme du nombre de réservations maintenues et annulées
    # selon des catégories de délai de réservation (lead_time), avec annotation
    # du taux d'annulation au-dessus des barres.
    df = _df
    print("CALCUL EN COURS")
    # Définition des intervalles (bins)
    bins = [0, 7, 14, 30, 60, 90, 180, 365, df[col_lead].max()]
    labels = ["0-7j", "8-14j", "15-30j", "31-60j", "61-90j", "91-180j", "181-365j", ">365j"]

    # Catégorisation du lead_time
    df = df.copy()
    df["lead_time_cat"] = pd.cut(df[col_lead], bins=bins, labels=labels, include_lowest=True, right=True)

    # Comptage par catégorie et statut
    cat_counts = (
        df.groupby(["lead_time_cat", col_cancel])
        .size()
        .reset_index(name="count")
    )

    # Calcul du taux d'annulation
    total_by_cat = cat_counts.groupby("lead_time_cat")["count"].sum()
    cancelled_by_cat = cat_counts[cat_counts[col_cancel] == True].set_index("lead_time_cat")["count"]
    cancel_rate = (cancelled_by_cat / total_by_cat * 100).round(1)

    # Tracé
    fig, ax = create_figure()
    ax = sns.barplot(
        data=cat_counts,
        x="lead_time_cat",
        y="count",
        hue=col_cancel,
        palette=["#66c2a5", "#fc8d62"],
        dodge=True
    )

    # Annotation du taux d'annulation au-dessus des barres "Annulées"
    for i, label in enumerate(labels):
        if label in cancelled_by_cat.index:
            y_val = cancelled_by_cat[label]
            ax.text(
                i, 
                y_val + (y_val * 0.03),  # légèrement au-dessus de la barre
                f"{cancel_rate[label]}%", 
                ha="center", va="bottom", fontsize=9, fontweight="bold", color="black"
            )

    # Style général
    plt.title("Réservations annulées vs maintenues par catégorie de lead_time")
    plt.xlabel("Catégories de lead_time")
    plt.ylabel("Nombre de réservations")
    plt.legend(title="Statut", labels=["Maintenue", "Annulée"], frameon=True, loc="upper right")
    plt.tight_layout()

    return fig

@st.cache_resource
def plot_lead_time_cancellation_combined(_df, col_lead="lead_time", col_cancel="is_cancelled"):
    """
    Trace un graphique combiné avec :
    - Axe gauche : volume des réservations (barres empilées ou groupées)
    - Axe droit : taux d'annulation (courbe)
    """
    df = _df
    print("CALCUL EN COURS")
    # Définition des intervalles (bins)
    bins = [0, 7, 14, 30, 60, 90, 180, 365, df[col_lead].max()]
    labels = ["0-7j", "8-14j", "15-30j", "31-60j", "61-90j", "91-180j", "181-365j", ">365j"]

    # Catégorisation du lead_time
    df = df.copy()
    df["lead_time_cat"] = pd.cut(df[col_lead], bins=bins, labels=labels, include_lowest=True, right=True)

    # Comptage par catégorie et statut
    cat_counts = (
        df.groupby(["lead_time_cat", col_cancel])
        .size()
        .reset_index(name="count")
    )

    # Calcul du taux d'annulation
    total_by_cat = cat_counts.groupby("lead_time_cat")["count"].sum()
    cancelled_by_cat = cat_counts[cat_counts[col_cancel] == True].set_index("lead_time_cat")["count"]
    cancel_rate = (cancelled_by_cat / total_by_cat * 100).round(1)

    # Création de la figure
    fig, ax1 = create_figure()

    # AXE GAUCHE : Barres des réservations
    sns.barplot(
        data=cat_counts,
        x="lead_time_cat",
        y="count",
        hue=col_cancel,
        palette=["#66c2a5", "#fc8d62"],
        dodge=True,
        ax=ax1
    )
    
    ax1.set_xlabel("Catégories de lead_time", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Nombre de réservations", fontsize=11, fontweight="bold", color="#333")
    ax1.tick_params(axis='y', labelcolor="#333")
    ax1.legend(title="Statut", labels=["Maintenue", "Annulée"], frameon=True, loc="upper left")

    # AXE DROIT : Courbe du taux d'annulation
    ax2 = ax1.twinx()
    
    # Tracer la courbe
    x_positions = range(len(labels))
    ax2.plot(
        x_positions,
        [cancel_rate.get(label, 0) for label in labels],
        marker="o",
        linewidth=2.5,
        color="red",
        label="Taux d'annulation",
        markersize=8,
        zorder=10
    )
    
    # Annotation des valeurs du taux d'annulation
    for i, label in enumerate(labels):
        if label in cancel_rate.index:
            pct = cancel_rate[label]
            ax2.text(
                i, 
                pct + 1.5,
                f"{pct}%",
                ha="center", 
                va="bottom",
                fontsize=9, 
                fontweight="bold", 
                color="darkred",
                zorder=11
            )
    
    ax2.set_ylabel("Taux d'annulation (%)", fontsize=11, fontweight="bold", color="red")
    ax2.tick_params(axis='y', labelcolor="red")
    ax2.set_ylim(0, cancel_rate.max() + 10)
    ax2.grid(axis="y", linestyle="--", alpha=0.3)
    ax2.legend(loc="upper right")

    # Titre général
    plt.title("Volume de réservations et taux d'annulation par catégorie de lead_time", 
              fontsize=13, fontweight="bold", pad=20)
    
    plt.tight_layout()
    
    return fig

@st.cache_resource
def plot_cancel_rate_by_channel(_df, channels):
    #  Trace le volume de réservations maintenues et annulées par canal
    #  avec le taux d'annulation annoté.
    df = _df
    print("CALCUL EN COURS")
    data = []

    for canal in channels:
        if canal not in df.columns:
            continue
        subset = df[df[canal]]
        if subset.empty:
            continue

        total = len(subset)
        annule = subset["is_cancelled"].sum()
        maintenu = total - annule
        taux = annule / total * 100

        data += [
            {"Canal": canal, "Statut": "Maintenue", "Count": maintenu, "Taux": taux},
            {"Canal": canal, "Statut": "Annulée", "Count": annule, "Taux": taux},
        ]

    df_plot = pd.DataFrame(data)
    if df_plot.empty:
        print("Aucune donnée à afficher pour les canaux spécifiés.")
        return

    fig, ax = create_figure()
    ax = sns.barplot(
        data=df_plot,
        x="Canal",
        y="Count",
        hue="Statut",
        palette={"Maintenue": "#66c2a5", "Annulée": "#fc8d62"}
    )

    # Annoter le taux d'annulation
    for i, canal in enumerate(df_plot["Canal"].unique()):
        row = df_plot[(df_plot["Canal"] == canal) & (df_plot["Statut"] == "Annulée")].iloc[0]
        ax.text(i, row["Count"] + df_plot["Count"].max() * 0.02,
                f"{row['Taux']:.1f}%", ha="center", va="bottom", fontweight="bold")

    plt.title("Volume de réservations et taux d'annulation par canal")
    plt.xlabel("Canal de réservation")
    plt.ylabel("Nombre de réservations")
    plt.xticks(rotation=45)
    plt.legend(title="Statut")

    return fig

@st.cache_resource
def plot_cancel_rate_by_stars(_df, col_cancelled="is_cancelled"):
    df = _df    
    print("CALCUL EN COURS")
    fig, ax = create_figure()
    
    ax = sns.boxplot(
        data=df,
        x="NbEtoiles",
        y="cancellation_time",
        palette="Oranges"
    )

    plt.title("Distribution du délai d'annulation par nombre d'étoiles")
    plt.xlabel("Nombre d'étoiles")
    plt.ylabel("Délai d'annulation (jours)")
    plt.ylim(0, 250)  # limite l'axe des Y

    # Calculer et annoter la médiane pour chaque groupe
    grouped = df.groupby("NbEtoiles")["cancellation_time"].median()
    for i, nb_etoiles in enumerate(sorted(df["NbEtoiles"].unique())):
        median_val = grouped.loc[nb_etoiles]
        ax.text(
            i, 
            median_val + 2,  # légèrement au-dessus de la médiane
            f"{median_val:.1f}", 
            ha='center', va='bottom', color='black', fontweight='bold'
        )

    return fig

#@st.cache_resource
# il y a une erreur dans la fonction suivante (à corriger)
def plot_repartion_hotels_by_dpt(_df):
    df = _df
    print("CALCUL EN COURS")
    # Calcul du nombre de réservations par catégorie et statut
    cat_counts = (
        df.groupby(["lead_time_cat", "is_cancelled"])
        .size()
        .reset_index(name="count")
    )

    # Calcul du taux d'annulation par catégorie
    total_by_cat = cat_counts.groupby("lead_time_cat")["count"].sum()
    cancelled_by_cat = cat_counts[cat_counts["is_cancelled"] == True].set_index("lead_time_cat")["count"]
    cancel_rate = (cancelled_by_cat / total_by_cat * 100).round(1)

    # Boxplot + stripplot pour visualiser la distribution des hôtels par département
    fig, ax = create_figure()
    sns.boxplot(
        data=df,
        x="departement",
        y="cancel_rate",
        palette="pastel",
        showfliers=False
    )
    sns.stripplot(
        data=df,
        x="departement",
        y="cancel_rate",
        hue="departement",
        palette="tab20",
        dodge=False,
        size=4,
        alpha=0.7
    )
    plt.title("Distribution du taux d'annulation par département")
    plt.ylabel("Taux d'annulation (%)")
    plt.xlabel("Département")
    plt.legend([],[], frameon=False)  # éviter double légende

    return fig

@st.cache_resource
def plot_repartition_hotels_dept_75_91(_df):
    df_hotel = _df
    print("CALCUL EN COURS")
    #df_hotel = df.copy()
    df_hotel["Statut"] = df_hotel["is_cancelled"].map({True: "Annulée", False: "Maintenue"})

    # Ne garder que Paris (75xxx) et Essonne (91xxx)
    df_hotel = df_hotel[df_hotel["CodePostal"].str[:2].isin(["75", "91"])]

    # Construire les labels
    def build_label(row):
        dept = row["CodePostal"][:2]
        if dept == "75":  # Paris
            arr = row["CodePostal"][-2:]  # ex: 75015 → "15"
            return f"{row['hotCode']} | Paris {arr}e | {row['NbEtoiles']}★"
        elif dept == "91":  # Essonne
            return f"{row['hotCode']} | {row['Ville']} (91) | {row['NbEtoiles']}★"
        else:
            return row["hotCode"]

    df_hotel["Hotel_Label"] = df_hotel.apply(build_label, axis=1)

    # Somme des réservations par hôtel et statut
    hotel_counts = df_hotel.groupby(["Hotel_Label", "Statut"])["Id"].count().reset_index(name="count")

    # Calcul du taux d'annulation
    total_per_hotel = hotel_counts.groupby("Hotel_Label")["count"].sum()
    cancelled_per_hotel = hotel_counts[hotel_counts["Statut"]=="Annulée"].set_index("Hotel_Label")["count"]
    cancel_rate = (cancelled_per_hotel / total_per_hotel * 100).round(1)

    # Trier les hôtels par taux d'annulation décroissant
    hotels_sorted = cancel_rate.sort_values(ascending=False).index
    hotel_counts["Hotel_Label"] = pd.Categorical(hotel_counts["Hotel_Label"], categories=hotels_sorted, ordered=True)

    # Tracé
    fig, ax = create_figure()
    ax = sns.barplot(
        data=hotel_counts,
        x="Hotel_Label",
        y="count",
        hue="Statut",
        order=hotels_sorted,
        palette={"Maintenue": "#66c2a5", "Annulée": "#fc8d62"}
    )

    # Annoter le taux d'annulation au-dessus des barres "Annulée"
    for i, hotel in enumerate(hotels_sorted):
        if hotel in cancel_rate.index:
            ax.text(
                i,
                cancelled_per_hotel.get(hotel, 0) + max(total_per_hotel)*0.01,
                f"{cancel_rate[hotel]:.1f}%",
                ha='center', va='bottom', fontweight='bold', color='black'
            )

    plt.title("Nombre de réservations par hôtel (Maintenues vs Annulées) à Paris et Essonne (avec ville)")
    plt.xlabel("Hôtel")
    plt.ylabel("Nombre de réservations")
    plt.xticks(rotation=80)
    plt.legend(title="Statut")

    return fig

#@st.cache_resource
#def plot_repartition_hotels_by_dpt_by_stars(df):

    df_hotel = df.copy()
    df_hotel["Statut"] = df_hotel["is_cancelled"].map({True: "Annulée", False: "Maintenue"})

    # Créer une colonne combinée pour la légende
    df_hotel["Hotel_Label"] = (
        df_hotel["hotCode"] + " | Dept " + 
        df_hotel["CodePostal"].astype(str).str[:2] + " | " +
        df_hotel["NbEtoiles"].astype(str) + "★"
    )

    # Somme des réservations par hôtel et statut
    hotel_counts = df_hotel.groupby(["Hotel_Label", "Statut"])["Id"].count().reset_index(name="count")

    # Calcul du taux d'annulation pour trier
    total_per_hotel = hotel_counts.groupby("Hotel_Label")["count"].sum()
    cancelled_per_hotel = hotel_counts[hotel_counts["Statut"]=="Annulée"].set_index("Hotel_Label")["count"]
    cancel_rate = (cancelled_per_hotel / total_per_hotel * 100).round(1)

    # Trier les hôtels par taux d'annulation décroissant
    hotels_sorted = cancel_rate.sort_values(ascending=False).index
    hotel_counts["Hotel_Label"] = pd.Categorical(hotel_counts["Hotel_Label"], categories=hotels_sorted, ordered=True)

    fig, ax = create_figure()
    ax = sns.barplot(
        data=hotel_counts,
        x="Hotel_Label",
        y="count",
        hue="Statut",
        palette={"Maintenue": "#66c2a5", "Annulée": "#fc8d62"}
    )

    # Ajouter le taux d'annulation au-dessus des barres annulées
    for i, hotel in enumerate(hotels_sorted):
        if hotel in cancel_rate.index:
            ax.text(
                i, 
                cancelled_per_hotel.get(hotel, 0) + max(total_per_hotel)*0.01, 
                f"{cancel_rate[hotel]:.1f}%", 
                ha='center', va='bottom', fontweight='bold', color='black'
            )

    plt.title("Nombre de réservations par hôtel (Maintenues vs Annulées) avec info département et étoiles")
    plt.xlabel("Hôtel")
    plt.ylabel("Nombre de réservations")
    plt.xticks(rotation=80)
    plt.legend(title="Statut")
    return fig

@st.cache_resource
def plot_repartition_hotels_by_dpt_by_stars(_df, exclude_depts=None):
    df_hotel = _df
    #df_hotel = df.copy()
    print("CALCUL EN COURS")
    
    # Extraire le département (2 premiers chiffres du code postal)
    df_hotel["Departement"] = df_hotel["CodePostal"].astype(str).str[:2]
    
    # Filtrer les départements à exclure
    if exclude_depts is not None and len(exclude_depts) > 0:
        # Convertir en string pour éviter les problèmes de type
        exclude_depts = [str(dept) for dept in exclude_depts]
        df_hotel = df_hotel[~df_hotel["Departement"].isin(exclude_depts)]
    
    df_hotel["Statut"] = df_hotel["is_cancelled"].map({True: "Annulée", False: "Maintenue"})

    # Créer une colonne combinée pour la légende
    df_hotel["Hotel_Label"] = (
        df_hotel["hotCode"] + " | Dept " + 
        df_hotel["Departement"] + " | " +
        df_hotel["NbEtoiles"].astype(str) + "★"
    )

    # Somme des réservations par hôtel et statut
    hotel_counts = df_hotel.groupby(["Hotel_Label", "Statut"])["Id"].count().reset_index(name="count")

    # Calcul du taux d'annulation pour trier
    total_per_hotel = hotel_counts.groupby("Hotel_Label")["count"].sum()
    cancelled_per_hotel = hotel_counts[hotel_counts["Statut"]=="Annulée"].set_index("Hotel_Label")["count"]
    cancel_rate = (cancelled_per_hotel / total_per_hotel * 100).round(1)

    # Trier les hôtels par taux d'annulation décroissant
    hotels_sorted = cancel_rate.sort_values(ascending=False).index
    hotel_counts["Hotel_Label"] = pd.Categorical(hotel_counts["Hotel_Label"], categories=hotels_sorted, ordered=True)

    fig, ax = create_figure()
    ax = sns.barplot(
        data=hotel_counts,
        x="Hotel_Label",
        y="count",
        hue="Statut",
        palette={"Maintenue": "#66c2a5", "Annulée": "#fc8d62"}
    )

    # Ajouter le taux d'annulation au-dessus des barres annulées
    for i, hotel in enumerate(hotels_sorted):
        if hotel in cancel_rate.index:
            ax.text(
                i, 
                cancelled_per_hotel.get(hotel, 0) + max(total_per_hotel)*0.01, 
                f"{cancel_rate[hotel]:.1f}%", 
                ha='center', va='bottom', fontweight='bold', color='black'
            )

    plt.title("Nombre de réservations par hôtel (Maintenues vs Annulées) hors IDF")
    plt.xlabel("Hôtel")
    plt.ylabel("Nombre de réservations")
    plt.xticks(rotation=80)
    plt.legend(title="Statut")
    return fig

@st.cache_resource
def plot_hotels_by_stars(_df):
    df = _df
    print("CALCUL EN COURS")
    # Compter le nombre d'hôtels uniques par nombre d'étoiles
    hotels_by_stars = df.groupby('NbEtoiles')['hotCode'].nunique().reset_index()
    hotels_by_stars.columns = ['NbEtoiles', 'Nombre_Hotels']
    
    # Trier par nombre d'étoiles
    hotels_by_stars = hotels_by_stars.sort_values('NbEtoiles')
    
    # Créer le graphique
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars = ax.bar(
        hotels_by_stars['NbEtoiles'], 
        hotels_by_stars['Nombre_Hotels'],
        color='#4a90e2',
        edgecolor='black',
        alpha=0.7
    )
    
    # Ajouter les valeurs au-dessus des barres
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width()/2., 
            height,
            f'{int(height)}',
            ha='center', 
            va='bottom',
            fontweight='bold'
        )
    
    plt.title("Nombre d'hôtels par nombre d'étoiles", fontsize=14, fontweight='bold')
    plt.xlabel("Nombre d'étoiles", fontsize=12)
    plt.ylabel("Nombre d'hôtels", fontsize=12)
    plt.xticks(hotels_by_stars['NbEtoiles'])
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    
    return fig

@st.cache_resource
def plot_negative_lead_time_seaborn(_df):
    df = _df
    print("CALCUL EN COURS")
    # Filtrer et catégoriser
    df_negative = df[df['lead_time'] < 0].copy()
    df_negative['lead_time_abs'] = df_negative['lead_time'].abs()
    
    def categorize_lead_time(days):
        if days == 1:
            return '1 jour'
        elif days == 2:
            return '2 jours'
        elif days == 3:
            return '3 jours'
        else:
            return '3+ jours'
    
    df_negative['Catégorie'] = df_negative['lead_time_abs'].apply(categorize_lead_time)
    
    # Ordre
    order = ['1 jour', '2 jours', '3 jours', '3+ jours']
    
    # Graphique
    fig, ax = plt.subplots(figsize=(10, 6))
    
    sns.countplot(
        data=df_negative,
        x='Catégorie',
        order=order,
        palette='Reds_r',
        ax=ax
    )
    
    # Ajouter les valeurs
    for container in ax.containers:
        ax.bar_label(container, fontweight='bold')
    
    plt.title("Réservations avec lead_time négatif", fontsize=14, fontweight='bold')
    plt.xlabel("Nombre de jours (en valeur absolue)", fontsize=12)
    plt.ylabel("Nombre de réservations", fontsize=12)
    
    return fig

@st.cache_resource
def plot_no_show(_df):
    df_copy = _df
    #df_copy = df.copy()
    print("CALCUL EN COURS")

    # Construire les labels
    def build_label(row):
        dept = row["CodePostal"][:2]
        if dept == "75":  # Paris
            arr = row["CodePostal"][-2:]  # arrondissement
            return f"{row['hotCode']} | Paris {arr}e | {row['NbEtoiles']}★"
        else:
            return f"{row['hotCode']} | Dept {dept} | {row['NbEtoiles']}★"

    # Créer un DataFrame par hôtel avec stats
    hotel_stats = df_copy.groupby("hotCode").agg(
        total_reservations=("Id", "count"),
        no_show_count=("no_show", "sum")
    ).reset_index()

    # Ajouter labels
    hotel_stats = hotel_stats.merge(df_copy[["hotCode", "CodePostal", "NbEtoiles"]].drop_duplicates(), on="hotCode")
    hotel_stats["label"] = hotel_stats.apply(build_label, axis=1)

    # Calcul du taux de no_show
    hotel_stats["no_show_rate"] = (hotel_stats["no_show_count"] / hotel_stats["total_reservations"] * 100).round(1)

    # Trier par taux de no_show décroissant
    hotel_stats = hotel_stats.sort_values("no_show_rate", ascending=False)

    # Tracé
    fig, ax = create_figure()
    ax = sns.barplot(
        data=hotel_stats,
        x="label",
        y="no_show_rate",
        palette="OrRd"
    )

    # Annoter le taux au-dessus des barres
    for i, rate in enumerate(hotel_stats["no_show_rate"]):
        ax.text(i, rate + 0.5, f"{rate}%", ha='center', va='bottom', fontweight='bold')

    plt.title("Taux de No Show par hôtel")
    plt.xlabel("Hôtel (Trigramme | Département | Nb étoiles / arrondissement)")
    plt.ylabel("Taux de No Show (%)")
    plt.xticks(rotation=80)
    plt.ylim(0, hotel_stats["no_show_rate"].max() + 5)
    return fig

@st.cache_resource
def plot_price_ratio_by_hotels(_df,target_hotcode = "0DX" ):   
    df = _df   
    room_type = "DOUBLE"
    print("CALCUL EN COURS")

    # Filtrage des données

    df_cancel = df[
        (df["hotCode"] == target_hotcode) &
        (df["RoomTypesAgr"].str.contains(room_type, case=False, na=False)) &
        (df["is_cancelled"] == True)
    ].copy()

    # Vérifier que 'Date' est bien au format datetime
    df_cancel["Date"] = pd.to_datetime(df_cancel["Date"], errors="coerce")

    # Supprimer les valeurs aberrantes
    df_cancel = df_cancel[df_cancel["price_ratio"].between(0.1, 5)]

    # Créer une colonne Mois-année
    df_cancel["Mois"] = df_cancel["Date"].dt.to_period("M").astype(str)

    # Trier chronologiquement les mois
    df_cancel["Mois"] = pd.Categorical(
        df_cancel["Mois"],
        categories=sorted(df_cancel["Mois"].unique()),
        ordered=True
    )

    print(f"{len(df_cancel)} réservations annulées pour {room_type} — Hôtel {target_hotcode}")


    # graphique
    fig, ax = create_figure()
    sns.boxplot(
        data=df_cancel,
        x="Mois",
        y="price_ratio",
        color="#fc8d62",
        showmeans=True,
        meanprops={"marker": "o", "markerfacecolor": "white", "markeredgecolor": "black"}
    )

    plt.title(f"Hôtel {target_hotcode} — Chambres {room_type}\nDistribution du Price Ratio au moment de l’annulation")
    plt.xlabel("Mois de réservation (Date d'annulation)")
    plt.ylabel("Price Ratio (prix / prix median des concurrents)")
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', linestyle="--", alpha=0.5)
    return fig

@st.cache_resource
def plot_ratiocombined_by_hotels(_df, target_hotcode, room_type="DOUBLE"):
    df = _df
    #  Trace l'évolution mensuelle du ratio de prix, du taux de disponibilité 
    # et du taux d'annulation pour un hôtel donné.
    print("CALCUL EN COURS")

    # Filtrage des données (toutes les réservations)
    df_filtered = df[
        (df["hotCode"] == target_hotcode) &
        (df["RoomTypesAgr"].str.contains(room_type, case=False, na=False))
    ].copy()
    
    df_filtered = df_filtered.dropna(subset=["Date", "Price", "CompPrixMedian", "available_rate"])
    df_filtered["Date"] = pd.to_datetime(df_filtered["Date"], errors="coerce")
    df_filtered["Mois"] = df_filtered["Date"].dt.to_period("M").astype(str)
    
    # Agrégation mensuelle
    df_monthly = (
        df_filtered
        .groupby("Mois")
        .agg(
            median_price=("Price", "median"),
            median_market=("CompPrixMedian", "median"),
            available_rate_mean=("available_rate", "mean"),
            cancellation_count=("is_cancelled", "sum"),
            total_count=("Id", "count")
        )
        .reset_index()
    )
    
    # Calcul du ratio Price / CompPrixMedian
    df_monthly["Price_to_MarketRatio"] = df_monthly["median_price"] / df_monthly["median_market"]
    
    # Calcul du taux d'annulation
    df_monthly["cancellation_rate"] = df_monthly["cancellation_count"] / df_monthly["total_count"]
    
    # Trier les mois chronologiquement
    df_monthly["Mois"] = pd.Categorical(
        df_monthly["Mois"],
        categories=sorted(df_monthly["Mois"].unique()),
        ordered=True
    )
    df_monthly = df_monthly.sort_values("Mois")
    
    # Tracé avec un seul axe
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Courbe 1 : Price Ratio (échelle différente, on va la normaliser visuellement)
    ax_ratio = ax #ax.twinx()  # Axe pour le ratio (à droite, invisible)
    line1 = ax_ratio.plot(
        df_monthly["Mois"].astype(str),
        df_monthly["Price_to_MarketRatio"],
        marker="o",
        color="#fc8d62",
        linewidth=2.5,
        label="Ratio Prix"
    )
    ax_ratio.set_ylabel("Ratio Prix", color="#fc8d62")
    ax_ratio.tick_params(axis="y", labelcolor="#fc8d62")
    ax_ratio.axhline(1.0, color="gray", linestyle="--", alpha=0.7)
    
    # Courbe 2 : Taux de disponibilité (axe gauche)
    line2 = ax.plot(
        df_monthly["Mois"].astype(str),
        df_monthly["available_rate_mean"],
        marker="s",
        color="#66c2a5",
        linewidth=2.5,
        label="Taux de disponibilité marché"
    )
    
    # Courbe 3 : Taux d'annulation (axe gauche, même échelle)
    line3 = ax.plot(
        df_monthly["Mois"].astype(str),
        df_monthly["cancellation_rate"],
        marker="^",
        color="#e41a1c",
        linewidth=2.5,
        label="Taux d'annulation"
    )
    
    # Configuration de l'axe principal (gauche)
    ax.set_ylabel("Taux", fontsize=12, fontweight="bold",color="black")
    ax.set_xlabel("Mois", fontsize=12, fontweight="bold",color="black")
    ax.set_ylim(0, 1.5)  # Les taux vont de 0 à 1
    ax.tick_params(axis="y")
    
    # Titre et légende
    plt.title(
        f"Hôtel {target_hotcode} — Évolution mensuelle\nRatio de prix, Taux de disponibilité et Taux d'annulation",
        fontsize=14,
        fontweight="bold"
    )
    
    # Légende combinée avec cadre
    lines = line1 + line2 + line3
    labels = [l.get_label() for l in lines]
    ax.legend(
        lines, 
        labels, 
        loc='upper left',
        frameon=True,
        fancybox=True,
        shadow=True,
        fontsize=10
    )
    
    # Rotation des étiquettes de l'axe x
    plt.xticks(rotation=45, ha='right')
    plt.yticks(color="black")
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()
    
    return fig


    """
    Analyse la corrélation de Pearson entre le ratio de prix, 
    le taux de disponibilité et le taux d'annulation.
    
    Parameters:
    -----------
    df : DataFrame
        Le DataFrame contenant les données
    target_hotcode : str
        Le code de l'hôtel à analyser
    room_type : str
        Le type de chambre (par défaut "DOUBLE")
    """
    
    # Filtrage des données
    df_filtered = df[
        (df["hotCode"] == target_hotcode) &
        (df["RoomTypesAgr"].str.contains(room_type, case=False, na=False))
    ].copy()
    
    df_filtered = df_filtered.dropna(subset=["Date", "Price", "CompPrixMedian", "available_rate"])
    df_filtered["Date"] = pd.to_datetime(df_filtered["Date"], errors="coerce")
    df_filtered["Mois"] = df_filtered["Date"].dt.to_period("M").astype(str)
    
    # Agrégation mensuelle
    df_monthly = (
        df_filtered
        .groupby("Mois")
        .agg(
            median_price=("Price", "median"),
            median_market=("CompPrixMedian", "median"),
            available_rate_mean=("available_rate", "mean"),
            cancellation_count=("is_cancelled", "sum"),
            total_count=("Id", "count")
        )
        .reset_index()
    )
    
    # Calculs
    df_monthly["Price_to_MarketRatio"] = df_monthly["median_price"] / df_monthly["median_market"]
    df_monthly["cancellation_rate"] = df_monthly["cancellation_count"] / df_monthly["total_count"]
    
    # Calcul des corrélations de Pearson
    corr_price_cancel, p_value_price = pearsonr(
        df_monthly['Price_to_MarketRatio'], 
        df_monthly['cancellation_rate']
    )
    
    corr_avail_cancel, p_value_avail = pearsonr(
        df_monthly['available_rate_mean'], 
        df_monthly['cancellation_rate']
    )
    
    # Affichage dans Streamlit
    st.subheader("Analyse de corrélation de Pearson")
    
    # Métriques en colonnes
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(
            label="Ratio Prix vs Taux d'annulation",
            value=f"{corr_price_cancel:.3f}",
            delta=f"p-value: {p_value_price:.4f}"
        )
        
        # Interprétation
        if abs(corr_price_cancel) > 0.7:
            strength = "forte"
        elif abs(corr_price_cancel) > 0.3:
            strength = "modérée"
        else:
            strength = "faible"
        
        direction = "positive" if corr_price_cancel > 0 else "négative"
        significance = "Significative" if p_value_price < 0.05 else "Non significative"
        
        st.info(f"Corrélation **{strength}** et **{direction}**\n\n{significance} (α=0.05)")
    
    with col2:
        st.metric(
            label="Disponibilité vs Taux d'annulation",
            value=f"{corr_avail_cancel:.3f}",
            delta=f"p-value: {p_value_avail:.4f}"
        )
        
        # Interprétation
        if abs(corr_avail_cancel) > 0.7:
            strength = "forte"
        elif abs(corr_avail_cancel) > 0.3:
            strength = "modérée"
        else:
            strength = "faible"
        
        direction = "positive" if corr_avail_cancel > 0 else "négative"
        significance = "Significative" if p_value_avail < 0.05 else "Non significative"
        
        st.info(f"Corrélation **{strength}** et **{direction}**\n\n{significance} (α=0.05)")
    
    # Matrice de corrélation
    st.subheader("Matrice de corrélation")
    correlation_matrix = df_monthly[['Price_to_MarketRatio', 'available_rate_mean', 'cancellation_rate']].corr()
    
    # Renommer les colonnes pour l'affichage
    correlation_matrix.columns = ['Ratio Prix', 'Taux Dispo.', 'Taux Annulation']
    correlation_matrix.index = ['Ratio Prix', 'Taux Dispo.', 'Taux Annulation']
    
    fig_heatmap, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(
        correlation_matrix, 
        annot=True,
        fmt='.3f',
        cmap='coolwarm',
        center=0,
        vmin=-1, 
        vmax=1,
        square=True,
        linewidths=2,
        cbar_kws={"shrink": 0.8},
        ax=ax
    )
    plt.title('Matrice de corrélation de Pearson', fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    st.pyplot(fig_heatmap)
    
    # Scatter plots avec ligne de régression
    st.subheader("Visualisation des corrélations")
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Plot 1 : Price Ratio vs Taux d'annulation
    axes[0].scatter(
        df_monthly['Price_to_MarketRatio'], 
        df_monthly['cancellation_rate'], 
        color='#fc8d62', 
        s=100, 
        alpha=0.7,
        edgecolors='black',
        linewidth=1
    )
    axes[0].set_xlabel('Ratio Prix / Médiane concurrents', fontweight='bold', fontsize=11)
    axes[0].set_ylabel('Taux d\'annulation', fontweight='bold', fontsize=11)
    axes[0].set_title(
        f'Corrélation de Pearson: {corr_price_cancel:.3f}\n(p-value: {p_value_price:.4f})', 
        fontweight='bold',
        fontsize=12
    )
    
    # Ligne de régression
    z = np.polyfit(df_monthly['Price_to_MarketRatio'], df_monthly['cancellation_rate'], 1)
    p = np.poly1d(z)
    axes[0].plot(
        df_monthly['Price_to_MarketRatio'], 
        p(df_monthly['Price_to_MarketRatio']), 
        "r--", 
        alpha=0.8, 
        linewidth=2,
        label=f'y = {z[0]:.3f}x + {z[1]:.3f}'
    )
    axes[0].legend(loc='best')
    axes[0].grid(alpha=0.3, linestyle='--')
    
    # Plot 2 : Available Rate vs Taux d'annulation
    axes[1].scatter(
        df_monthly['available_rate_mean'], 
        df_monthly['cancellation_rate'], 
        color='#66c2a5', 
        s=100, 
        alpha=0.7,
        edgecolors='black',
        linewidth=1
    )
    axes[1].set_xlabel('Taux de disponibilité moyen', fontweight='bold', fontsize=11)
    axes[1].set_ylabel('Taux d\'annulation', fontweight='bold', fontsize=11)
    axes[1].set_title(
        f'Corrélation de Pearson: {corr_avail_cancel:.3f}\n(p-value: {p_value_avail:.4f})', 
        fontweight='bold',
        fontsize=12
    )
    
    # Ligne de régression
    z2 = np.polyfit(df_monthly['available_rate_mean'], df_monthly['cancellation_rate'], 1)
    p2 = np.poly1d(z2)
    axes[1].plot(
        df_monthly['available_rate_mean'], 
        p2(df_monthly['available_rate_mean']), 
        "r--", 
        alpha=0.8, 
        linewidth=2,
        label=f'y = {z2[0]:.3f}x + {z2[1]:.3f}'
    )
    axes[1].legend(loc='best')
    axes[1].grid(alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Explication
    with st.expander("Comment interpréter ces résultats ?"):
        st.markdown("""
        **Coefficient de corrélation de Pearson (r) :**
        - **r proche de 1** : forte corrélation positive (quand l'une augmente, l'autre augmente)
        - **r proche de -1** : forte corrélation négative (quand l'une augmente, l'autre diminue)
        - **r proche de 0** : pas de corrélation linéaire
        
        **Force de la corrélation :**
        - |r| > 0.7 : corrélation forte
        - 0.3 < |r| < 0.7 : corrélation modérée
        - |r| < 0.3 : corrélation faible
        
        **P-value :**
        - **p < 0.05** : la corrélation est statistiquement significative (on peut avoir confiance dans le résultat)
        - **p ≥ 0.05** : la corrélation n'est pas statistiquement significative (pourrait être due au hasard)
        """)
    
    return df_monthly, corr_price_cancel, corr_avail_cancel

@st.cache_resource
def plot_cancel_rate_by_roomtype(_df):
    df = _df
    # Trace le taux d'annulation par type de chambre agrégée
    # Nettoyage des données
    df_room = df.dropna(subset=["RoomTypesAgr"]).copy()

    # Regroupement des catégories "AUTRES" et "N"
    df_room["RoomTypesAgr"] = df_room["RoomTypesAgr"].replace({"N": "AUTRES"})

    # Calcul du volume et du taux d’annulation
    room_stats = (
        df_room.groupby("RoomTypesAgr")
        .agg(
            total_resa=("Id", "count"),
            cancel_rate=("is_cancelled", "mean")
        )
        .sort_values("total_resa", ascending=False)
    )
    room_stats["cancel_rate"] *= 100  # en pourcentage

    # --- Tracé ---
    fig, ax1 = create_figure()

    # Couleur des barres (différente du vert précédent)
    bar_color = "#4C72B0"  # bleu doux pour le volume total
    line_color = "#E15759"  # rouge orangé pour le taux d’annulation

    # Barres : volume de réservations
    sns.barplot(
        x=room_stats.index,
        y=room_stats["total_resa"],
        color=bar_color,
        ax=ax1,
        label="Nombre total de réservations"
    )
    ax1.set_ylabel("Nombre total de réservations", color=bar_color)
    ax1.tick_params(axis="y", labelcolor=bar_color)

    # Axe secondaire : taux d’annulation
    ax2 = ax1.twinx()
    sns.lineplot(
        x=room_stats.index,
        y=room_stats["cancel_rate"],
        color=line_color,
        marker="o",
        linewidth=2.5,
        ax=ax2,
        label="Taux d'annulation (%)"
    )
    ax2.set_ylabel("Taux d'annulation (%)", color=line_color)
    ax2.tick_params(axis="y", labelcolor=line_color)

    # Annotation du taux d’annulation
    for i, (x, y) in enumerate(zip(room_stats.index, room_stats["cancel_rate"])):
        ax2.text(i, y + 0.5, f"{y:.1f}%", ha='center', va='bottom', color=line_color, fontweight="bold")

    # Titre et style général
    plt.title("Volume de réservations et taux d'annulation par type de chambre")
    plt.xlabel("Type de chambre")
    plt.xticks(rotation=45, ha="right")
    plt.legend()

    return fig

@st.cache_resource
def plot_correlation_with_target(_df, target_col='is_cancelled'):
    """
    Crée un barplot des corrélations entre toutes les variables numériques et la variable cible.
    """
    df = _df
    
    # Sélectionner uniquement les colonnes numériques
    numeric_df = df.select_dtypes(include=['int64', 'float64', 'bool'])
    
    # Calculer les corrélations avec la variable cible
    if target_col in numeric_df.columns:
        correlations = numeric_df.corr()[target_col].drop(target_col).sort_values(ascending=False)
        
        # Créer la figure
        fig, ax = plt.subplots(figsize=(10, max(8, len(correlations) * 0.3)))
        
        # Couleurs selon le signe de la corrélation
        colors = ['#e74c3c' if x < 0 else '#2ecc71' for x in correlations.values]
        
        # Barplot horizontal
        ax.barh(range(len(correlations)), correlations.values, color=colors, alpha=0.8)
        ax.set_yticks(range(len(correlations)))
        ax.set_yticklabels(correlations.index)
        ax.set_xlabel('Corrélation avec is_cancelled', fontweight='bold')
        ax.set_title('Corrélations des variables avec is_cancelled', fontsize=14, fontweight='bold')
        ax.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
        ax.grid(axis='x', alpha=0.3)
        
        # Ajouter les valeurs sur les barres
        for i, v in enumerate(correlations.values):
            ax.text(v, i, f' {v:.3f}', va='center', fontsize=9)
        
        plt.tight_layout()
        return fig
    else:
        return None

@st.cache_resource
def plot_correlation_heatmap_target(_df, target_col='is_cancelled'):
    """
    Crée une heatmap verticale des corrélations avec la variable cible.
    """
    df = _df
    
    # Sélectionner uniquement les colonnes numériques
    numeric_df = df.select_dtypes(include=['int64', 'float64', 'bool'])
    
    if target_col in numeric_df.columns:
        # Calculer les corrélations
        correlations = numeric_df.corr()[target_col].drop(target_col).sort_values(ascending=False)
        
        # Créer un DataFrame pour la heatmap
        corr_df = pd.DataFrame({
            'Corrélation': correlations.values
        }, index=correlations.index)
        
        # Créer la figure
        fig, ax = plt.subplots(figsize=(4, max(8, len(correlations) * 0.3)))
        
        # Heatmap
        sns.heatmap(
            corr_df,
            annot=True,
            fmt='.3f',
            cmap='RdYlGn',
            center=0,
            cbar_kws={"shrink": 0.8, "label": "Corrélation"},
            linewidths=1,
            linecolor='white',
            ax=ax
        )
        
        ax.set_title(f'Corrélations avec {target_col}', fontsize=14, fontweight='bold')
        ax.set_xlabel('')
        plt.tight_layout()
        return fig
    else:
        return None

@st.cache_resource
def plot_correlation_heatmap_target_horizontal(_df, target_col='is_cancelled'):
    """
    Crée une heatmap HORIZONTALE des corrélations avec la variable cible.
    """
    df = _df
    
    # Sélectionner uniquement les colonnes numériques
    numeric_df = df.select_dtypes(include=['int64', 'float64', 'bool'])
    
    if target_col in numeric_df.columns:
        # Calculer les corrélations
        correlations = numeric_df.corr()[target_col].drop(target_col).sort_values(ascending=False)
        
        # Créer un DataFrame pour la heatmap (TRANSPOSÉ pour l'horizontal)
        corr_df = pd.DataFrame({
            correlations.index[i]: [correlations.values[i]] 
            for i in range(len(correlations))
        }, index=['Corrélation'])
        
        # Créer la figure (largeur > hauteur pour l'horizontal)
        fig, ax = plt.subplots(figsize=(max(12, len(correlations) * 0.5), 3))
        
        # Heatmap
        sns.heatmap(
            corr_df,
            annot=True,
            fmt='.3f',
            cmap='RdYlGn',
            center=0,
            cbar=False,
            cbar_kws={"shrink": 0.5, "label": "Corrélation", "orientation": "horizontal"},
            linewidths=1,
            linecolor='white',
            ax=ax,
            annot_kws={"fontsize": 7}
        )
        
        #ax.set_title(f'Corrélations avec {target_col}', fontsize=14, fontweight='bold', pad=20)
        ax.set_ylabel('')
        plt.xticks(rotation=45, ha='right')
        return fig
    else:
        return None

@st.cache_resource
def plot_correlation_with_target_advanced(_df, target_col='is_cancelled', threshold=0.1):
    """
    Crée un barplot des corrélations avec indication de la significativité.
    
    Args:
        _df: DataFrame
        target_col: Variable cible
        threshold: Seuil minimal de corrélation à afficher
    """
    df = _df
    
    # Sélectionner uniquement les colonnes numériques
    numeric_df = df.select_dtypes(include=['int64', 'float64', 'bool'])
    
    if target_col in numeric_df.columns:
        # Calculer les corrélations
        correlations = numeric_df.corr()[target_col].drop(target_col)
        
        # Filtrer par seuil absolu
        correlations = correlations[abs(correlations) >= threshold].sort_values(ascending=True)
        
        if len(correlations) == 0:
            return None
        
        # Créer la figure
        fig, ax = plt.subplots(figsize=(12, max(6, len(correlations) * 0.4)))
        
        # Définir les couleurs selon l'intensité
        def get_color(corr):
            if abs(corr) >= 0.5:
                return '#e74c3c' if corr < 0 else '#27ae60'  # Fort
            elif abs(corr) >= 0.3:
                return '#e67e22' if corr < 0 else '#3498db'  # Moyen
            else:
                return '#95a5a6' if corr < 0 else '#bdc3c7'  # Faible
        
        colors = [get_color(x) for x in correlations.values]
        
        # Barplot horizontal
        bars = ax.barh(range(len(correlations)), correlations.values, color=colors, alpha=0.8)
        ax.set_yticks(range(len(correlations)))
        ax.set_yticklabels(correlations.index, fontsize=10)
        ax.set_xlabel('Coefficient de corrélation', fontweight='bold', fontsize=12)
        ax.set_title(f'Corrélations avec {target_col} (seuil ≥ {threshold})', 
                     fontsize=14, fontweight='bold', pad=20)
        ax.axvline(x=0, color='black', linestyle='-', linewidth=1)
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        
        # Ajouter les valeurs sur les barres
        for i, (v, bar) in enumerate(zip(correlations.values, bars)):
            # Position du texte
            x_pos = v + (0.01 if v > 0 else -0.01)
            ha = 'left' if v > 0 else 'right'
            
            ax.text(x_pos, i, f'{v:.3f}', va='center', ha=ha, fontsize=9, fontweight='bold')
        
        # Légende
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='#27ae60', alpha=0.8, label='Corrélation positive forte (≥ 0.5)'),
            Patch(facecolor='#3498db', alpha=0.8, label='Corrélation positive moyenne (0.3-0.5)'),
            Patch(facecolor='#bdc3c7', alpha=0.8, label='Corrélation positive faible (< 0.3)'),
            Patch(facecolor='#e74c3c', alpha=0.8, label='Corrélation négative forte (≤ -0.5)'),
            Patch(facecolor='#e67e22', alpha=0.8, label='Corrélation négative moyenne (-0.5 à -0.3)'),
            Patch(facecolor='#95a5a6', alpha=0.8, label='Corrélation négative faible (> -0.3)')
        ]
        ax.legend(handles=legend_elements, loc='lower right', fontsize=8)
        
        plt.tight_layout()
        return fig
    else:
        return None

@st.cache_resource
def plot_duration(_df):
    df = _df
    # Préparer les données
    maintained = df[df['is_cancelled'] == 0]['Duration']
    cancelled = df[df['is_cancelled'] == 1]['Duration']

    # Définir les bins
    max_duration = min(df['Duration'].max(), 30)
    bins = np.arange(1, max_duration + 2, 1)

    # Calculer les histogrammes
    counts_maintained, edges = np.histogram(maintained, bins=bins)
    counts_cancelled, edges_c = np.histogram(cancelled, bins=bins)

    # Positions des barres
    x = edges[:-1]
    width = 0.4

    # Créer le graphique
    fig, ax = create_figure()

    bar1 = ax.bar(x - width/2, counts_maintained, width=width, color='#66c2a5', 
                label='Réservations maintenues', edgecolor='black', alpha=0.8)
    bar2 = ax.bar(x + width/2, counts_cancelled, width=width, color='#fc8d62', 
                label='Réservations annulées', edgecolor='black', alpha=0.8)

    # Ajouter le taux d'annulation au-dessus des barres
    for i, dur in enumerate(x):
        total = counts_maintained[i] + counts_cancelled[i]
        if total > 0:
            taux_annulation = (counts_cancelled[i] / total) * 100
            # Position au milieu des deux barres, au-dessus de la plus haute
            y_pos = max(counts_maintained[i], counts_cancelled[i])
            ax.text(dur, y_pos, f'{taux_annulation:.1f}%', 
                    ha='center', va='bottom', fontsize=8, fontweight='bold')

    ax.set_xlabel('Durée du séjour (nombre de nuitées)', fontsize=12)
    ax.set_ylabel('Nombre de réservations', fontsize=12)
    ax.set_title('Distribution des réservations par durée de séjour', fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(axis='y', alpha=0.3)
    ax.set_xticks(x)
    return fig

st.subheader("Répartition géographique des 22 hôtels")

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    fig = plot_repartition_hotels_by_dpt_by_stars(df, exclude_depts=['75','91'])
    st.pyplot(fig)

with viz_col2:   
    fig = plot_repartition_hotels_dept_75_91(df)
    st.pyplot(fig)


viz_col3, viz_col4 = st.columns(2)

with viz_col3:
    fig = plot_hotels_by_stars(df)
    st.pyplot(fig)

with viz_col4:
    # Extraire département
    df["departement"] = df["CodePostal"].str[:2]
    # Compter les hôtels uniques par département et nombre d’étoiles
    hotels_per_dep_star = (
        df.groupby(["departement", "NbEtoiles"])["hotCode"]
        .nunique()
        .reset_index(name="nb_hotels")
    )
    st.write(hotels_per_dep_star)

    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <li>22 hôtels présents dans le dataset dont 7 hors IDF, 13 à Paris et 2 en Essonne</li><br>
    <li>Les hôtels les plus représentés sont les étoiles avec 3 et 4 étoiles, un seul hôtel de 1 et 5 étoiles sont présents</li><br>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

st.subheader('Analyse du déséquilibre des classes')

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    fig = plot_reservation_status_distribution(df, col='is_cancelled')
    #fig = plot_repartion_hotels_by_dpt(df)
    st.pyplot(fig)  

with viz_col2:
    #st.markdown('Analyse')
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <br>
    <br>
    <li>La variable cible d'annulation est clairement déséquilibrée</li><br>
    <li>Le taux d'annulation est de 27,6%</li><br>
    <li>Des techniques de réquilibrages (SMOTE,...) devront être utilisées afin de ne pas introduire un biais dans le modèle</li><br>
    </div>
    """, unsafe_allow_html=True)


st.markdown("---")

st.subheader("Analyse du délai d'anticipation (lead_time)")

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    #st.subheader("Analyse du lead time")
    #st.write("blablabla")
    
    fig = plot_lead_time_cancellation_combined(df, col_lead="lead_time", col_cancel="is_cancelled")
    st.pyplot(fig) 
   

with viz_col2:
    #st.subheader("Analyse du lead time")
    
    #st.write("")

    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <br>
    <br>
    <li>Nous constatons qu'il existe une relation quasi-linéaire du délai de réservation sur le taux d'annulation. Cela semble très cohérent, les réservations lointianes sont plus incertaines</li><br>
    <li>Cela est confirmé par un test d'hypothèse statistique (Test de student) qui confirme la significativité de la variable lead time sur l'annulations</li><br>
    <li>L'analyse a montré qu'il existait des lead time négatifs que nous avons interprété comme des no shows</li><br>
    <li><b>Pré-processing proposé :</b> Les no-shows ne seront pas considérés comme des annulations. De plus, nous conserverons uniquement des lead time < 60 jours pour la modélisation</li>
    </div>
    """, unsafe_allow_html=True)

    
    #fig = plot_lead_time_cancellation_combined(df, col_lead="lead_time", col_cancel="is_cancelled")
    # st.pyplot(fig)
    # plt.close()


st.markdown("---")

st.subheader('Analyse des Lead time négatifs')

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    fig = plot_negative_lead_time_seaborn(df)
    st.pyplot(fig)

with viz_col2:
    fig = plot_no_show(df)
    st.pyplot(fig)

st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <br> Comme les lead time ont majoritairement un retard de 1 jour, une interprétation pourrait être des no_show avec l'hotelier qui annule le jour suivant l'arrivée prévue. Ces réservations ont été exclues de la modélisation.<br>
    </div>
    """, unsafe_allow_html=True)

st.subheader("Analyse des types et canaux de réservations")

viz_col1, viz_col2, viz_col3 = st.columns(3)

with viz_col1:
    channels = ["Flex", "Promo", "Indiv"]
    fig = plot_cancel_rate_by_channel(df, channels)
    st.pyplot(fig) 

with viz_col2:
    channels = ["Groupe","Indiv"]
    fig = plot_cancel_rate_by_channel(df, channels)
    st.pyplot(fig) 

with viz_col3:
    st.subheader('Analyse des types de réservation ')
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <br>
    <li>Flex correspondant à un tarif flexible est associé à un taux d'annulation plus important</li><br>
    <li>Les réservations groupées sont plus souvent annulées</li><br>
    </div>
    """, unsafe_allow_html=True)

viz_col1, viz_col2, viz_col3 = st.columns(3)

with viz_col1:
    channels  = ["Corpo","Dayuse","Loisir"]
    fig = plot_cancel_rate_by_channel(df, channels)
    st.pyplot(fig) 

with viz_col2:
    channels = ["Web","Direct","OTA","Corpo"]
    fig = plot_cancel_rate_by_channel(df, channels)
    st.pyplot(fig) 

with viz_col3:
    st.subheader('Analyse des canaux de réservation ')
    
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <br>
    <li>Les réservations associées aux Loisirs sont plus souvent annulées</li><br>
    <li>Les canaux de réservations OTA (Online Travel Agency) et Direct présentent des taux d'annulation supérieurs aux autres canaux</li><br>
    </div>
    """, unsafe_allow_html=True)


st.markdown("---")
st.subheader("Analyse de la durée de réservation")

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <br>
    <li>Les réservations sont pour la plupart inférieures à 7 jours avec une médiane à 2 jours.</li><br>
    <li><b>Pre-processing proposé :</b> nous filtrerons les valeurs extrêmes</li><br>
    </div>
    """, unsafe_allow_html=True)
with viz_col2:
    fig = plot_duration(df)
    st.pyplot(fig)


st.markdown("---")
st.subheader("Analyse du type de chambres")

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    #st.subheader("Analyse du lead time")
    #st.write("blablabla")
    
    fig = plot_cancel_rate_by_roomtype(df)
    st.pyplot(fig) 
   
with viz_col2:
    st.subheader("Analyse du Type de chambre")
    st.write("\n  \n ")
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    Le dataset initial contenait plus de 90 références différents plusieurs associées au même type de chambre, nous avons donc réaliser un tri pour améliorer la qualité des données.<br>

    Nous constatons deux informations principales :<br>
    - Les chambres doubles sont les plus vendues<br>
    - Les types lodges sont les plus annulées et correspondent à un hôtel 5 étoiles à Lège Cap Ferret(33)<br>
    </div>
    """, unsafe_allow_html=True)


st.markdown("---")



viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    st.subheader("Analyse du Délai d'annulation")
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <li>Le délai d'annulation médian varie de 5 à 18 jours</li><br>
    <li>Les hôtels deux étoiles présentent une médiane plus élevée ainsi qu'une plus grande variabilité</li><br>
    <li><b>Pré-processing proposé :</b> Ce délai médian autour de 20 jours maximum nous indique une cible de délai pour notre modélisation</li> <br>
    </div>
""", unsafe_allow_html=True)
with viz_col2:
    fig = plot_cancel_rate_by_stars(df, col_cancelled="is_cancelled")
    st.pyplot(fig)

st.markdown("---")
st.subheader("Analyse de la concurrence - Prix et disponibilité")

# Liste déroulante pour choisir le hotcode
target_hotcode = st.selectbox(
    "Sélectionnez un hôtel :",
    options=df['hotCode'].unique(),  # ou la colonne contenant les codes hôtels
    index=0  # Valeur par défaut (premier élément)
)


viz_col1 , viz_col2 = st.columns(2)

with viz_col1:
    fig = plot_price_ratio_by_hotels(df,target_hotcode = target_hotcode) #"0DX" )
    st.pyplot(fig)

with viz_col2 :
    st.subheader("Analyse des prix concurrents")
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <ul>
        <li>Prix de référence de la chambre double</li>
        <li>Calcul du ratio du prix de la chambre de référence par rapport au prix des concurrents</li>
        <li>Nous avons constaté une incohérence dans les données exportées car une réservation unique possède plusieurs valeurs du prix moyen des concurrents</li>
        <li><b>Pre-processing proposé :</b> nous calculons la médiane des prix moyens des concurrents</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)


viz_col1 , viz_col2 = st.columns(2)

with viz_col1:
    st.subheader("Analyse du taux d'occupation dans la zone alentour")
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    <ul>
        <li>Evolution temporelle du price_ratio, taux de disponibilité , et taux d'annulation</li>
        <li>Calcul du taux de disponibilité </li>
        <li>Nous avons constaté une incohérence dans les données exportées car une réservation unique possède plusieurs valeurs du prix moyen des concurrents</li>
        <li><b>Pre-processing proposé :</b> nous calculons la médiane des prix moyens des concurrents</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

with viz_col2 :
    fig = plot_ratiocombined_by_hotels(df, target_hotcode, room_type="DOUBLE")
    st.pyplot(fig)


st.header("Corrélations avec la Variable Cible")

# Option avec slider pour choisir le seuil
threshold = st.slider("Seuil minimal de corrélation", 0.0, 0.5, 0.1, 0.05)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Barplot des corrélations")
    fig1 = plot_correlation_with_target_advanced(df, 'is_cancelled', threshold=threshold)
    if fig1:
        st.pyplot(fig1)
    else:
        st.info("Aucune variable ne dépasse le seuil de corrélation défini")

with col2:
    st.subheader("Analyse des corrélations des variables avec l'annulation")
    st.markdown("""<div style='font-size:22px; line-height:1.6'>
    <ul>
        <li>Quelques variables sont corrélées positivement aux annulations : Lead time, Duration, Groupe et taux d'occupation</li>
        <br>
        <li>La variable Loisirs est corrélées négativement aux annulations </li>
        <br>
        <li>Le seuil de corrélation est assez faible 0.1 </li>
        <br>
    </ul>
    </div>
    """, unsafe_allow_html=True)

st.markdown("")

st.subheader("Heatmap verticale")
#fig2 = plot_correlation_heatmap_target(df, 'is_cancelled')
col2drop =['Id', 'hotCode','RateShopperID', 'CompPrixMin', 'CompPrixMax', 'CompPrixMedian','available_weightratio','Vendu','Dispo','cancellation_time']
df_filtered = df.drop(col2drop,axis=1)
fig2 = plot_correlation_heatmap_target_horizontal(df_filtered, target_col='is_cancelled')
if fig2:
    st.pyplot(fig2)
else:
    st.error("Variable 'is_cancelled' introuvable")

st.markdown("---")

# ========================================
# Section 4: Preparation des données pour la modélisation
# ========================================
st.header("Préparation et Featuring des données pour la modélisation")

st.markdown("""<div style='font-size:22px; line-height:1.6'>
    <ul>
       Données d'entrée avant le pipeline PreparationML : 1 542 912 lignes
    </div>
    """, unsafe_allow_html=True)

st.markdown("""<div style='font-size:22px; line-height:1.6'>
    <ul>
        <li> Filtrage des données sur colonnes marchés disponibles et par Nb Etoiles -> 1 378 410 lignes restantes </li>
        <li> Calcul des médianes des prix concurrents et taux d'occupation du marché de la zone et suppression des autres valeurs : 321435 lignes restantes</li>
        <li> Suppression des colonnes inutiles pour la modélisation (index, colonnes à la date d'annulation (fuite de données),...)</li>
        <li> Suppression des NaN (4%) des variables ['Price', 'CompPrixMedian_median', 'price_ratio_median']</li>
        <li> Filtrage des outliers (méthode IQR) -> 233284 lignes restantes</li>
        <li> Transformation des booléens en numériques (0/1) ['is_cancelled', 'is_WeekEndDay', 'is_DayOff', 'is_Holidays', 'is_event','Flex','Promo','Web','Direct','Corpo','Dayuse','Groupe','Indiv','Loisir','OTA']</li>
        <li> Filtre les réservations à maximum 60 jours de la date de réservation -> 198446 réservations restantes </li>
        <li> Suppression de la date d'arrivée</li>
        <li> Encodage des variables nominale ['RoomTypesAgr', 'dept'] -> <b>One Hot Encoder</b></li>
        <li> et Encodage des variables ordinales ['NbEtoiles', 'RoomCount'] -> <b>Label Encoder</b> </li>
        <li> Séparation <b>Train</b> (70% - 731 jours - 133665 lignes) / <b>Test</b> (30% - 314 jours - 64781 lignes) Date de séparation = 2024-03-06
        <li> <b>Standard Scaler</b> sur les variables ['CompPrixMedian_median', 'price_ratio_median', 'Pm', 'Price', 'NbHotel', 'Dispo', 'Vendu', 'OccupationRate', 'Duration', 'lead_time'] </li>
        <li> Featuring des dates Train (<b>133665 lignes</b>) : _month, day, dayofweek </li>
        <li> Featuring des dates Test (<b>64781 lignes</b>): _month, day, dayofweek </li>
        <li> Sauvegarde du Train et Test prêts pour la modélisation </li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

filename = ['Train_ExactFiltered_H22.parquet','Test_ExactFiltered_H22.parquet']
selected_file = st.selectbox("Sélectionnez le fichier parquet Train ou Test", filename)
df_train = load_data(selected_file)
st.write(df_train.head(10))

# Utilisez des expanders pour organiser les différents preprocessings
#with st.expander("1. Traitement des valeurs manquantes"):
#    st.markdown("""
#    **Décision** : [Méthode choisie]
#
#    **Justification** : [Votre justification]
#
#    **Impact** : [Résultats observés]
#    """)