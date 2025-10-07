# traffic_generator.py
import requests
import random
import time
import threading

BASE_URL = "http://127.0.0.1:8000"

DOCUMENTED_ENDPOINTS = [
    ("GET", "/api/products"),
    ("GET", "/api/login"),
    ("POST", "/api/feedback"),
]

SHADOW_ENDPOINTS = [
    ("GET", "/internal/secret"),
    ("POST", "/debug/info"),
    ("POST", "/admin/delete"),
]

def generate_normal_traffic():
  
    for i in range(600):  # 600 normal requests
        method, endpoint = random.choice(DOCUMENTED_ENDPOINTS)
        try:
            url = f"{BASE_URL}{endpoint}"
            if method == "GET":
                response = requests.get(url)
            elif method == "POST":
                data = {"item": f"item_{i}", "qty": random.randint(1, 5)}
                response = requests.post(url, json=data)
            print(f"[NORMAL] {method} {endpoint} -> {response.status_code}")
        except Exception as e:
            print(f"[NORMAL] Error: {e}")
        time.sleep(random.uniform(0.05, 0.2))  # fast but irregular

def generate_shadow_traffic():
   
    for i in range(400):  # 400 shadow requests
        method, endpoint = random.choice(SHADOW_ENDPOINTS)
        try:
            url = f"{BASE_URL}{endpoint}"
            if method == "GET":
                response = requests.get(url)
            elif method == "POST":
                data = {"id": random.randint(1, 50), "info": f"debug_{i}"}
                response = requests.post(url, json=data)
            print(f"[SHADOW] {method} {endpoint} -> {response.status_code}")
        except Exception as e:
            print(f"[SHADOW] Error: {e}")
        time.sleep(random.uniform(0.1, 0.3))  # still irregular but fast

def mixed_traffic_simulation():
    normal_thread = threading.Thread(target=generate_normal_traffic)
    shadow_thread = threading.Thread(target=generate_shadow_traffic)

    normal_thread.start()
    time.sleep(0.5)  # slight delay before shadow traffic starts
    shadow_thread.start()

    normal_thread.join()
    shadow_thread.join()

    print(" Traffic generation completed!")

if __name__ == "__main__":
    mixed_traffic_simulation()
