import pandas as pd


df = pd.read_csv("captures/new_http_dataset.csv")


df = df[[
    'ip.src', 'ip.dst', 'tcp.srcport', 'tcp.dstport',
    'http.request.method', 'http.request.uri',
    'http.response.code', 'http.content_length'
]]


df = df.fillna(0)


df = pd.get_dummies(df, columns=['http.request.method'])


df['uri_length'] = df['http.request.uri'].astype(str).apply(len)
df['is_admin'] = df['http.request.uri'].astype(str).apply(lambda x: 1 if 'admin' in x.lower() else 0)
df['is_api'] = df['http.request.uri'].astype(str).apply(lambda x: 1 if '/api/' in x.lower() else 0)


df['http.response.code'] = pd.to_numeric(df['http.response.code'], errors='coerce').fillna(0)
df['http.content_length'] = pd.to_numeric(df['http.content_length'], errors='coerce').fillna(0)


df = df.drop(columns=['ip.src', 'ip.dst', 'http.request.uri'])


df.to_csv("cleaned_unlabeled_http_dataset.csv", index=False)

print("✅ Clean unlabeled dataset saved as cleaned_unlabeled_http_dataset.csv")
print(f"Final features: {list(df.columns)}")
