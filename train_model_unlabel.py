import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
import matplotlib.pyplot as plt
import os


DATA_FILE = "cleaned_unlabeled_http_dataset.csv"
MODEL_FOLDER = "models"
os.makedirs(MODEL_FOLDER, exist_ok=True)


df = pd.read_csv(DATA_FILE)

print(" Dataset loaded successfully!")
print("Shape:", df.shape)
print("Columns:", list(df.columns))


contamination_rate = 0.10  
iso = IsolationForest(
    n_estimators=200,
    contamination=contamination_rate,
    random_state=42
)
iso.fit(df)


df['anomaly'] = iso.predict(df)


df['anomaly_label'] = df['anomaly'].map({1: 'Normal', -1: 'Shadow/API Attack'})


counts = df['anomaly_label'].value_counts()
normal_count = counts.get('Normal', 0)
anomaly_count = counts.get('Shadow/API Attack', 0)
total = len(df)
detected_ratio = anomaly_count / total

print("\n Detection Summary:")
print(counts)
print(f"\n Detected anomaly ratio: {detected_ratio*100:.2f}%")
print(f" Expected contamination: {contamination_rate*100:.2f}%")


if abs(detected_ratio - contamination_rate) <= 0.02:
    print(" Model trained properly: Detected ratio matches contamination setting!")
else:
    print(" Model may need tuning: Detected ratio deviates from expected contamination.")


model_path = os.path.join(MODEL_FOLDER, "unsupervised_isolationforest_model.pkl")
joblib.dump(iso, model_path)
print(f"\n Trained Isolation Forest model saved as: {model_path}")


df.to_csv("unsupervised_isolationforest_results.csv", index=False)
print(" Results saved as unsupervised_isolationforest_results.csv")


plt.figure(figsize=(6,4))
df['anomaly_label'].value_counts().plot(kind='bar', color=['skyblue', 'salmon'])
plt.title("Normal vs Shadow API (Detected by Isolation Forest)")
plt.ylabel("Count")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("isolationforest_detection_summary.png")
print("Chart saved as isolationforest_detection_summary.png")
