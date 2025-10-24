"""
Page Exploration - Analyse exploratoire des données

Cette page présente l'analyse exploratoire avec visualisations,
statistiques descriptives et justification des preprocessings.
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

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
    page_title="Exploration des Données",
    page_icon="",
    layout="wide"
)

# Titre de la page
st.title("Exploration des Données")
st.markdown("---")

# Chargement automatique des données
# Remplacez "data_exploration.parquet" par le nom de votre fichier
try:
    df = load_data("data_exploration.parquet")
except:
    st.warning("Fichier 'data_exploration.parquet' non trouvé. Utilisation de données d'exemple.")
    # Créer un DataFrame d'exemple pour la démo
    df = pd.DataFrame({
        'colonne_1': range(100),
        'colonne_2': range(100, 200),
        'categorie': ['A', 'B', 'C'] * 33 + ['A']
    })

# ========================================
# Section 1: Volumétrie des données
# ========================================
st.header("Volumétrie des Données")

display_data_info(df)

with st.expander("Aperçu des données brutes"):
    st.dataframe(df.head(20), use_container_width=True)

st.markdown("---")

# ========================================
# Section 2: Analyse Descriptive
# ========================================
st.header("Analyse Descriptive")

# Tabs pour organiser les analyses
tab1, tab2, tab3 = st.tabs(["Statistiques", "Distributions", "Corrélations"])

with tab1:
    st.subheader("Statistiques Descriptives")

    # Afficher les statistiques descriptives
    st.dataframe(df.describe(), use_container_width=True)

    # Informations sur les valeurs manquantes
    st.subheader("Valeurs Manquantes")
    missing = df.isnull().sum()
    if missing.sum() > 0:
        missing_df = pd.DataFrame({
            'Colonne': missing.index,
            'Valeurs Manquantes': missing.values,
            'Pourcentage': (missing.values / len(df) * 100).round(2)
        }).query('`Valeurs Manquantes` > 0')
        st.dataframe(missing_df, use_container_width=True)
    else:
        st.success("Aucune valeur manquante détectée")

with tab2:
    st.subheader("Distributions des Variables")

    # Exemple de visualisation - À REMPLACER par vos propres fonctions
    # ============================================================
    # INTÉGRATION DE VOS FONCTIONS DE VISUALISATION ICI
    # ============================================================

    # Exemple 1: Histogramme
    # Remplacez ceci par votre propre fonction
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    if numeric_cols:
        selected_col = st.selectbox("Sélectionnez une variable numérique", numeric_cols)

        # Créer une figure avec 2 sous-graphiques (histogramme + boxplot)
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

        # Histogramme
        sns.histplot(data=df, x=selected_col, kde=True, ax=ax1)
        ax1.set_title(f"Distribution de {selected_col}")
        ax1.set_xlabel(selected_col)
        ax1.set_ylabel("Fréquence")

        # Boxplot
        sns.boxplot(data=df, x=selected_col, ax=ax2)
        ax2.set_title(f"Boxplot de {selected_col}")
        ax2.set_xlabel(selected_col)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    # Exemple 2: Box plots
    # Vous pouvez appeler vos fonctions comme ceci:
    # plot_distribution(df)  # Votre fonction personnalisée

with tab3:
    st.subheader("Matrice de Corrélations")

    # Exemple de matrice de corrélation
    numeric_df = df.select_dtypes(include=['int64', 'float64'])
    if len(numeric_df.columns) > 1:
        corr_matrix = numeric_df.corr()

        fig, ax = plt.subplots(figsize=(10, 8))
        sns.heatmap(
            corr_matrix,
            annot=True,
            fmt='.2f',
            cmap='RdBu_r',
            center=0,
            square=True,
            linewidths=1,
            cbar_kws={"shrink": 0.8},
            ax=ax
        )
        ax.set_title("Matrice de Corrélation", fontsize=14, fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()
    else:
        st.info("Pas assez de variables numériques pour calculer les corrélations")

st.markdown("---")

# ========================================
# Section 3: Visualisations Personnalisées
# ========================================
st.header("Visualisations Approfondies")

@st.cache_resource
def plot_reservation_status_distribution(df, col="is_cancelled"):
   # Trace la répartition des réservations annulées et maintenues.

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
def plot_lead_time_cancellation(df, col_lead="lead_time", col_cancel="is_cancelled"):
    # Trace un histogramme du nombre de réservations maintenues et annulées
    # selon des catégories de délai de réservation (lead_time), avec annotation
    # du taux d'annulation au-dessus des barres.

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
def plot_lead_time_cancellation_combined(df, col_lead="lead_time", col_cancel="is_cancelled"):
    """
    Trace un graphique combiné avec :
    - Axe gauche : volume des réservations (barres empilées ou groupées)
    - Axe droit : taux d'annulation (courbe)
    """
    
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
def plot_cancel_rate_by_channel(df, channels):
    #  Trace le volume de réservations maintenues et annulées par canal
    #  avec le taux d'annulation annoté.
    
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

#@st.cache_resource
# il y a une erreur dans la fonction suivante (à corriger)
def plot_repartion_hotels_by_dpt(_df):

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
def plot_repartition_hotels_dept_75_91(df):
    df_hotel = df.copy()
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
def plot_repartition_hotels_by_dpt_by_stars(df, exclude_depts=None):
    df_hotel = df.copy()
    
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
def plot_hotels_by_stars(df):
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
def plot_negative_lead_time_seaborn(df):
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
def plot_no_show(df):
    df_copy = df.copy()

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


st.subheader("Répartition géographique des 22 hôtels")
st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    Nous observons 7 hôtels hors d'Ile de France, 13 à Paris et 2 dans l'Essonne. <br>
    </div>
    """, unsafe_allow_html=True)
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

