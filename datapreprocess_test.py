import pandas as pd
import os

def preprocess_capture_csv(input_csv, output_csv):
    """
    Clean combined CSV and keep only meaningful HTTP request/response rows.
    Logic similar to cleaned_unlabeled_http_dataset example.
    """
     # ✅ Step 0: Read CSV and remove extra header rows that appear in the middle
    df = pd.read_csv(input_csv)
    
    # Detect and remove repeated headers
    if 'tcp.srcport' in df.columns:
        df = df[df['tcp.srcport'] != 'tcp.srcport']

    # ✅ Step 1: Keep only relevant columns
    df = df[[
        'ip.src', 'ip.dst', 'tcp.srcport', 'tcp.dstport',
        'http.request.method', 'http.request.uri',
        'http.response.code', 'http.content_length'
    ]]

    # ✅ Step 2: Fill empty values with 0
    df = df.fillna(0)

    # ✅ Step 3: Feature engineering
    df['uri_length'] = df['http.request.uri'].astype(str).apply(len)
    df['is_admin'] = df['http.request.uri'].astype(str).apply(lambda x: 1 if 'admin' in x.lower() else 0)
    df['is_api'] = df['http.request.uri'].astype(str).apply(lambda x: 1 if '/api/' in x.lower() else 0)

    # ✅ Step 4: Convert response code and content length to numeric
    df['http.response.code'] = pd.to_numeric(df['http.response.code'], errors='coerce').fillna(0)
    df['http.content_length'] = pd.to_numeric(df['http.content_length'], errors='coerce').fillna(0)

    # ✅ Step 5: One-hot encode HTTP method
    df = pd.get_dummies(df, columns=['http.request.method'])

    # ✅ Step 6: Drop non-numeric columns
    df = df.drop(columns=['ip.src', 'ip.dst', 'http.request.uri'])

    # ✅ Step 7: Save cleaned CSV
    df.to_csv(output_csv, index=False)

    print(f"✅ Cleaned CSV generated: {output_csv}")
    print("Final features:", list(df.columns))

# =========================
# Optional: Run as script
# =========================
if __name__ == "__main__":
    input_csv = "test_data/combined_capture.csv"
    output_csv = "test_data/cleaned_capture_data.csv"
    preprocess_capture_csv(input_csv, output_csv)
