"""
Script de test pour l'API de prédiction d'annulations

Ce script permet de tester rapidement les endpoints de l'API.
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8000"

# Exemple de réservation à tester
example_reservation = {
    "postcode": "75006",
    "hotCode": "0DX",
    "NbEtoiles": 3,
    "RoomTypesAgr": "DOUBLE",
    "RoomCount": 1,
    "Date_year": 2022,
    "Date_month": 3,
    "Date_day": 1,
    "Date_dayofweek": 1,
    "Date_quarter": 1,
    "Date_is_weekend": False,
    "Duration": 1,
    "lead_time": 2,
    "Price": 63.0,
    "Pm": 68.0,
    "CompPrixMedian_median": 59.0,
    "price_ratio_median": 1.07,
    "Flex": True,
    "Promo": False,
    "Web": True,
    "Direct": False,
    "Corpo": False,
    "Dayuse": False,
    "Groupe": False,
    "Indiv": False,
    "Loisir": False,
    "OTA": False,
    "is_WeekDay": True,
    "is_WeekEndDay": False,
    "is_DayOff": False,
    "is_Holidays": True,
    "is_event": False,
    "is_no_show": False,
    "NbHotel": 1,
    "Dispo": 63,
    "Vendu": 27,
    "OccupationRate": 0.43
}


def print_section(title):
    """Affiche un séparateur de section."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def test_health():
    """Test du endpoint de santé."""
    print_section("Test: Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Health check OK")
        else:
            print("❌ Health check failed")
            
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")


def test_model_info():
    """Test du endpoint d'informations du modèle."""
    print_section("Test: Model Info")
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/model/info")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Type de modèle: {data.get('model_type')}")
            print(f"Nombre de features: {data.get('features_count')}")
            print(f"Top 10 features: {data.get('feature_names', [])[:10]}")
            print("✅ Model info OK")
        else:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            print("❌ Model info failed")
            
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")


def test_predict_single(threshold=0.5):
    """Test du endpoint de prédiction unitaire."""
    print_section(f"Test: Single Prediction (threshold={threshold})")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/predict",
            json=example_reservation,
            params={"threshold": threshold}
        )
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n📊 Résultats de la prédiction:")
            print(f"  • Prédiction: {'❌ ANNULATION' if data['prediction'] == 1 else '✅ MAINTENUE'}")
            print(f"  • Probabilité d'annulation: {data['probability']:.2%}")
            print(f"  • Confiance: {data['confidence']:.2%}")
            print(f"  • Niveau de risque: {data['risk_level']}")
            print(f"  • Seuil utilisé: {data['threshold_used']}")
            print(f"\n💡 Recommandation:")
            print(f"  {data['recommendation']}")
            print("\n✅ Prédiction OK")
        else:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            print("❌ Prédiction failed")
            
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")


def test_predict_batch():
    """Test du endpoint de prédiction par lot."""
    print_section("Test: Batch Prediction")
    
    # Créer 3 réservations légèrement différentes
    reservations = []
    for i in range(3):
        res = example_reservation.copy()
        res["lead_time"] = 2 + i  # Varier le lead_time
        res["Price"] = 63.0 + (i * 10)  # Varier le prix
        reservations.append(res)
    
    batch_request = {
        "reservations": reservations,
        "threshold": 0.5
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/predict/batch",
            json=batch_request
        )
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n📊 Résultats du lot:")
            print(f"  • Total traité: {data['total_processed']}")
            print(f"  • Réservations à haut risque: {data['high_risk_count']}")
            
            print(f"\n📋 Détail des prédictions:")
            for i, pred in enumerate(data['predictions'], 1):
                print(f"\n  Réservation #{i}:")
                print(f"    - Prédiction: {'❌ ANNULATION' if pred['prediction'] == 1 else '✅ MAINTENUE'}")
                print(f"    - Probabilité: {pred['probability']:.2%}")
                print(f"    - Risque: {pred['risk_level']}")
            
            print("\n✅ Prédiction par lot OK")
        else:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            print("❌ Prédiction par lot failed")
            
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")


def test_different_thresholds():
    """Test avec différents seuils de décision."""
    print_section("Test: Different Thresholds")
    
    thresholds = [0.3, 0.5, 0.7]
    
    print("\n📊 Comparaison des seuils:")
    print("-" * 60)
    
    for threshold in thresholds:
        try:
            response = requests.post(
                f"{BASE_URL}/api/v1/predict",
                json=example_reservation,
                params={"threshold": threshold}
            )
            
            if response.status_code == 200:
                data = response.json()
                pred_label = "ANNULATION" if data['prediction'] == 1 else "MAINTENUE"
                print(f"\nSeuil {threshold:.1f}:")
                print(f"  → {pred_label} (prob: {data['probability']:.2%}, risque: {data['risk_level']})")
            else:
                print(f"\nSeuil {threshold:.1f}: ❌ Erreur")
                
        except Exception as e:
            print(f"❌ Erreur pour seuil {threshold}: {str(e)}")
    
    print("\n" + "-" * 60)


def main():
    """Fonction principale pour exécuter tous les tests."""
    print("\n" + "🚀" * 30)
    print("  TEST DE L'API DE PRÉDICTION D'ANNULATIONS")
    print("🚀" * 30)
    
    # Vérifier que le serveur est accessible
    try:
        response = requests.get(BASE_URL, timeout=5)
        if response.status_code != 200:
            print(f"\n⚠️  Le serveur répond mais avec le code {response.status_code}")
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Impossible de se connecter à {BASE_URL}")
        print("   Assurez-vous que le serveur est démarré avec:")
        print("   python Api/main.py")
        return
    except Exception as e:
        print(f"\n❌ Erreur de connexion: {str(e)}")
        return
    
    # Exécuter les tests
    test_health()
    test_model_info()
    test_predict_single()
    test_predict_batch()
    test_different_thresholds()
    
    print_section("Tests terminés")
    print("\n📚 Pour plus d'informations, consultez:")
    print(f"   • Swagger UI: {BASE_URL}/docs")
    print(f"   • ReDoc: {BASE_URL}/redoc")
    print()


if __name__ == "__main__":
    main()

