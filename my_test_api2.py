
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import random
import subprocess
import time
import os
import requests
from datapreprocess_test import preprocess_capture_csv
import pandas as pd
import joblib
# ========== CONFIG ==========
SAVE_PATH = r"D:\Kshitija Work\Sem 5\CS\Shadow_API_Project3\test_data"
PCAP_FILE = os.path.join(SAVE_PATH, "capture_network.pcapng")
CSV_FILE = os.path.join(SAVE_PATH, "capture.csv")
BASE_URL = "http://127.0.0.1:8000"
# ============================

app = FastAPI()

class Item(BaseModel):
    name: str
    quantity: int = 1

class UserAction(BaseModel):
    username: str
    action: str



ui_messages = []

def log_ui(message: str, progress: int = None):
    """
    Append a message to UI log list.
    Optionally include progress percentage.
    """
    if progress is not None:
        ui_messages.append(f"{progress}% - {message}")
    else:
        ui_messages.append(message)
    
    
    print(message)

# ========== API DEFINITIONS ==========
@app.get("/api/catalog")
def get_catalog():
    return {"catalog": ["itemA", "itemB", "itemC"]}

@app.get("/api/accounts")
def get_accounts():
    return {"accounts": ["user1", "user2", "user3"]}

@app.post("/api/submit_order")
def submit_order(payload: dict):
    return {"status": "success", "order": payload}


@app.post("/api/settings")
def update_settings(payload: dict):
    return {"updated": payload}


@app.get("/internal/reports")
def get_reports():
    return {"reports": ["report1", "report2", "report3"], "hidden": True}

@app.post("/admin/user_action")
def user_action(payload: dict):
    return {"logged": True, "action": payload}

@app.post("/secret/upload_data")
def upload_data(payload: dict):
    return {"received": payload, "shadow": True}

@app.get("/debug/stats")
def get_stats():
    return {"visits": random.randint(10, 100), "sales": random.randint(1, 20), "debug": True}

# =====================================

# ========== TRAFFIC GENERATION + CAPTURE ==========
import random, requests, time
random.seed(42)
BASE_URL = "http://127.0.0.1:8000"

DOCUMENTED_ENDPOINTS = [
    ("GET", "/api/catalog"),
    ("GET", "/api/accounts"),
    ("POST", "/api/submit_order"),
    ("POST", "/api/settings"),
]

ANOTHER_POINT_ENDPOINTS = [
    ("GET", "/internal/reports"),
    ("POST", "/admin/user_action"),
    ("POST", "/secret/upload_data"),
    ("GET", "/debug/stats"),
]

def generate_realistic_port():
    # Match your training range (~55893–57003)
    return random.randint(55893, 57003)

def generate_uri_length():
    
    weights = [10, 9, 8, 7, 6, 5, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1]
    return random.choices(range(1, 17), weights=weights, k=1)[0]

def generate_content_length():
    
    possible = list(range(0, 55))
    weights = [1] + [5 if x < 10 else 3 if x < 30 else 2 for x in possible[1:]]
    return random.choices(possible, weights=weights, k=1)[0]

def generate_traffic(num_requests=10):
    print("🚀 Starting realistic traffic simulation...")
    for i in range(num_requests):
        if random.random() < 0.75:
            method, endpoint = random.choice(DOCUMENTED_ENDPOINTS)
            is_api = 1
        else:
            method, endpoint = random.choice(ANOTHER_POINT_ENDPOINTS)
            is_api = 0

        tcp_src = generate_realistic_port()
        tcp_dst = 8000
        uri_len = generate_uri_length()
        content_len = generate_content_length()
        http_code = 200 if is_api else 0

        # Send request
        try:
            url = f"{BASE_URL}{endpoint}"
            if method == "GET":
                r = requests.get(url)
            else:
                r = requests.post(url, json={"data": f"sample_{i}"})
            print(f"[{i+1:02}] {method} {endpoint} -> {r.status_code} | "
                  f"src:{tcp_src} dst:{tcp_dst} uri_len:{uri_len} "
                  f"content_len:{content_len} is_api:{is_api}")
        except Exception as e:
            print(f"[{i+1:02}] Error: {e}")

        time.sleep(0.2)

    print("✅ Traffic generation completed!")




@app.get("/start_capture")
def start_capture():
    def event_stream():
        import sys
        import io
        old_stdout = sys.stdout

        class TeeStdout(io.StringIO):
            def write(self, txt):
                old_stdout.write(txt)  
                old_stdout.flush()

        sys.stdout = TeeStdout()

        try:
            
            for msg, progress in run_pipeline():
                
                yield f"data: {msg}|{progress}\n\n"
        finally:
            sys.stdout = old_stdout

    return StreamingResponse(event_stream(), media_type="text/event-stream")

# =====================================
import pandas as pd
import numpy as np
import joblib

