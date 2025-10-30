"""
Page Modélisation - Présentation des modèles et résultats

Cette page présente les différents modèles testés, leurs performances
et une analyse approfondie du meilleur modèle.
"""

import shap
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Import des fonctions utilitaires
import sys
from pathlib import Path

from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score, roc_auc_score, \
    precision_recall_curve

sys.path.append(str(Path(__file__).parent.parent))
from utils import load_data, load_model, train_test_split, highlight_best, load_artifacts

# Configuration de la page
st.set_page_config(
    page_title="Modélisation",
    page_icon="",
    layout="wide"
)



df_train = load_data("Train_ExactFiltered_H22.parquet")
df_test = load_data("Test_ExactFiltered_H22.parquet")

X_train, y_train, X_test, y_test = train_test_split(df_train, df_test)

model = load_model()

y_pred = model.predict(X_test)



# Titre de la page
st.title("Modélisation")

# Chargement automatique des résultats des modèles
# Remplacez "model_results.parquet" par le nom de votre fichier
try:
    df_results_models = load_data("models_comparison.parquet")
except:
    st.warning("Fichier 'model_results.parquet' non trouvé. Utilisation de données d'exemple.")
    # Créer un DataFrame d'exemple pour la démo

    df_results_models = pd.DataFrame({
            'Model': ['Logistic Regression', 'Random Forest', 'XGBoost', 'SVM', 'Neural Network'],
            'Accuracy': [0.82, 0.89, 0.92, 0.85, 0.91],
            'Precision': [0.80, 0.88, 0.91, 0.83, 0.90],
            'Recall': [0.78, 0.87, 0.90, 0.82, 0.89],
            'F1-Score': [0.79, 0.875, 0.905, 0.825, 0.895],
            'Temps_entrainement': [2.5, 45.3, 120.5, 30.2, 180.7]
        })
# ========================================
# Section 1: Vue d'ensemble des modèles
# ========================================
st.header("Comparaison des Modèles")

st.markdown("""
Afin d’identifier le modèle le plus adapté à notre problématique, plusieurs algorithmes de classification ont été testés et comparés selon les mêmes conditions d’entraînement.  
Cette première phase de comparaison vise à évaluer leurs performances globales à l’aide de métriques classiques telles que la précision, le rappel, le F1-score et l’AUC.

Dans le cadre de la problématique métier, les besoins de l’hôtel peuvent amener à privilégier tantôt la précision (minimiser les fausses alertes), tantôt le rappel (ne pas manquer de cas positifs).  
Afin de rester neutres entre ces deux enjeux, nous avons choisi d’utiliser le F1-score comme métrique principale pour cette phase de comparaison.
""")
st.info("""
*Nous verrons ultérieurement comment le seuil de décision pourra être ajusté pour répondre à l’un ou l’autre de ces besoins opérationnels.*
""")

st.markdown("---")
st.markdown("""Chaque modèle présenté ci-dessous a fait l’objet d’une optimisation initiale par recherche aléatoire des hyperparamètres (**RandomizedSearchCV**).  
L’objectif était d’identifier, pour chaque algorithme, la combinaison de paramètres offrant les meilleures performances selon la métrique F1.

Les scores reportés dans le tableau correspondent donc aux meilleurs résultats obtenus pour chaque modèle à l’issue de cette étape.""")

st.subheader("Tableau Récapitulatif des Performances")
st.dataframe(
    df_results_models.style.highlight_max(axis=0, subset=['Accuracy', 'Precision', 'Recall', 'F1-Score'], color='lightgreen'),
    use_container_width=True
)

st.subheader("Comparaison Visuelle des Performances")

col1, col2 = st.columns(2)

