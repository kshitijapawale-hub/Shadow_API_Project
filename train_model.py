# train_model_hybrid_realistic.py

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.ensemble import IsolationForest
import joblib
import os

# --- Paths ---
DATA_FILE = "cleaned_http_dataset_modified.csv"  # must include 'label' column
MODEL_FOLDER = "models"
os.makedirs(MODEL_FOLDER, exist_ok=True)

# --- Load dataset ---
df = pd.read_csv(DATA_FILE)
print(f"[INFO] Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")

# --- Features ---
features = [
    "tcp.srcport",
    "tcp.dstport",
    "http.response.code",
    "http.content_length",
    "http.request.method_0",
    "http.request.method_GET",
    "http.request.method_POST",
    "uri_length",
    "is_admin",
    "is_api"
]

# Convert boolean TRUE/FALSE to numeric 1/0
bool_cols = ["http.request.method_0", "http.request.method_GET", "http.request.method_POST"]
for col in bool_cols:
    df[col] = df[col].apply(lambda x: 1 if str(x).upper() == "TRUE" else 0)

# Prepare X and y
X = df[features].apply(pd.to_numeric, errors="coerce").fillna(0)
y = df['label'].astype(int)  # 1 = anomaly, 0 = normal

# --- Standardize ---
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# --- Train/test split ---
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, stratify=y, random_state=42
)
print(f"[INFO] Training on {len(X_train)} samples, testing on {len(X_test)} samples")

# --- Step 1: Fit Isolation Forest on training data ---
if_model = IsolationForest(n_estimators=200, contamination=0.20, random_state=42)
if_model.fit(X_train)

# Use Isolation Forest prediction as an additional feature
# -1 = anomaly → 1, 1 = normal → 0
train_if_flag = np.where(if_model.predict(X_train) == -1, 1, 0).reshape(-1,1)
test_if_flag = np.where(if_model.predict(X_test) == -1, 1, 0).reshape(-1,1)

X_train_hybrid = np.hstack([X_train, train_if_flag])
X_test_hybrid = np.hstack([X_test, test_if_flag])

# --- Step 2: Random Forest with class balancing ---
rf_model = RandomForestClassifier(n_estimators=200, random_state=42, class_weight="balanced")
rf_model.fit(X_train_hybrid, y_train)
rf_preds = rf_model.predict(X_test_hybrid)
joblib.dump(rf_model, os.path.join(MODEL_FOLDER, "hybrid_rf_model.pkl"))

# --- Step 3: XGBoost with scale_pos_weight ---
# compute scale_pos_weight = (#normal)/(#anomaly) in training
pos_weight = np.sum(y_train == 0) / np.sum(y_train == 1)
xgb_model = XGBClassifier(n_estimators=200, use_label_encoder=False, eval_metric='logloss', random_state=42, scale_pos_weight=pos_weight)
xgb_model.fit(X_train_hybrid, y_train)
xgb_preds = xgb_model.predict(X_test_hybrid)
joblib.dump(xgb_model, os.path.join(MODEL_FOLDER, "hybrid_xgb_model.pkl"))

# --- Metrics ---
def print_metrics(y_true, y_pred, model_name):
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred)
    rec = recall_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred)
    anomaly_count = np.sum(y_pred)
    print(f"\n[{model_name}] Metrics:")
    print(f"Accuracy: {acc*100:.2f}%")
    print(f"Precision: {prec:.2f}")
    print(f"Recall: {rec:.2f}")
    print(f"F1-score: {f1:.2f}")
    print(f"Detected {anomaly_count}/{len(y_pred)} anomalies → {anomaly_count/len(y_pred)*100:.2f}%")

print_metrics(y_test, rf_preds, "Hybrid Random Forest")
print_metrics(y_test, xgb_preds, "Hybrid XGBoost")

print("[INFO] Training complete! Models saved in 'models/' folder.")
