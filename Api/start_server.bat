@echo off
REM Script de démarrage pour Windows
echo ========================================
echo   API Prédiction Annulations
echo   E-Axess 2025
echo ========================================
echo.

REM Vérifier si l'environnement virtuel existe
if not exist "..\streamlit_env\Scripts\activate.bat" (
    echo Environnement virtuel non trouvé!
    echo Création de l'environnement...
    cd ..
    python -m venv streamlit_env
    cd Api
)

REM Activer l'environnement
echo Activation de l'environnement virtuel...
call ..\streamlit_env\Scripts\activate.bat

REM Installer/mettre à jour les dépendances
echo Installation des dépendances...
pip install -r requirements.txt --quiet

REM Vérifier que les fichiers du modèle existent
echo.
echo Vérification des fichiers du modèle...
if not exist "..\data\models\model_annulation_hotel.joblib" (
    echo ERREUR: Modèle non trouvé dans data/models/
    echo Veuillez vous assurer que les fichiers suivants existent:
    echo   - model_annulation_hotel.joblib
    echo   - scaler.joblib
    echo   - one_hot_encoders.joblib
    echo   - label_encoders.joblib
    echo   - feature_columns.joblib
    pause
    exit /b 1
)

echo Tous les fichiers sont présents!
echo.

REM Démarrer le serveur
echo ========================================
echo   Démarrage du serveur API...
echo ========================================
echo.
echo Documentation disponible sur:
echo   - Swagger UI: http://localhost:8000/docs
echo   - ReDoc:      http://localhost:8000/redoc
echo   - Health:     http://localhost:8000/health
echo.
echo Appuyez sur Ctrl+C pour arrêter le serveur
echo.

python main.py

