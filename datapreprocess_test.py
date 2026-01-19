import pandas as pd
import numpy as np

def preprocess_capture_csv(input_csv, output_csv):
    """
    Clean combined CSV and keep only meaningful HTTP request/response rows.
    Normalize TCP source ports based on training distribution to prevent false anomalies.
    """
    
    df = pd.read_csv(input_csv)
    if 'tcp.srcport' in df.columns:
        df = df[df['tcp.srcport'] != 'tcp.srcport']

    
    df = df[[
        'ip.src', 'ip.dst', 'tcp.srcport', 'tcp.dstport',
        'http.request.method', 'http.request.uri',
        'http.response.code', 'http.content_length'
    ]]

    
    df = df.fillna(0)

    
    df['uri_length'] = df['http.request.uri'].astype(str).apply(len)
    df['is_admin'] = df['http.request.uri'].astype(str).apply(lambda x: 1 if 'admin' in x.lower() else 0)
    df['is_api'] = df['http.request.uri'].astype(str).apply(lambda x: 1 if '/api/' in x.lower() else 0)

    
    df['http.response.code'] = pd.to_numeric(df['http.response.code'], errors='coerce').fillna(0)
    df['http.content_length'] = pd.to_numeric(df['http.content_length'], errors='coerce').fillna(0)

   
    
    df = pd.get_dummies(df, columns=['http.request.method'])


    for col in ['http.request.method_0', 'http.request.method_GET', 'http.request.method_POST']:
        if col not in df.columns:
         df[col] = False  
        else:
        
            df[col] = df[col].astype(bool)


    
    df = df.drop(columns=['ip.src', 'ip.dst', 'http.request.uri'])

    
    expected_columns = [
        'tcp.srcport', 'tcp.dstport', 'http.response.code', 'http.content_length',
        'http.request.method_0', 'http.request.method_GET', 'http.request.method_POST',
        'uri_length', 'is_admin', 'is_api'
    ]
    for col in expected_columns:
        if col not in df.columns:
            df[col] = 0

    df = df[expected_columns]

    
    df.to_csv(output_csv, index=False)
    print(f"✅ Cleaned CSV generated: {output_csv}")
    print("Final features:", list(df.columns))