with col1:

    metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
    if all(metric in df_results_models.columns for metric in metrics):
        df_melted = df_results_models.melt(
            id_vars=['Model'],
            value_vars=metrics,
            var_name='Métrique',
            value_name='Score'
        )

        import matplotlib.pyplot as plt
        import numpy as np

        fig, ax = plt.subplots(figsize=(10, 6))
        x_pos = np.arange(len(df_results_models['Model']))

        cmap = plt.get_cmap('Set2', len(metrics))
        colors = [cmap(i) for i in range(len(metrics))]

        # largeur auto pour bien caser toutes les barres
        width = 0.8 / len(metrics)

        for i, metric in enumerate(metrics):
            metric_data = df_results_models[metric].values
            ax.bar(x_pos + i * width, metric_data, width, label=metric, color=colors[i])

        ax.set_xlabel('Modèle')
        ax.set_ylabel('Score')
        ax.set_title('Comparaison des Métriques par Modèle')
        ax.set_xticks(x_pos + width * (len(metrics) - 1) / 2)
        ax.set_xticklabels(df_results_models['Model'], rotation=45, ha='right')
        ax.legend(ncol=4, frameon=False)
        ax.set_ylim(0, 1)
        ax.grid(axis='y', linestyle='--', alpha=0.3)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

with col2:
    metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
    if all(metric in df_results_models.columns for metric in metrics):
        import numpy as np
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))

        num_vars = len(metrics)
        angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
        angles += angles[:1]


        cmap = plt.get_cmap('Dark2')
        colors = [cmap(i % cmap.N) for i in range(len(df_results_models))]

        # option esthétique : axe "Accuracy" en haut et sens horaire
        ax.set_theta_offset(np.pi / 2)
        ax.set_theta_direction(-1)

        # tracer chaque modèle
        for idx, (_, row) in enumerate(df_results_models.iterrows()):
            values = row[metrics].to_numpy().tolist()
            values += values[:1]
            color = colors[idx]
            ax.plot(angles, values, linewidth=2, marker='o', color=color, alpha=0.95, label=row['Model'])
            ax.fill(angles, values, color=color, alpha=0.08)

        # configuration
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metrics)
        ax.set_ylim(0, 1)
        ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'])
        ax.set_title('Radar Chart - Performance Globale', size=14, weight='bold', pad=20)
        ax.grid(True, linestyle='--', alpha=0.3)

        # légende à l'extérieur
        ax.legend(loc='upper left', bbox_to_anchor=(1.05, 1.0), frameon=False)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

st.markdown("---")

# ========================================
# Section 2: Sélection du meilleur modèle
# ========================================
st.header("Meilleur Modèle")

# Identification automatique du meilleur modèle (basé sur F1-Score)
if 'F1-Score' in df_results_models.columns:
    best_model_idx = df_results_models['F1-Score'].idxmax()
    best_model_name = df_results_models.loc[best_model_idx, 'Model']
    best_model_f1 = df_results_models.loc[best_model_idx, 'F1-Score']

    st.success(f"**Meilleur modèle sélectionné** : {best_model_name} (F1-Score: {best_model_f1:.3f})")

    # Afficher les performances du meilleur modèle
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Accuracy",
            f"{df_results_models.loc[best_model_idx, 'Accuracy']:.3f}" if 'Accuracy' in df_results_models.columns else "N/A"
        )

    with col2:
        st.metric(
            "Precision",
            f"{df_results_models.loc[best_model_idx, 'Precision']:.3f}" if 'Precision' in df_results_models.columns else "N/A"
        )

    with col3:
        st.metric(
            "Recall",
            f"{df_results_models.loc[best_model_idx, 'Recall']:.3f}" if 'Recall' in df_results_models.columns else "N/A"
        )

    with col4:
        st.metric(
            "F1-Score",
            f"{df_results_models.loc[best_model_idx, 'F1-Score']:.3f}" if 'F1-Score' in df_results_models.columns else "N/A"
        )

st.markdown("---")



st.header("Optimisation des Hyperparamètres")

st.markdown("""
        Afin d’améliorer les performances du **Random Forest**, nous avons réalisé une recherche aléatoire d’hyperparamètres (**RandomizedSearchCV**).  
        L’objectif de cette étape est d'approcher la combinaison optimale de paramètres influençant la capacité du modèle à généraliser.
        """)
