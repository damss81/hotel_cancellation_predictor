#!/bin/bash
# Script de démarrage pour Linux/Mac

echo "========================================"
echo "  API Prédiction Annulations"
echo "  E-Axess 2025"
echo "========================================"
echo ""

# Vérifier si l'environnement virtuel existe
if [ ! -f "../streamlit_env/bin/activate" ]; then
    echo "Environnement virtuel non trouvé!"
    echo "Création de l'environnement..."
    cd ..
    python3 -m venv streamlit_env
    cd Api
fi

# Activer l'environnement
echo "Activation de l'environnement virtuel..."
source ../streamlit_env/bin/activate

# Installer/mettre à jour les dépendances
echo "Installation des dépendances..."
pip install -r requirements.txt --quiet

# Vérifier que les fichiers du modèle existent
echo ""
echo "Vérification des fichiers du modèle..."
if [ ! -f "../data/models/model_annulation_hotel.joblib" ]; then
    echo "ERREUR: Modèle non trouvé dans data/models/"
    echo "Veuillez vous assurer que les fichiers suivants existent:"
    echo "  - model_annulation_hotel.joblib"
    echo "  - scaler.joblib"
    echo "  - one_hot_encoders.joblib"
    echo "  - label_encoders.joblib"
    echo "  - feature_columns.joblib"
    exit 1
fi

echo "Tous les fichiers sont présents!"
echo ""

# Démarrer le serveur
echo "========================================"
echo "  Démarrage du serveur API..."
echo "========================================"
echo ""
echo "Documentation disponible sur:"
echo "  - Swagger UI: http://localhost:8000/docs"
echo "  - ReDoc:      http://localhost:8000/redoc"
echo "  - Health:     http://localhost:8000/health"
echo ""
echo "Appuyez sur Ctrl+C pour arrêter le serveur"
echo ""

python main.py

