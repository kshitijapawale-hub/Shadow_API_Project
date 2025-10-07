import pandas as pd

# Step 1: Load unlabeled dataset
df = pd.read_csv("captures/new_http_dataset.csv")

# Step 2: Keep only relevant columns (no label column here)
df = df[[
    'ip.src', 'ip.dst', 'tcp.srcport', 'tcp.dstport',
    'http.request.method', 'http.request.uri',
    'http.response.code', 'http.content_length'
]]

# Step 3: Fill empty values
df = df.fillna(0)

# Step 4: Convert categorical (non-numeric) columns into numeric
# One-hot encode HTTP method (GET, POST, etc.)
df = pd.get_dummies(df, columns=['http.request.method'])

# Step 5: Feature engineering
df['uri_length'] = df['http.request.uri'].astype(str).apply(len)
df['is_admin'] = df['http.request.uri'].astype(str).apply(lambda x: 1 if 'admin' in x.lower() else 0)
df['is_api'] = df['http.request.uri'].astype(str).apply(lambda x: 1 if '/api/' in x.lower() else 0)

# Step 6: Convert response code and content length to numeric
df['http.response.code'] = pd.to_numeric(df['http.response.code'], errors='coerce').fillna(0)
df['http.content_length'] = pd.to_numeric(df['http.content_length'], errors='coerce').fillna(0)

# Step 7: Drop non-numeric columns (like URIs and IPs)
df = df.drop(columns=['ip.src', 'ip.dst', 'http.request.uri'])

# Step 8: Save the clean unlabeled dataset
df.to_csv("cleaned_unlabeled_http_dataset.csv", index=False)

print("✅ Clean unlabeled dataset saved as cleaned_unlabeled_http_dataset.csv")
print(f"Final features: {list(df.columns)}")