st.markdown("""
        Nous avons ensuite affiné ces résultats avec un **GridSearchCV**, en testant uniquement une petite
        plage de valeurs autour des meilleurs paramètres issus du **RandomizedSearchCV**.  
        Cela permet d’optimiser plus précisément le modèle tout en réduisant le temps de calcul.
        """)

st.markdown("""
Nous optimisons le **F1-Score** afin de construire un modèle initialement équilibré entre Précision et Rappel.  
Le compromis final dépend ensuite du seuil de décision, que nous ajusterons selon les priorités métier.
""")

df_results_random = load_data('phase1_search_results.parquet')
df_results_grid = load_data('phase2_search_results.parquet')
# Tabs pour organiser les analyses
tab5, tab6, tab7 = st.tabs([
    "Configuration du Modèle",
    "RandomizedSearchCV",
    "GridSearchCV",
    ])

with tab5:
    st.subheader("Configuration du Modèle")
    col5A, col5B = st.columns([1, 2])
    with col5A:
        st.markdown("""
                Nous avons construit un pipeline afin d’enchaîner automatiquement trois étapes essentielles du prétraitement et de l’entraînement du modèle :    
                1.	Sélection de variables (**SelectKBest**) : permet de conserver uniquement les variables les plus informatives selon un score statistique.  
                2.	Rééquilibrage des classes (**SMOTE**) : génère artificiellement de nouvelles observations de la classe minoritaire afin de limiter le biais du modèle.  
                3.	Entraînement du modèle (**RandomForestClassifier**) : modèle retenu pour sa robustesse, sa capacité à capturer des interactions non linéaires et son interprétabilité relative.
    
        Ce pipeline garantit ainsi que le rééquilibrage et la sélection de variables soient réalisés dans chaque fold de cross-validation, évitant toute fuite d’information (data leakage).
                """)

        st.markdown("""
                    Nous avons ensuite exploré un large espace de recherche sur les hyperparamètres du modèle afin d’identifier une première zone optimale.  
                    Voici les principales plages évaluées :""")

    with col5B:
        data = {
            "Paramètre": [
                "n_estimators",
                "max_depth",
                "min_samples_split",
                "min_samples_leaf",
                "max_features",
                "criterion",
                "bootstrap",
                "class_weight",
                "k (SelectKBest)",
                "k_neighbors (SMOTE)"
            ],
            "Plage explorée": [
                "200 à 600",
                "15 à 50",
                "10 à 50",
                "8 à 50",
                "sqrt ou log2",
                "gini ou entropy",
                "True / False",
                "None / balanced",
                "10 à 40",
                "3 à 7"
            ],
            "Rôle": [
                "Nombre d'arbres dans la forêt",
                "Profondeur maximale des arbres",
                "Taille minimale d’un nœud pour être divisé",
                "Taille minimale d’une feuille",
                "Nombre de variables examinées à chaque split",
                "Fonction de mesure d’impureté",
                "Utilisation ou non du bootstrap",
                "Gestion du déséquilibre des classes",
                "Nombre de variables retenues",
                "Paramétrage du voisinage dans SMOTE"
            ]
        }

        df_params_rand = pd.DataFrame(data)





        st.dataframe(df_params_rand.style.set_properties(**{
            'text-align': 'left'
        }).set_table_styles([
            dict(selector='th', props=[('text-align', 'left')])
        ]))


with tab6:
    st.subheader("Optimisation par recherche aléatoire (RandomizedSearchCV)")


    st.markdown("""
    Les résultats suivants récapitulent les différentes combinaisons d’hyperparamètres testées lors du RandomizedSearchCV,
    ainsi que les performances associées.
    """)

    st.dataframe(df_results_random.style.apply(highlight_best, axis=1))

    st.write("""
    À l’issue du **RandomizedSearchCV**, la combinaison suivante d’hyperparamètres s’est révélée être la plus prometteuse 
    (score moyen : 0.464) :

    {'smote__k_neighbors': 4, 'select__score_func': f_classif, 'select__k': 30, 'clf__n_estimators': 431, 'clf__min_samples_split': 40, 'clf__min_samples_leaf': 40, 'clf__max_features': 'sqrt', 'clf__max_depth': 27, 'clf__criterion': 'gini', 'clf__class_weight': 'balanced', 'clf__bootstrap': False}

    Ces paramètres serviront de base pour l'étape d'optimisation fine (**GridSearchCV**).
    """)

