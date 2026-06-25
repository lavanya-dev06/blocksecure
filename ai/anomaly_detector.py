import os
import json
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env")


# ── Feature extraction ────────────────────────────────────────

def extract_features(access_log):
    """
    Convert raw access log into ML features
    Features:
        - hour of day (0-23)
        - day of week (0-6)
        - access frequency (accesses per hour)
        - failed attempts ratio
        - unique files accessed
        - time since last access (minutes)
    """
    hour = access_log["hour"]
    day_of_week = access_log["day_of_week"]
    access_frequency = access_log["access_frequency"]
    failed_ratio = access_log["failed_attempts"] / max(access_log["total_attempts"], 1)
    unique_files = access_log["unique_files"]
    time_since_last = access_log["time_since_last_access"]

    return [
        hour,
        day_of_week,
        access_frequency,
        failed_ratio,
        unique_files,
        time_since_last
    ]


# ── Training data generation ──────────────────────────────────

def generate_normal_behavior(n_samples=500):
    """Generate normal access pattern data for training"""
    data = []
    for _ in range(n_samples):
        # Normal behavior: business hours, low failure rate
        log = {
            "hour": random.randint(8, 18),           # business hours
            "day_of_week": random.randint(0, 4),     # weekdays
            "access_frequency": random.uniform(1, 10),
            "failed_attempts": random.randint(0, 1),
            "total_attempts": random.randint(5, 20),
            "unique_files": random.randint(1, 5),
            "time_since_last_access": random.uniform(30, 480),
        }
        data.append(extract_features(log))
    return data


def generate_anomalous_behavior(n_samples=50):
    """Generate anomalous access pattern data"""
    data = []
    for _ in range(n_samples):
        anomaly_type = random.choice([
            "late_night",
            "high_frequency",
            "many_failures",
            "mass_access"
        ])

        if anomaly_type == "late_night":
            log = {
                "hour": random.choice([0, 1, 2, 3, 4, 23]),
                "day_of_week": random.randint(0, 6),
                "access_frequency": random.uniform(1, 5),
                "failed_attempts": random.randint(0, 2),
                "total_attempts": random.randint(1, 10),
                "unique_files": random.randint(1, 3),
                "time_since_last_access": random.uniform(1, 30),
            }
        elif anomaly_type == "high_frequency":
            log = {
                "hour": random.randint(0, 23),
                "day_of_week": random.randint(0, 6),
                "access_frequency": random.uniform(50, 200),
                "failed_attempts": random.randint(0, 5),
                "total_attempts": random.randint(50, 200),
                "unique_files": random.randint(1, 10),
                "time_since_last_access": random.uniform(0, 5),
            }
        elif anomaly_type == "many_failures":
            log = {
                "hour": random.randint(0, 23),
                "day_of_week": random.randint(0, 6),
                "access_frequency": random.uniform(10, 50),
                "failed_attempts": random.randint(20, 50),
                "total_attempts": random.randint(20, 50),
                "unique_files": random.randint(1, 5),
                "time_since_last_access": random.uniform(0, 10),
            }
        else:  # mass_access
            log = {
                "hour": random.randint(0, 23),
                "day_of_week": random.randint(0, 6),
                "access_frequency": random.uniform(20, 100),
                "failed_attempts": random.randint(0, 5),
                "total_attempts": random.randint(50, 200),
                "unique_files": random.randint(20, 50),
                "time_since_last_access": random.uniform(0, 2),
            }

        data.append(extract_features(log))
    return data


# ── Model training ────────────────────────────────────────────

def train_model():
    """Train the Isolation Forest anomaly detection model"""
    print("Generating training data...")
    normal_data = generate_normal_behavior(500)
    anomaly_data = generate_anomalous_behavior(50)

    # Combine and scale
    all_data = normal_data + anomaly_data
    X = np.array(all_data)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Train Isolation Forest
    print("Training Isolation Forest model...")
    model = IsolationForest(
        n_estimators=100,
        contamination=0.1,
        random_state=42
    )
    model.fit(X_scaled)

    # Save model and scaler
    os.makedirs("models", exist_ok=True)
    joblib.dump(model, "models/anomaly_model.pkl")
    joblib.dump(scaler, "models/scaler.pkl")
    print("Model trained and saved ✅")
    return model, scaler


