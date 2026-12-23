"""
Database Inspection Utility
Run this anytime to check your database connection, users, and prediction records:
    python check_db.py
"""
import os
import sys

# Ensure root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.database.db import init_db
from backend.models.user import User
from backend.models.prediction import PredictionHistory

def inspect_database():
    print("=" * 60)
    print("           DISEASE PREDICTION SYSTEM - DATABASE CHECK")
    print("=" * 60)
    
    init_db()
    
    print("\n" + "-" * 40)
    print(" 1. REGISTERED USERS")
    print("-" * 40)
    user_count = User.objects.count()
    print(f"Total Users Found: {user_count}\n")
    
    if user_count == 0:
        print("  (No users registered yet)")
    else:
        for idx, u in enumerate(User.objects(), 1):
            created = u.date_created.strftime('%Y-%m-%d %H:%M') if hasattr(u, 'date_created') and u.date_created else 'N/A'
            print(f"  [{idx}] Username : {u.username}")
            print(f"      Email    : {u.email}")
            print(f"      Role     : {u.role}")
            print(f"      Created  : {created}")
            print()

    print("-" * 40)
    print(" 2. RECENT PREDICTION HISTORY")
    print("-" * 40)
    pred_count = PredictionHistory.objects.count()
    print(f"Total Prediction Records: {pred_count}\n")
    
    if pred_count == 0:
        print("  (No predictions recorded yet)")
    else:
        for idx, h in enumerate(PredictionHistory.objects.order_by('-date_predicted')[:10], 1):
            pat_name = h.patient_info.name if h.patient_info else "Unknown"
            age = getattr(h.patient_info, 'age', 'N/A')
            gender = getattr(h.patient_info, 'gender', 'N/A')
            date_str = h.date_predicted.strftime('%Y-%m-%d %H:%M') if h.date_predicted else 'N/A'
            
            top_disease = "N/A"
            top_prob = "N/A"
            if h.prediction_results and h.prediction_results.top_predictions:
                top_disease = list(h.prediction_results.top_predictions.keys())[0]
                top_prob = f"{list(h.prediction_results.top_predictions.values())[0]}%"
                
            print(f"  [{idx}] Patient  : {pat_name} ({age} yrs, {gender})")
            print(f"      Result   : {top_disease} ({top_prob})")
            print(f"      Date     : {date_str}")
            print()
            
    print("=" * 60)
    print("Database inspection complete.")
    print("=" * 60)

if __name__ == '__main__':
    inspect_database()