with tab7:
    st.subheader("Optimisation fine des hyperparamètres (GridSearchCV)")

    st.markdown("""
    Après l’étape d’exploration large menée avec la **RandomizedSearchCV**, nous avons affiné la recherche autour des meilleurs hyperparamètres identifiés.  
    La **GridSearchCV** a permis d’évaluer de manière exhaustive toutes les combinaisons possibles dans un espace de recherche restreint afin d’optimiser finement les performances du modèle.
    """)


    st.dataframe(df_results_grid.style.apply(highlight_best, axis=1))

    st.markdown("""
    L’étape de GridSearchCV avait pour objectif d’affiner les hyperparamètres identifiés lors de la **RandomizedSearchCV**, en explorant un espace de recherche plus restreint et plus précis autour des meilleures combinaisons précédentes.

    Les résultats montrent une amélioration marginale du score moyen (de 0.464 à 0.4643 environ), ce qui indique que le modèle avait déjà atteint une zone proche de son optimum global après la recherche aléatoire.  
    Cette stabilité des performances confirme la robustesse du modèle et la pertinence des hyperparamètres trouvés lors du **RandomizedSearchCV**.
    
    En pratique, cela signifie que le modèle est déjà bien régularisé et qu’un affinement supplémentaire n’apporte pas de gain significatif.  
    L’étape de **GridSearchCV** a donc surtout servi à valider la cohérence et la stabilité des performances du modèle avant de passer à son évaluation finale sur le jeu de test.""")




# ========================================
# Section 3: Analyse approfondie du meilleur modèle
# ========================================
st.header("Analyse Approfondie du Meilleur Modèle")

# Tabs pour organiser les analyses
tab1, tab2, tab3 = st.tabs([
    "Matrice de Confusion",
    "Feature Importance",
    "Erreurs de Prédiction"
])

with tab1:
    st.subheader("Matrice de Confusion & Effet du seuil")

    # 1) Slider pour le seuil
    preds_probs = model.predict_proba(X_test)[:, 1]
    default_threshold = 0.75
    threshold = st.slider(
        "Seuil de prédiction de l'annulation (probabilité minimale pour considérer qu'une réservation sera annulée)",
        min_value=0.0, max_value=1.0, value=float(default_threshold), step=0.01
    )


    if threshold < 0.5:
        st.caption(
            f"Avec un seuil de **{threshold:.2f}**, le modèle privilégie la **détection d'annulations**. "
            "Cette configuration permet d’anticiper davantage d’annulations, mais augmente le risque de fausses alertes."
        )
    elif threshold > 0.5:
        st.caption(
            f"Avec un seuil de **{threshold:.2f}**, le modèle privilégie la **fiabilité des alertes**. "
            "Cette configuration limite les fausses alertes, mais peut conduire à manquer certaines annulations."
        )
    else:
        st.caption(
            f"Avec un seuil de **{threshold:.2f}**, le modèle recherche un **équilibre** entre détection des annulations "
            "et contrôle du nombre de fausses alertes."
        )

    with st.expander("Comprendre l'effet du seuil"):
        st.write("""
            - **Seuil plus élevé** : le modèle devient **plus strict** pour prédire une annulation.  
              → **Moins d’annulations détectées**, donc **moins de faux avertissements**, mais **plus d’annulations manquées**.

            - **Seuil plus faible** : le modèle devient **plus permissif**.  
              → **Plus d’annulations détectées**, donc **moins d’annulations manquées**, mais **plus de fausses alertes**.
            """)

