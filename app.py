from flask import Flask, render_template, request, session, redirect, url_for, jsonify
from datetime import datetime
import random
import os
import subprocess
import signal
import logging
import threading
import time
from datapreprocess_test import preprocess_capture_csv


# ==========================
# Setup logging
# ==========================
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


# ==========================
# Flask setup
# ==========================
app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# Admin credentials
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'greenleaf2025'

# ==========================
# Capture setup
# ==========================
CAPTURE_DIR = os.path.join(os.getcwd(), "test_data")
os.makedirs(CAPTURE_DIR, exist_ok=True)

INTERFACE_NUM = "8"  # ✅ Change this based on tshark -D result (Loopback or Wi-Fi)
CAPTURE_DURATION = 20  # seconds

def run_tshark_capture():
    """Background Tshark capture function"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pcap_path = os.path.join(CAPTURE_DIR, f"traffic_{timestamp}.pcapng")

    cmd = [
        "tshark",
        "-i", INTERFACE_NUM,
        "-a", f"duration:{CAPTURE_DURATION}",
        "-f", "tcp port 5000",
        "-w", pcap_path
    ]

    logger.info(f"[INFO] Starting Tshark capture → {pcap_path}")
    try:
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        logger.info(f"[INFO] ✅ Tshark capture completed: {pcap_path}")
        combine_pcaps_to_single_csv(output_csv="combined_capture.csv")
    except Exception as e:
        logger.error(f"[ERROR] Tshark failed: {e}")


   

def combine_pcaps_to_single_csv(output_csv="combined_capture.csv"):
    output_path = os.path.join(CAPTURE_DIR, output_csv)

    # Write header only once
    #with open(output_path, "w") as out_f:
        #out_f.write("pcap_file,frame_time,ip_src,tcp_srcport,ip_dst,tcp_dstport,http_method,http_uri,http_code,http_length\n")

    # Process each pcapng
    for filename in os.listdir(CAPTURE_DIR):
        if filename.endswith(".pcapng"):
            pcap_path = os.path.join(CAPTURE_DIR, filename)
            cmd = [
                "tshark",
                "-r", pcap_path,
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


            # Append output to combined CSV with pcap filename in first column
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.stdout:
                with open(output_path, "a") as out_f:
                    for line in result.stdout.splitlines():
                        out_f.write(f"{filename},{line}\n")

    logger.info(f"✅ All pcapng files combined into: {output_csv}")

    # Optional: preprocess CSV if you have a function
    combined_csv_path = os.path.join(CAPTURE_DIR, output_csv)
    cleaned_csv_path = os.path.join(CAPTURE_DIR, "cleaned_capture_data.csv")
    preprocess_capture_csv(combined_csv_path, cleaned_csv_path)
    
    
   



# ==========================
# Plants data
# ==========================
plants = [
    {
        'id': 'aloe-vera',
        'name': 'Aloe Vera',
        'botanical_name': 'Aloe barbadensis miller',
        'price': 199,
        'image': '/static/images/aloe-vera-plant-in-pot.jpg',
        'description': 'Healing succulent, great for skin and air purification.',
        'full_description': 'Aloe Vera is a versatile succulent plant known for its healing properties. It thrives in bright, indirect light and requires minimal watering. Perfect for beginners and adds a modern touch to any space.',
        'benefits': [
            'Natural skin healing properties',
            'Excellent air purifier',
            'Low maintenance and drought tolerant',
            'Medicinal uses for burns and cuts',
            'Decorative and modern appearance',
        ],
    },
    {
        'id': 'snake-plant',
        'name': 'Snake Plant',
        'botanical_name': 'Sansevieria trifasciata',
        'price': 249,
        'image': '/static/images/snake-plant-sansevieria-in-pot.jpg',
        'description': 'Hardy plant that purifies air, perfect for bedrooms.',
        'full_description': 'Snake Plant is one of the most resilient houseplants available. It can survive in low light conditions and requires minimal watering. Known for its air-purifying abilities, it removes toxins like formaldehyde and benzene.',
        'benefits': [
            'Removes toxins from air',
            'Survives in low light conditions',
            'Requires minimal watering',
            'Oxygen booster at night',
            'Perfect for bedrooms and offices',
        ],
    },
    {
        'id': 'money-plant',
        'name': 'Money Plant',
        'botanical_name': 'Epipremnum aureum',
        'price': 179,
        'image': '/static/images/money-plant-pothos-in-pot.jpg',
        'description': 'Symbol of good luck and wealth, low maintenance.',
        'full_description': 'Money Plant, also known as Pothos, is a trailing vine plant that brings prosperity and good fortune. It\'s incredibly easy to care for and can adapt to various light conditions. Great for hanging baskets or shelves.',
        'benefits': [
            'Symbol of good luck and prosperity',
            'Improves air quality',
            'Easy to propagate',
            'Adapts to various light conditions',
            'Perfect for hanging baskets',
        ],
    },
    {
        'id': 'peace-lily',
        'name': 'Peace Lily',
        'botanical_name': 'Spathiphyllum wallisii',
        'price': 299,
        'image': '/static/images/peace-lily-white-flowers-in-pot.jpg',
        'description': 'Elegant plant that cleans air and thrives indoors.',
        'full_description': 'Peace Lily is an elegant flowering plant with beautiful white blooms. It\'s excellent at removing mold spores and other toxins from the air. The plant will droop when thirsty, making watering easy.',
        'benefits': [
            'Removes mold spores and toxins',
            'Beautiful white flowers',
            'Thrives in low to medium light',
            'Indicates when it needs water',
            'Elegant and sophisticated appearance',
        ],
    },
    {
        'id': 'areca-palm',
        'name': 'Areca Palm',
        'botanical_name': 'Dypsis lutescens',
        'price': 349,
        'image': '/static/images/areca-palm-tropical-plant-in-pot.jpg',
        'description': 'Adds tropical touch, excellent air purifier.',
        'full_description': 'Areca Palm brings a tropical vibe to any space. It\'s one of the most effective air-purifying plants and adds humidity to the environment. Perfect for creating a lush, green corner in your home.',
        'benefits': [
            'Excellent air purifier',
            'Adds humidity to the air',
            'Creates tropical atmosphere',
            'Removes formaldehyde and xylene',
            'Lush green foliage',
        ],
    },
    {
        'id': 'tulsi',
        'name': 'Tulsi',
        'botanical_name': 'Ocimum tenuiflorum',
        'price': 99,
        'image': '/static/images/tulsi-holy-basil-plant-in-pot.jpg',
        'description': 'Medicinal herb with spiritual and health benefits.',
        'full_description': 'Tulsi, also known as Holy Basil, is a sacred herb in Indian culture. It has numerous medicinal properties and is used in traditional medicine. Easy to grow and perfect for kitchen gardens.',
        'benefits': [
            'Medicinal and healing properties',
            'Spiritual significance',
            'Easy to grow',
            'Perfect for tea and cooking',
            'Boosts immunity',
        ],
    },
    {
        'id': 'spider-plant',
        'name': 'Spider Plant',
        'botanical_name': 'Chlorophytum comosum',
        'price': 159,
        'image': '/static/images/spider-plant-with-babies-in-pot.jpg',
        'description': 'Decorative, removes toxins like carbon monoxide.',
        'full_description': 'Spider Plant is a decorative plant with long, arching leaves. It\'s incredibly easy to care for and produces baby plants that can be propagated. Excellent at removing toxins from the air.',
        'benefits': [
            'Filters indoor air effectively',
            'Easy propagation',
            'Decorative appearance',
            'Removes carbon monoxide',
            'Perfect for beginners',
        ],
    },
    {
        'id': 'jade-plant',
        'name': 'Jade Plant',
        'botanical_name': 'Crassula ovata',
        'price': 229,
        'image': '/static/images/jade-plant-succulent-in-pot.jpg',
        'description': 'Attractive succulent that brings positivity and prosperity.',
        'full_description': 'Jade Plant is a beautiful succulent known for bringing prosperity and good fortune. It has thick, fleshy leaves and can live for many years. Perfect for desks and shelves.',
        'benefits': [
            'Brings prosperity and good fortune',
            'Long-lived succulent',
            'Low maintenance',
            'Beautiful appearance',
            'Perfect for desks and shelves',
        ],
    },
]

# ==========================
# Flask Frontend Routes
# ==========================

@app.route('/')
def home():
    """Home page that also triggers Tshark capture automatically"""
    # Start Tshark in background thread
    logger.info("[INFO] Auto-starting Tshark capture from home page...")
    capture_thread = threading.Thread(target=run_tshark_capture, daemon=True)
    capture_thread.start()
    return render_template('index.html', plants=plants)

@app.route('/plant/<plant_id>')
def plant_details(plant_id):
    plant = next((p for p in plants if p['id'] == plant_id), None)
    if not plant:
        return render_template('404.html'), 404

    plant_api_url = url_for('plant_details', plant_id=plant_id, _external=True)

    # Safe logging
    try:
        logger.info(f"API generated for plant: {plant_id}")
        logger.info(f"Full URL: {plant_api_url}")
    except OSError:
        pass

    return render_template('plant_details.html', plant=plant)


@app.route('/dashboard/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['authenticated'] = True
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials')

    return render_template('login.html')



@app.route('/dashboard')
def dashboard():
    if not session.get('authenticated'):
        return redirect(url_for('login'))
    return render_template('dashboard.html')


@app.route('/dashboard/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


# ==========================
# API Endpoints
# ==========================
@app.route("/api/products", methods=['GET'])
def get_products():
    return jsonify({"products": ["p1", "p2", "p3"]})


@app.route("/api/login", methods=['GET'])
def get_users():
    return jsonify({"users": ["alice", "bob", "carol"]})


@app.route("/api/feedback", methods=['POST'])
def create_feedback():
    data = request.json
    return jsonify({"status": "ok", "order": data})


@app.route("/internal/secret", methods=['GET'])
def internal_secret():
    return jsonify({"secret": True, "uptime": random.random()})


@app.route("/debug/info", methods=['POST'])
def debug_info():
    data = request.json
    return jsonify({"debug": True, "received": data})


@app.route("/admin/delete", methods=['POST'])
def admin_delete():
    data = request.json
    return jsonify({"deleted_id": data.get("id", None)})


@app.route("/detect_api", methods=['POST'])
def detect_api():
    api_payload = request.json
    result = random.choice(["Shadow API detected", "Safe API"])
    return jsonify({"result": result})


@app.route("/api/plant/<plant_id>", methods=['GET'])
def plant_api_dynamic(plant_id):
    plant = next((p for p in plants if p['id'] == plant_id), None)
    if not plant:
        return jsonify({"error": "Plant not found"}), 404

    try:
        logger.info(f"API generated on-demand for {plant['name']}")
    except OSError:
        pass

    return jsonify({
        "plant_id": plant['id'],
        "name": plant['name'],
        "description": plant['description'],
        "price": plant['price'],
        "timestamp": datetime.now().isoformat()
    })



# ==========================
# Run Flask app
# ==========================
if __name__ == '__main__':
    app.run(debug=True)