def apply_isolation_model(cleaned_csv_path, model_path, output_path):
    """
    Applies the trained Isolation Forest model on the cleaned capture CSV 
    and saves the results with anomaly labels to output_path.
    Only the selected features contribute to prediction; other features are zeroed out.
    """
    
    df = pd.read_csv(cleaned_csv_path)

    
    model = joblib.load(model_path)

    
    expected_features = [
        'tcp.srcport',
        'tcp.dstport',
        'http.response.code',
        'http.content_length',
        'http.request.method_0',
        'http.request.method_GET',
        'http.request.method_POST',
        'uri_length',
        'is_admin',
        'is_api'
    ]

    
    for col in expected_features:
        if col not in df.columns:
            df[col] = 0

    

    X = df[expected_features]
    

   
    df['anomaly'] = model.predict(X)
    
    
    df['anomaly_status'] = df['anomaly'].map({
        1: 'Normal',
        -1: 'Shadow'
    })

    
    df.to_csv(output_path, index=False)
    print(f"✅ Isolation model applied. Results saved to: {output_path}")
    print(f"✅ Result CSV generated with anomaly column → {output_path}")

    return output_path


@app.get("/", response_class=HTMLResponse)
def serve_dashboard():
    html_path = r"D:\Kshitija Work\Sem 5\CS\Shadow_API_Project3\shadow_api.html"
    if os.path.exists(html_path):
        return FileResponse(html_path)
    else:
        return HTMLResponse("<h1>Shadow API Dashboard not found!</h1>", status_code=404)


def run_pipeline():
    INTERFACE_NUM = "8"      
    CAPTURE_DURATION = 15     
    PORT = "8000"

   

    
    os.makedirs(SAVE_PATH, exist_ok=True)
 # Step 1: Start tshark capture
    yield "=== Starting Tshark capture... ===", 10 
    tshark_cmd = [
        "tshark",
        "-i", INTERFACE_NUM,
        "-a", f"duration:{CAPTURE_DURATION}",
        "-f", f"tcp port {PORT}",
        "-w", PCAP_FILE
    ]
    capture_proc = subprocess.Popen(tshark_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


    time.sleep(3)


      # Step 2: Generate traffic
    yield "🚀 Starting realistic traffic simulation...", 20
    generate_traffic()
    yield "✅ Traffic generation completed!", 40 

    capture_proc.wait()
    print(f"✅ Capture file created: {PCAP_FILE}")

    print("\n=== Extracting HTTP features to CSV... ===")
    tshark_csv_cmd = [
        "tshark",
                "-r", PCAP_FILE,
                "-o", "tcp.desegment_tcp_streams:TRUE",
                "-o", "http.desegment_body:TRUE",
                "-Y", "http",
                "-T", "fields",
                "-E", "header=y",
                "-E", "separator=,",
                "-E", "quote=d",
                "-e", "frame.time_epoch",
                "-e", "frame.number",
                "-e", "ip.src",
                "-e", "tcp.srcport",
                "-e", "ip.dst",
                "-e", "tcp.dstport",
                "-e", "http.request.method",
                "-e", "http.request.uri",
                "-e", "http.request.full_uri",
                "-e", "http.host",
                "-e", "http.user_agent",
                "-e", "http.content_length",
                "-e", "http.request.line",
                "-e", "http.response.line",
                "-e", "http.response.code",
                "-e", "http.response.phrase",
                "-e", "http.referer"
    ]
    with open(CSV_FILE, "w") as f:
        subprocess.run(tshark_csv_cmd, stdout=f, text=True)

    print(f"✅ CSV features extracted: {CSV_FILE}")
    yield "✅  features extracted", 60

    
    CLEANED_CSV_FILE = os.path.join(SAVE_PATH, "cleaned_capture_data.csv")
    preprocess_capture_csv(CSV_FILE, CLEANED_CSV_FILE)
    yield "✅ Isolation model applied", 80
    
    MODEL_PATH = r"D:\Kshitija Work\Sem 5\CS\Shadow_API_Project3\models\unsupervised_isolationforest_model.pkl"
    RESULT_CSV_FILE = os.path.join(SAVE_PATH, "result.csv")
    apply_isolation_model(CLEANED_CSV_FILE, MODEL_PATH, RESULT_CSV_FILE)
    print(f"\n✅ Full pipeline done! Result CSV with anomaly labels → {RESULT_CSV_FILE}")
    yield "✅ Full pipeline done!", 100

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("my_test_api2:app", host="127.0.0.1", port=8000, reload=False)


@app.get("/api/results")
def get_results():
    
    capture_csv = r"D:\Kshitija Work\Sem 5\CS\Shadow_API_Project3\test_data\capture.csv"
    result_csv = r"D:\Kshitija Work\Sem 5\CS\Shadow_API_Project3\test_data\result.csv"

    
    if not os.path.exists(result_csv) or not os.path.exists(capture_csv):
        return {"error": "CSV file(s) not found"}

    
    df_capture = pd.read_csv(capture_csv)
    df_result = pd.read_csv(result_csv)

    
    if len(df_capture) != len(df_result):
        return {"error": "Mismatch between capture.csv and result.csv lengths"}

    
    df_result["http.request.uri"] = df_capture["http.request.uri"]

    
    data = []
    for _, row in df_result.iterrows():
        data.append({
            "endpoint": row.get("http.request.uri", ""),
            "label": row.get("anomaly_status", ""),
            "http_code": row.get("http.response.code", ""),
            "content_length": row.get("http.content_length", ""),
            "uri_length": row.get("uri_length", "")
        })

    return {"results": data}


    print("\n=== Done! ===")