with tab1:

    # Prédictions selon seuil
    y_pred = (preds_probs >= threshold).astype(int)

    # Matrice de confusion
    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()

    # Courbe précision / rappel
    precision, recall, thresholds = precision_recall_curve(y_test, preds_probs)

    # Disposition sur deux colonnes
    col1, col2 = st.columns(2)

    with col1:
        fig1, ax1 = plt.subplots(figsize=(4, 3))
        sns.heatmap(
            cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=['Prévu 0', 'Prévu 1'],
            yticklabels=['Réel 0', 'Réel 1'],
            ax=ax1
        )
        ax1.set_title('Matrice de Confusion')
        ax1.set_xlabel('Prédictions')
        ax1.set_ylabel('Valeurs Réelles')
        st.pyplot(fig1, use_container_width=False)
        plt.close(fig1)

    with col2:
        fig2, ax2 = plt.subplots(figsize=(4, 3))
        ax2.plot(thresholds, precision[:-1], label='Précision')
        ax2.plot(thresholds, recall[:-1], label='Rappel')
        ax2.axvline(threshold, color='black', linestyle='--', linewidth=1)
        ax2.set_xlabel('Seuil')
        ax2.set_ylabel('Score')
        ax2.set_title('Précision vs Rappel selon le seuil')
        ax2.legend()
        ax2.grid(alpha=0.3)
        st.pyplot(fig2, use_container_width=False)
        plt.close(fig2)

    # Métriques qui évoluent avec le seuil
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    try:
        auc = roc_auc_score(y_test, preds_probs)
    except Exception:
        auc = None

    colA, colB, colC, colD = st.columns(4)
    colA.metric("Seuil", f"{threshold:.2f}")
    colB.metric("Précision", f"{precision:.3f}")
    colC.metric("Rappel", f"{recall:.3f}")
    colD.metric("F1-score", f"{f1:.3f}")
    if auc is not None:
        st.caption(f"AUC (indépendant du seuil) : **{auc:.3f}**")

    # Interprétation
    st.markdown(f"""
    ### Interprétation
    
    - **Vrais Négatifs (TN)** : {tn}  
      → Réservations identifiées comme **non annulées** et effectivement **maintenues**.
    
    - **Faux Positifs (FP)** : {fp}  
      → Réservations **prédites annulées** mais finalement **maintenues**.
    
    - **Faux Négatifs (FN)** : {fn}  
      → Réservations **prédites maintenues** mais finalement **annulées**.
    
    - **Vrais Positifs (TP)** : {tp}  
      → Réservations identifiées comme **annulées** et effectivement **annulées**.
    """)

