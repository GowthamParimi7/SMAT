"""
ML Model Trainer for SMAT – Smart Medical Assistant
====================================================
Run this script ONCE to train the RandomForestClassifier and save
the model + metadata to the ml_model/ directory.

Usage:
    python ml_model/train.py
"""
import os
import sys
import json
import numpy as np
import joblib

# Add project root to path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.db import query_db

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score


OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ml_model')

# ── Disease → symptom mapping (mirrors seed.sql) ────────────────────────────
TRAINING_DATA = {
    "Common Cold": ["sneezing","runny_nose","sore_throat","cough","mild_fever","headache","fatigue"],
    "Influenza": ["high_fever","chills","body_aches","fatigue","cough","headache","sore_throat","runny_nose"],
    "COVID-19": ["fever","cough","fatigue","loss_of_smell","loss_of_taste","shortness_of_breath","body_aches","headache"],
    "Pneumonia": ["high_fever","chills","chest_pain","shortness_of_breath","cough","fatigue","sweating"],
    "Bronchitis": ["cough","chest_pain","fatigue","mild_fever","shortness_of_breath","sore_throat","runny_nose"],
    "Asthma": ["shortness_of_breath","wheezing","chest_tightness","cough","fatigue"],
    "Tuberculosis": ["persistent_cough","night_sweats","weight_loss","fatigue","fever","chest_pain","coughing_blood"],
    "Dengue Fever": ["high_fever","severe_headache","joint_pain","muscle_pain","rash","nausea","vomiting","eye_pain"],
    "Malaria": ["high_fever","chills","sweating","headache","nausea","vomiting","muscle_pain","fatigue"],
    "Typhoid": ["high_fever","abdominal_pain","diarrhea","nausea","headache","fatigue","loss_of_appetite","constipation"],
    "Gastroenteritis": ["nausea","vomiting","diarrhea","abdominal_pain","cramps","mild_fever","dehydration"],
    "Appendicitis": ["abdominal_pain","nausea","vomiting","fever","loss_of_appetite","bloating"],
    "Peptic Ulcer Disease": ["abdominal_pain","nausea","vomiting","bloating","loss_of_appetite","heartburn","black_stools"],
    "Jaundice": ["yellowing_of_skin","yellowing_of_eyes","dark_urine","fatigue","abdominal_pain","nausea","pale_stools"],
    "Hepatitis": ["fatigue","nausea","vomiting","abdominal_pain","yellowing_of_skin","yellowing_of_eyes","dark_urine","joint_pain"],
    "Hypertension": ["headache","dizziness","blurred_vision","chest_pain","shortness_of_breath","nosebleed"],
    "Heart Attack": ["chest_pain","shortness_of_breath","sweating","nausea","arm_pain","jaw_pain","dizziness","fatigue"],
    "Diabetes": ["frequent_urination","excessive_thirst","weight_loss","blurred_vision","fatigue","slow_healing","frequent_infections","tingling"],
    "Anemia": ["fatigue","pale_skin","shortness_of_breath","dizziness","cold_hands","headache","brittle_nails","irregular_heartbeat"],
    "Allergic Rhinitis": ["sneezing","runny_nose","itchy_eyes","nasal_congestion","watery_eyes","itchy_skin","mild_fever"],
    "Urinary Tract Infection": ["frequent_urination","burning_urination","cloudy_urine","pelvic_pain","strong_odor_urine","mild_fever","back_pain"],
    "Kidney Stones": ["severe_back_pain","blood_in_urine","frequent_urination","nausea","vomiting","burning_urination","fever"],
    "Migraine": ["severe_headache","nausea","vomiting","light_sensitivity","sound_sensitivity","blurred_vision","dizziness"],
    "Arthritis": ["joint_pain","joint_stiffness","swelling","limited_range_of_motion","fatigue","redness","warmth"],
    "Thyroid Disorders": ["weight_changes","fatigue","hair_loss","cold_intolerance","dry_skin","constipation","irregular_heartbeat","mood_changes"],
    "Chickenpox": ["itchy_rash","fever","fatigue","headache","loss_of_appetite","blisters"],
    "Measles": ["high_fever","rash","runny_nose","cough","red_eyes","koplik_spots","sensitivity_to_light"],
    "Scabies": ["itchy_skin","rash","skin_burrows","sores","redness"],
    "Psoriasis": ["red_patches","silvery_scales","itchy_skin","dry_skin","joint_pain","nail_changes"],
    "Conjunctivitis": ["red_eyes","eye_discharge","itchy_eyes","watery_eyes","swollen_eyelids","blurred_vision"],
}

# Augment each disease with variants so the model gets enough samples
def augment(symptoms, n_samples=80, drop_rate=0.2):
    """Generate augmented training samples by randomly dropping some symptoms."""
    samples = []
    rng = np.random.default_rng(42)
    for _ in range(n_samples):
        kept = [s for s in symptoms if rng.random() > drop_rate]
        if not kept:
            kept = symptoms[:2]
        samples.append(kept)
    return samples


def build_dataset():
    all_symptoms = sorted({s for symptoms in TRAINING_DATA.values() for s in symptoms})
    X, y = [], []
    for disease, symptoms in TRAINING_DATA.items():
        for sample in augment(symptoms):
            vec = [1 if s in sample else 0 for s in all_symptoms]
            X.append(vec)
            y.append(disease)
    return np.array(X), np.array(y), all_symptoms


def train():
    print("Building training dataset ...")
    X, y, all_symptoms = build_dataset()
    print(f"  Diseases : {len(TRAINING_DATA)}")
    print(f"  Symptoms : {len(all_symptoms)}")
    print(f"  Samples  : {len(X)}")

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.15, random_state=42)

    print("\nTraining RandomForestClassifier ...")
    clf = RandomForestClassifier(n_estimators=200, max_depth=None, random_state=42, n_jobs=-1)
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    acc    = accuracy_score(y_test, y_pred)
    print(f"  Accuracy : {acc * 100:.1f}%")
    print(classification_report(y_test, y_pred, zero_division=0))

    # Save model and metadata
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    model_path = os.path.join(OUTPUT_DIR, 'disease_model.pkl')
    meta_path  = os.path.join(OUTPUT_DIR, 'model_meta.pkl')

    joblib.dump(clf, model_path)
    joblib.dump({'symptoms': all_symptoms, 'diseases': list(clf.classes_)}, meta_path)
    print(f"\n✓ Model saved   : {model_path}")
    print(f"✓ Metadata saved: {meta_path}")
    print("\nTraining completed successfully!")


if __name__ == '__main__':
    train()