st.markdown("---")

st.subheader('Analyse du déséquilibre des classes')

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    fig = plot_reservation_status_distribution(df, col='is_cancelled')
    #fig = plot_repartion_hotels_by_dpt(df)
    st.pyplot(fig)  

with viz_col2:
    st.markdown('')
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    Le taux d'annulation est de 27,6%, nous avons donc un déséquilibre. Afin de modéliser nous devrons appliqué des méthodes de réquilibrages afin de ne pas introduire un biais dans le modèle<br>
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
    st.subheader("Analyse du lead time")
    
    st.write("")

    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    Nous constatons qu'il existe une relation quasi-linéaire du délai de réservation sur le taux d'annulation. Cela semble très cohérent, les réservations lointianes sont plus incertaines<br>
    
    Cela est confirmé par un test de student<br>
    
    Il y a également des réservations qui sont annulés 1 à 2 jours après la date d'arrivée, nous attribuons cela à des no_shows<br>
    </div>
    """, unsafe_allow_html=True)

    
    #fig = plot_lead_time_cancellation_combined(df, col_lead="lead_time", col_cancel="is_cancelled")
    # st.pyplot(fig)
    # plt.close()


st.markdown("---")

st.subheader('Analyse des No Show')

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    fig = plot_negative_lead_time_seaborn(df)
    st.pyplot(fig)

with viz_col2:
    fig = plot_no_show(df)
    st.pyplot(fig)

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
    st.write("BLABLABLA \n")
    st.write("BLABLABLA")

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
    st.write("BLABLABLA \n")
    st.write("BLABLABLA")

st.markdown("---")

st.subheader("Analyse du type de chambres")

def plot_cancel_rate_by_roomtype(df):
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

def plot_cancel_rate_by_stars(df, col_cancelled="is_cancelled"):    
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

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    st.subheader("Analyse du Délai d'annulation")
    st.markdown("""
    <div style='font-size:22px; line-height:1.6'>
    Le délai d'annulation médian varie de 5 à 18 jours<br>
    Les hôtels deux étoiles présentent une médiane plus élevée ainsi qu'une plus grande variabilité<br>
    Ce délai médian autour de 20 jours maximum nous indique une cible de délai pour notre modélisation <br>
    </div>
""", unsafe_allow_html=True)
with viz_col2:
    fig = plot_cancel_rate_by_stars(df, col_cancelled="is_cancelled")
    st.pyplot(fig)


# ========================================
# Section 4: Justification des Preprocessings
# ========================================
st.header("Justification des Preprocessings")

st.markdown("""
**[À compléter avec votre contenu]**

Expliquez ici les choix de preprocessing effectués :
""")

# Utilisez des expanders pour organiser les différents preprocessings
with st.expander("1. Traitement des valeurs manquantes"):
    st.markdown("""
    **Décision** : [Méthode choisie]

    **Justification** : [Votre justification]

    **Impact** : [Résultats observés]
    """)

with st.expander("2. Traitement des valeurs aberrantes"):
    st.markdown("""
    **Décision** : [Méthode choisie]

    **Justification** : [Votre justification]

    **Impact** : [Résultats observés]
    """)

with st.expander("3. Encodage des variables catégorielles"):
    st.markdown("""
    **Décision** : [Méthode choisie]

    **Justification** : [Votre justification]

    **Impact** : [Résultats observés]
    """)

with st.expander("4. Normalisation/Standardisation"):
    st.markdown("""
    **Décision** : [Méthode choisie]

    **Justification** : [Votre justification]

    **Impact** : [Résultats observés]
    """)