with tab2:
    st.subheader("Importance des Variables")
    tab_bar, tab_bee = st.tabs(["Bar plot (|SHAP|)", "Beeswarm"])

    # shap_values = Explanation pré-calculée ; cols = selected_cols
    _, _, cols, shap_values, _, _ = load_artifacts()

    # --- Convertir en ndarray (classe 1 si multiclasses) ---
    sv = shap_values
    arr = sv.values if hasattr(sv, "values") else np.asarray(sv)  # (n, k) ou (n, k, 2)
    if arr.ndim == 3 and arr.shape[-1] >= 2:
        arr = arr[..., 1]  # classe positive

    # --- Sécurité noms de features ---
    feature_names = list(getattr(shap_values, "feature_names", cols))
    if len(feature_names) != arr.shape[1]:
        feature_names = feature_names[:arr.shape[1]]

    # --- Importance moyenne absolue ---
    mean_abs_shap = np.nanmean(np.abs(arr), axis=0)
    imp = pd.Series(mean_abs_shap, index=feature_names).sort_values(ascending=False)


    with tab_bar:
        PALETTE = {
            'positif': '#66C2A5',  # Vert/Teal - Bon résultat
            'negatif': '#FC8D62',  # Orange - Mauvais résultat
            'neutre': '#8DA0CB',  # Bleu/Violet - Neutre
            'accent': '#E78AC3',  # Rose/Magenta - Accent
            'gris_clair': '#E8E8E8',
            'gris_fonce': '#404040'
        }
        # --- Affichage ---
        coltbaA, coltbaB = st.columns([1.5, 2])
        with coltbaA:
            st.markdown("""
            Ce graphique met en évidence les variables qui structurent le plus la prédiction d’annulation. 
            La mesure utilisée est l’importance SHAP moyenne absolue, qui correspond à l’effet moyen 
            de chaque variable sur la sortie du modèle, toutes observations confondues. 
            
            Ce choix d’indicateur présente deux avantages :
            1. Il tient compte de l’interaction entre les variables et du contexte de chaque observation.
            2. Il permet de comparer les variables sur une échelle commune d’influence.
            
            On observe que *lead_time*, *Flex* et *Duration* sont les trois facteurs les plus déterminants, ce qui 
            signifie que le délai d’anticipation, le type de tarif et la durée du séjour jouent un rôle majeur 
            dans le comportement d’annulation. Les effets précis (augmentation ou diminution du risque) sont 
            analysés dans la visualisation SHAP détaillée (**beeswarm**).
            """)

            top_k = st.slider("Sélectionner le nombre de top features à afficher :", 5, 25, 15, 1)


        with coltbaB:
            fig, ax = plt.subplots(figsize=(5, 4))
            imp_top = imp.head(top_k).sort_values(ascending=True)

            # Creer les couleurs basees sur l'importance
            colors_feat = [PALETTE['positif'] if i >= top_k - 5
                           else (PALETTE['negatif'] if i < 3 else PALETTE['neutre'])
                           for i in range(len(imp_top))]

            bars = ax.barh(range(len(imp_top)), imp_top.values, color=colors_feat,
                           edgecolor=None, linewidth=1.5, height=0.7)

            ax.set_yticks(range(len(imp_top)))
            ax.set_yticklabels(imp_top.index, fontsize=10)
            ax.set_xlabel('Importance SHAP (Moyenne |SHAP|)', fontsize=8, fontweight='bold')
            ax.set_title(f'Top {top_k} Features les plus Importantes',
                         fontsize=10, fontweight='bold', pad=20)
            ax.grid(axis='x', alpha=0.3, linestyle='--')

            # Ajouter les valeurs sur les barres
            for i, v in enumerate(imp_top.values):
                ax.text(v + 0.0005, i, f'{v:.4f}', va='center', fontsize=7, fontweight='bold')

            fig.tight_layout()
            st.pyplot(fig, use_container_width=False)
            plt.close(fig)




    with tab_bee:
        coltbeA, coltbeB = st.columns([1, 1.5])

        with coltbeA:
            st.markdown(f"""Le graphique Beeswarm SHAP montre l’influence de chaque variable sur la prédiction du modèle, observation par observation.""")
            st.write("""Chaque point : une réservation dans le dataset.  
            L’axe horizontal : l’effet SHAP : positif → ça pousse la prédiction vers le haut, négatif → ça la tire vers le bas.  
            La couleur : la valeur de la variable (bleu = valeur basse, rose = valeur haute).""")
            st.markdown(f"En lisant une ligne, on voit comment les valeurs de cette variable ont tendance à faire bouger la prédiction.")

            variable_descriptions = {
                "lead_time": """
            **lead_time** = nombre de jours entre la réservation et l’arrivée.
            - Valeurs élevées (réservation très en avance) ont tendance à pousser la prédiction vers le haut ⇒ plus de risque d’annulation.
            - Valeurs faibles (last minute) tirent la prédiction vers le bas ⇒ moins de risque d’annulation.  
            
            **Lecture métier : plus le délai entre la réservation et le séjour est long, plus le client a de chances de changer d’avis ou de modifier ses plans.**
            """,

                "Flex": """
            **Flex** = réservation annulable (booléen)
            - Quand l’option est activée, l’impact SHAP est plutôt positif ⇒ ça augmente la proba d’annulation.  
            
            **Lecture métier : lorsqu’un client peut annuler facilement, il prend moins d’engagement et la probabilité d’annulation augmente.**
            """,

                "Duration": """
            **Duration** = durée du séjour.
            - Les séjours longs ont tendance à à pousser la prédiction vers le haut.  
            
            **Lecture métier : les clients qui réservent des séjours plus longs sont plus susceptibles d’annuler, probablement parce qu’ils planifient à l’avance, ont davantage d’imprévus possibles, ou parce que leur engagement financier est plus important.**
            """,

                "Direct": """
            **Direct** = réservation faite en direct avec l'hôtel.
            - Les réservations directes tirent la prédiction vers le bas.  
            
            **Lecture métier : les clients qui réservent directement auprès de l’hôtel sont plus engagés et ont moins tendance à annuler, probablement grâce au contact humain ou à une meilleure confiance dans l’établissement.**
            """,

                "Loisir": """
            **Loisir** = séjour loisir.
            - Les séjours de loisir tirent la prédiction vers le bas.  
            
            **Lecture métier : les clients loisirs annulent moins, leurs séjours étant généralement mieux planifiés et plus certains que ceux des voyageurs professionnels.**
            """,

                "OTA": """
            **OTA** = réservation via une Online Travek Agency (Booking, Expedia...).
            - Les réservations OTA peuvent autant augmenter que baisser la prédiction.  
            
            **Lecture métier : le canal OTA n’est pas un facteur unique ; certaines résas OTA sont très stables (non remboursables), d’autres très annulables (tarif flexible). Les résas hors OTA ont plutôt un impact neutre.**
            """,

                "NbEtoiles": """
            **NbEtoiles** = catégorie de l'hôtel.
            - Un nombre d’étoiles plus élevé tire la prédiction vers le bas.  
            
            **Lecture métier : les hôtels haut de gamme attirent une clientèle plus engagée, moins sujette aux annulations, notamment pour des raisons de confort ou de prestige.**
            """,

                "price_ratio_median": """
            **price_ratio_median** = rapport entre notre prix et un prix de référence/marché.
            - Un prix supérieur à la médiane du marché pousse la prédiction vers le haut.  
            
            **Lecture métier : les clients sont plus enclins à reconsidérer ou annuler leur séjour s’ils trouvent une meilleure offre ailleurs.**
            """,

                "OccupationRate": """
            **OccupationRate** = taux d’occupation de l'hôtel.
            - Un taux d’occupation élevé tire la prédiction vers le bas.  
            
            **Lecture métier : plus l’hôtel est plein, plus les réservations sont solides : la rareté des disponibilités limite les annulations de confort ou de report.**
            """,

            }

            main_vars = list(variable_descriptions.keys())

            choice = st.selectbox(
                "Sélectionner une variable pour l’interprétation :",
                main_vars,
                index=0
            )

            st.markdown(variable_descriptions[choice])



        with coltbeB:
            # 1) tracer sans afficher (legacy summary_plot)
            shap.summary_plot(
                shap_values,
                show=False,
                max_display=25,
                plot_size=(5, 4),
                color_bar=True,
                alpha=0.6
            )

            # 2) récupérer figure + axes
            fig = plt.gcf()
            ax = fig.axes[0]  # axe principal (beeswarm)

            # 3) (optionnel) réduire la taille des points (post-traitement)
            for coll in ax.collections:
                if hasattr(coll, "get_sizes"):
                    s = coll.get_sizes()
                    if s is not None and len(s) > 0:
                        coll.set_sizes(s * 0.4)  # ajuste 0.3–0.6 selon rendu

            # 4) typographies compactes
            ax.tick_params(axis='both', labelsize=8)
            ax.set_xlabel(ax.get_xlabel(), fontsize=8)
            for t in ax.get_yticklabels():
                t.set_fontsize(8)

            # 5) styliser la colorbar (généralement dernier axe)
            if len(fig.axes) > 1:
                cbar_ax = fig.axes[-1]
                cbar_ax.set_ylabel("Valeur de la variable", fontsize=8)  # texte plus discret
                cbar_ax.tick_params(labelsize=7)  # “Low / High” plus petits

            fig.tight_layout()
            st.pyplot(fig, use_container_width=False)
            plt.close(fig)


