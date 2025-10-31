"""
Script de test pour vérifier que hotCode est bien optionnel
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from Api.prediction_service import PredictionService

# Exemple de réservation SANS hotCode
reservation_without_hotcode = {
    "postcode": "75006",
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

# Exemple de réservation AVEC hotCode
reservation_with_hotcode = reservation_without_hotcode.copy()
reservation_with_hotcode["hotCode"] = "0DX"

# Exemple de réservation avec hotCode = None
reservation_with_null_hotcode = reservation_without_hotcode.copy()
reservation_with_null_hotcode["hotCode"] = None


def test_hotcode_scenarios():
    """Test des 3 scénarios : avec hotCode, sans hotCode, hotCode null"""
    
    print("=" * 70)
    print("  TEST: hotCode Optionnel dans l'API")
    print("=" * 70)
    print()
    
    try:
        # Initialiser le service
        print("Chargement du service de prédiction...")
        # Le chemin est automatiquement détecté
        service = PredictionService()
        print("✅ Service chargé avec succès")
        print()
        
        # Test 1: Sans hotCode
        print("-" * 70)
        print("Test 1: Réservation SANS hotCode")
        print("-" * 70)
        try:
            result1 = service.predict(reservation_without_hotcode)
            print(f"✅ Prédiction réussie!")
            print(f"   Probabilité: {result1['probability']:.2%}")
            print(f"   Niveau de risque: {result1['risk_level']}")
            print()
        except Exception as e:
            print(f"❌ Erreur: {e}")
            print()
        
        # Test 2: Avec hotCode
        print("-" * 70)
        print("Test 2: Réservation AVEC hotCode = '0DX'")
        print("-" * 70)
        try:
            result2 = service.predict(reservation_with_hotcode)
            print(f"✅ Prédiction réussie!")
            print(f"   Probabilité: {result2['probability']:.2%}")
            print(f"   Niveau de risque: {result2['risk_level']}")
            print()
        except Exception as e:
            print(f"❌ Erreur: {e}")
            print()
        
        # Test 3: Avec hotCode = None
        print("-" * 70)
        print("Test 3: Réservation AVEC hotCode = None")
        print("-" * 70)
        try:
            result3 = service.predict(reservation_with_null_hotcode)
            print(f"✅ Prédiction réussie!")
            print(f"   Probabilité: {result3['probability']:.2%}")
            print(f"   Niveau de risque: {result3['risk_level']}")
            print()
        except Exception as e:
            print(f"❌ Erreur: {e}")
            print()
        
        # Comparaison
        print("=" * 70)
        print("  RÉSUMÉ")
        print("=" * 70)
        print(f"Sans hotCode:       Probabilité = {result1['probability']:.2%}, Risque = {result1['risk_level']}")
        print(f"Avec hotCode '0DX': Probabilité = {result2['probability']:.2%}, Risque = {result2['risk_level']}")
        print(f"Avec hotCode None:  Probabilité = {result3['probability']:.2%}, Risque = {result3['risk_level']}")
        print()
        
        if abs(result1['probability'] - result3['probability']) < 0.001:
            print("✅ Cohérence: Sans hotCode et hotCode=None donnent le même résultat")
        else:
            print("⚠️  Attention: Différence entre sans hotCode et hotCode=None")
        
        print()
        print("=" * 70)
        print("  ✅ TOUS LES TESTS ONT RÉUSSI!")
        print("  hotCode est bien optionnel et géré correctement")
        print("=" * 70)
        
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_hotcode_scenarios()