def load_model():
    """Load trained model and scaler"""
    if not os.path.exists("models/anomaly_model.pkl"):
        print("No model found — training new model...")
        return train_model()

    model = joblib.load("models/anomaly_model.pkl")
    scaler = joblib.load("models/scaler.pkl")
    print("Model loaded ✅")
    return model, scaler


# ── Anomaly detection ─────────────────────────────────────────

def detect_anomaly(access_log, model, scaler):
    """
    Detect if an access attempt is anomalous
    Returns: (is_anomaly, confidence_score, reason)
    """
    features = extract_features(access_log)
    X = np.array([features])
    X_scaled = scaler.transform(X)

    # Predict: -1 = anomaly, 1 = normal
    prediction = model.predict(X_scaled)[0]
    score = model.decision_function(X_scaled)[0]

    is_anomaly = bool(prediction == -1)

    # Determine reason
    reason = []
    if access_log["hour"] < 6 or access_log["hour"] > 22:
        reason.append("unusual hour")
    if access_log["access_frequency"] > 30:
        reason.append("high access frequency")
    if access_log["failed_attempts"] / max(access_log["total_attempts"], 1) > 0.5:
        reason.append("high failure rate")
    if access_log["unique_files"] > 15:
        reason.append("mass file access")
    if access_log["time_since_last_access"] < 1:
        reason.append("rapid repeated access")

    return is_anomaly, round(score, 4), reason


def monitor_access(access_log):
    """
    Main monitoring function — call this on every access attempt
    """
    model, scaler = load_model()
    is_anomaly, score, reasons = detect_anomaly(access_log, model, scaler)

    result = {
        "timestamp": datetime.now().isoformat(),
        "user_id": access_log.get("user_id", "unknown"),
        "file_id": access_log.get("file_id", "unknown"),
        "is_anomaly": is_anomaly,
        "confidence_score": score,
        "reasons": reasons,
        "action": "BLOCK" if is_anomaly else "ALLOW"
    }

    # Log the result
    os.makedirs("logs", exist_ok=True)
    log_path = "logs/access_log.json"
    logs = []
    if os.path.exists(log_path):
        with open(log_path, "r") as f:
            logs = json.load(f)
    logs.append(result)
    with open(log_path, "w") as f:
        json.dump(logs, f, indent=2)

    # Print result
    status = "🚨 ANOMALY DETECTED" if is_anomaly else "✅ NORMAL ACCESS"
    print(f"\n{status}")
    print(f"User: {result['user_id']} | File: {result['file_id']}")
    print(f"Action: {result['action']}")
    if reasons:
        print(f"Reasons: {', '.join(reasons)}")
    print(f"Score: {score}")

    return result


# ── Main test ─────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== BlockSecure AI Anomaly Detection ===\n")

    # Train model
    train_model()

    print("\n--- Testing Normal Access ---")
    normal_log = {
        "user_id": "doctor_001",
        "file_id": 1,
        "hour": 10,
        "day_of_week": 1,
        "access_frequency": 3,
        "failed_attempts": 0,
        "total_attempts": 5,
        "unique_files": 2,
        "time_since_last_access": 120,
    }
    monitor_access(normal_log)

    print("\n--- Testing Late Night Attack ---")
    late_night_log = {
        "user_id": "attacker_001",
        "file_id": 1,
        "hour": 3,
        "day_of_week": 6,
        "access_frequency": 80,
        "failed_attempts": 15,
        "total_attempts": 20,
        "unique_files": 30,
        "time_since_last_access": 0.5,
    }
    monitor_access(late_night_log)

    print("\n--- Testing Brute Force Attack ---")
    brute_force_log = {
        "user_id": "attacker_002",
        "file_id": 1,
        "hour": 14,
        "day_of_week": 2,
        "access_frequency": 150,
        "failed_attempts": 45,
        "total_attempts": 50,
        "unique_files": 1,
        "time_since_last_access": 0.1,
    }
    monitor_access(brute_force_log)

    print("\n--- Testing Mass File Access ---")
    mass_access_log = {
        "user_id": "attacker_003",
        "file_id": 1,
        "hour": 2,
        "day_of_week": 6,
        "access_frequency": 100,
        "failed_attempts": 2,
        "total_attempts": 100,
        "unique_files": 45,
        "time_since_last_access": 0.2,
    }
    monitor_access(mass_access_log)

    print("\n=== Phase 6 Complete! AI module working ✅ ===")