with tab3:
    explainer, selector, cols, _, model_rf, bg_waterfall = load_artifacts()
    # 2) Masques d'erreurs
    fp_mask = (y_pred == 1) & (y_test == 0)  # faux positifs
    fn_mask = (y_pred == 0) & (y_test == 1)  # faux négatifs

    fp_indices = np.where(fp_mask.values if hasattr(fp_mask, "values") else fp_mask)[0]
    fn_indices = np.where(fn_mask.values if hasattr(fn_mask, "values") else fn_mask)[0]




    # 5) Tirage au hasard + affichage
    colA, colB = st.columns([1, 2])
    with colA:
        st.subheader("Analyse des erreurs par SHAP *waterfall*")
        st.markdown("""
        Le graphique *waterfall* ci-dessous permet d’analyser les erreurs de prédiction du modèle, 
        en expliquant pourquoi il a pris une décision erronée.

        Chaque barre représente la contribution d’une variable à la prédiction finale :
        - Les barres **rouges** augmentent la probabilité d’annulation,
        - Les barres **bleues** la réduisent.

        La somme de ces effets conduit à la valeur de prédiction finale (*f(x)*), 
        affichée à droite du graphique.
        """)

        # 3) Choix du type d'erreur
        err_type = st.radio(
            "Type d'erreur à explorer",
            ("Faux positifs (prédit annulé, réel non annulé)",
             "Faux négatifs (prédit non annulé, réel annulé)")
        )

        pool = fp_indices if err_type.startswith("Faux positifs") else fn_indices
        st.caption(f"Nombre de cas disponibles : {len(pool)}")

        if st.button("Choisir une erreur au hasard", use_container_width=True):
            if len(pool) == 0:
                st.warning("Aucun cas pour ce type d'erreur au seuil actuel.")
            else:
                st.session_state._err_idx = int(np.random.choice(pool))

    # Si on a déjà un tirage, afficher
    if "_err_idx" in st.session_state:
        i = st.session_state._err_idx

        # a) Préparer la ligne brute, sa proba et ses labels
        x_row_raw = X_test.iloc[[i]]  # DataFrame 1 ligne
        proba = float(preds_probs[i])
        true_y = int(y_test.iloc[i]) if hasattr(y_test, "iloc") else int(y_test[i])
        pred_y = int(y_pred[i])

        # b) Transformer avec SelectKBest pour correspondre au modèle final
        x_row_sel = selector.transform(x_row_raw)
        x_row_df = pd.DataFrame(x_row_sel, columns=cols)

        # c) Valeurs SHAP pour cette seule observation (classe positive)
        explainer_wf = shap.Explainer(model_rf, bg_waterfall)
        sv_one = explainer_wf(x_row_df, check_additivity=False)[..., 1]

        # d) Résumé numérique
        with colA:
            st.markdown(
                f"**Index** : {i}<br>"
                f"**Vérité** : {true_y} — **Prédit** : {pred_y}<br>"
                f"**Probabilité d’annulation** : {proba:.3f}<br>"
                f"**Seuil** : {threshold:.2f}",
                unsafe_allow_html=True
            )

        # e) Waterfall SHAP
        with colB:
            shap.plots.waterfall(sv_one[0], max_display=10, show=False)

            fig = plt.gcf()

            fig.set_size_inches(9, 4.6)

            for ax in fig.axes:
                ax.title.set_fontsize(8)
                ax.tick_params(labelsize=8)

            st.pyplot(fig, use_container_width=False)
            plt.close(fig)

    else:
        st.info("Clique sur « Choisir une erreur au hasard » pour afficher un waterfall.")

st.markdown("---")

