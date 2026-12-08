import os
import sys
import time
import socket
import threading
import requests
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import BACKEND_HOST, BACKEND_PORT, UPLOAD_FOLDER
from ai.predict import run_leaf_prediction

app = Flask(__name__)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Priority Endpoints (Exact Hotspot IP + mDNS + Direct Rover AP)
CANDIDATE_URLS = [
    "http://172.20.60.185",
    "http://agribot.local",
    "http://192.168.4.1"
]

state_lock = threading.Lock()
active_esp32_url = None

system_state = {
    "robot_connected": False,
    "last_heartbeat": 0.0,
    "active_endpoint": "Searching...",
    "autonomous_mode": False,
    "patrol_status": "MANUAL OVERRIDE",
    "disease_alert": False,
    "sensors": {
        "soil_moisture": 0,
        "temperature": 0.0,
        "humidity": 0.0,
        "distance_cm": 999.0,
        "obstacle": False,
        "updated_at": "No data yet"
    },
    "movement": {
        "command": "stop",
        "speed": 200,
        "updated_at": time.time()
    },
    "camera": {
        "capture_requested": False,
        "latest_image": None,
        "captured_at": "None"
    },
    "prediction": None,
    "scan_history": []
}


def get_local_subnet_prefix():
    """Laptop ke current Wi-Fi hotspot ka subnet (e.g. 172.20.60) nikalta hai."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        parts = local_ip.split(".")
        if len(parts) == 4:
            return ".".join(parts[:3])
    except Exception:
        pass
    return None


def probe_url(url: str, timeout: float = 0.55):
    try:
        resp = requests.get(f"{url}/status", timeout=timeout)
        if resp.status_code == 200:
            return url, resp.json()
    except Exception:
        pass
    return None, None


def scan_subnet_for_esp32():
    """Background mein poore hotspot subnet par ESP32 ko dhoondhta hai (API block kiye bina)."""
    prefix = get_local_subnet_prefix()
    if not prefix or prefix == "192.168.4":
        return None, None

    ips = [f"http://{prefix}.{i}" for i in range(2, 255)]
    with ThreadPoolExecutor(max_workers=45) as pool:
        for found_url, data in pool.map(lambda u: probe_url(u, 0.35), ips):
            if found_url and data is not None:
                if found_url not in CANDIDATE_URLS:
                    CANDIDATE_URLS.insert(0, found_url)
                return found_url, data
    return None, None


def apply_esp32_telemetry(base_url: str, data: dict):
    global active_esp32_url
    with state_lock:
        active_esp32_url = base_url
        system_state["robot_connected"] = True
        system_state["last_heartbeat"] = time.time()
        system_state["active_endpoint"] = base_url
        system_state["sensors"] = {
            "soil_moisture": data.get("soil_moisture", 0),
            "temperature": data.get("temperature", 0.0),
            "humidity": data.get("humidity", 0.0),
            "distance_cm": data.get("distance_cm", 999.0),
            "obstacle": bool(data.get("obstacle", False)),
            "updated_at": datetime.now().strftime("%H:%M:%S")
        }
        system_state["movement"]["command"] = data.get("command", system_state["movement"]["command"])
        system_state["movement"]["speed"] = data.get("speed", system_state["movement"]["speed"])


def dispatch_drive(cmd: str, speed: int):
    global active_esp32_url
    cmd = cmd.lower().strip()
    speed = max(0, min(255, int(speed)))

    with state_lock:
        system_state["movement"] = {
            "command": cmd,
            "speed": speed,
            "updated_at": time.time()
        }
        target_url = active_esp32_url

    if target_url:
        try:
            resp = requests.get(
                f"{target_url}/control",
                params={"cmd": cmd, "speed": speed},
                timeout=0.9
            )
            if resp.status_code == 200:
                with state_lock:
                    system_state["robot_connected"] = True
                    system_state["last_heartbeat"] = time.time()
                return True
        except Exception:
            pass
    return False


def trigger_buzzer_alert():
    """Disease detect hone par ESP32 buzzer ko alert signal bhejta hai."""
    with state_lock:
        target_url = active_esp32_url
    if target_url:
        try:
            requests.get(f"{target_url}/alert", timeout=0.6)
        except Exception:
            pass


def background_rover_supervisor():
    """
    Dedicated Non-Blocking Background Worker:
    1. ESP32 telemetry sync + auto-discovery (dashboard kabhi freeze nahi hoga)
    2. Autonomous Field Patrol + Obstacle Evasion + 6s Auto-Scan Loop
    """
    global active_esp32_url
    last_subnet_scan = 0.0
    last_scan_trigger = 0.0

    while True:
        # 1. Fast Sync with Candidate URLs
        with state_lock:
            current_url = active_esp32_url

        urls_to_try = ([current_url] if current_url else []) + [
            u for u in CANDIDATE_URLS if u != current_url
        ]

        synced = False
        for url in urls_to_try:
            found_url, data = probe_url(url, timeout=0.6)
            if found_url and data is not None:
                apply_esp32_telemetry(found_url, data)
                synced = True
                break

        # 2. Background Subnet Scan (every 10s if not connected)
        if not synced and (time.time() - last_subnet_scan) >= 10.0:
            last_subnet_scan = time.time()
            found_url, data = scan_subnet_for_esp32()
            if found_url and data is not None:
                apply_esp32_telemetry(found_url, data)
                synced = True

        if not synced:
            with state_lock:
                if (time.time() - system_state["last_heartbeat"]) > 5.0:
                    system_state["robot_connected"] = False
                    active_esp32_url = None
                    system_state["active_endpoint"] = "Searching..."

        # 3. Autonomous Patrol & Auto-Scan Logic
        with state_lock:
            auto_on = system_state["autonomous_mode"]
            dis_alert = system_state["disease_alert"]
            dist = float(system_state["sensors"].get("distance_cm", 999.0))
            obs = bool(system_state["sensors"].get("obstacle", False)) or (dist <= 20.0)
            patrol_speed = int(system_state["movement"].get("speed", 180))

        if auto_on:
            if dis_alert:
                with state_lock:
                    system_state["patrol_status"] = "PAUSED — PATHOGEN ALERT"
                dispatch_drive("stop", 0)
            elif obs:
                with state_lock:
                    system_state["patrol_status"] = f"EVADING OBSTACLE ({dist:.0f} CM)"
                dispatch_drive("stop", 0)
                time.sleep(0.25)
                dispatch_drive("right", patrol_speed)
                time.sleep(0.55)
                dispatch_drive("stop", 0)
            else:
                with state_lock:
                    system_state["patrol_status"] = "AUTONOMOUS FIELD PATROL"
                dispatch_drive("forward", patrol_speed)

                if (time.time() - last_scan_trigger) >= 6.0:
                    last_scan_trigger = time.time()
                    with state_lock:
                        system_state["camera"]["capture_requested"] = True
                        system_state["patrol_status"] = "AUTO-SCANNING LEAF SPECIMEN..."

        time.sleep(0.6)


threading.Thread(target=background_rover_supervisor, daemon=True).start()


# =========================================================================
# INSTANT NON-BLOCKING REST API ENDPOINTS
# =========================================================================
@app.route("/api/health", methods=["GET"])
def api_health():
    return jsonify({"status": "online", "service": "AGRIBOT AI Zero-Freeze Backend"}), 200


@app.route("/api/sensors", methods=["GET"])
def api_sensors():
    with state_lock:
        return jsonify(dict(system_state["sensors"])), 200


@app.route("/api/move", methods=["POST"])
def api_move():
    data = request.get_json(silent=True) or {}
    cmd = data.get("command", "stop").lower()
    with state_lock:
        default_spd = system_state["movement"]["speed"]
    speed = max(0, min(255, int(data.get("speed", default_spd))))

    with state_lock:
        if system_state["autonomous_mode"]:
            system_state["autonomous_mode"] = False
            system_state["patrol_status"] = "MANUAL OVERRIDE"
        system_state["disease_alert"] = False

    threading.Thread(target=dispatch_drive, args=(cmd, speed), daemon=True).start()
    return jsonify({"status": "ok", "command": cmd, "speed": speed}), 200


@app.route("/api/autonomous", methods=["POST"])
def api_autonomous():
    data = request.get_json(silent=True) or {}
    enabled = bool(data.get("enabled", False))

    with state_lock:
        system_state["autonomous_mode"] = enabled
        system_state["disease_alert"] = False
        system_state["patrol_status"] = "AUTONOMOUS FIELD PATROL" if enabled else "MANUAL OVERRIDE"

    if not enabled:
        threading.Thread(target=dispatch_drive, args=("stop", 0), daemon=True).start()

    return jsonify({"status": "ok", "autonomous_mode": enabled}), 200


@app.route("/api/camera", methods=["GET", "POST"])
def api_camera():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        with state_lock:
            system_state["camera"]["capture_requested"] = bool(data.get("capture", True))
            req = system_state["camera"]["capture_requested"]
        return jsonify({"status": "ok", "capture_requested": req}), 200

    with state_lock:
        return jsonify({
            "capture_requested": system_state["camera"]["capture_requested"],
            "latest_image": system_state["camera"]["latest_image"]
        }), 200


@app.route("/api/predict", methods=["POST"])
def api_predict():
    image_bytes = None
    if "file" in request.files:
        image_bytes = request.files["file"].read()
    elif request.data:
        image_bytes = request.data

    if not image_bytes:
        return jsonify({"status": "error", "message": "No image data provided"}), 400

    filename = f"leaf_{int(time.time())}.jpg"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    with open(filepath, "wb") as f:
        f.write(image_bytes)

    with state_lock:
        system_state["camera"]["latest_image"] = filename
        system_state["camera"]["captured_at"] = datetime.now().strftime("%H:%M:%S")
        system_state["camera"]["capture_requested"] = False
        current_sensors = dict(system_state["sensors"])

    try:
        prediction_result = run_leaf_prediction(filepath, sensors=current_sensors)
        now_ts = datetime.now().strftime("%H:%M:%S")
        prediction_result["timestamp"] = now_ts
        is_diseased = bool(prediction_result.get("is_diseased", False))

        with state_lock:
            system_state["prediction"] = prediction_result
            system_state["disease_alert"] = is_diseased
            system_state["scan_history"].insert(0, {
                "Time": now_ts,
                "Plant": prediction_result.get("plant_name", "Unknown"),
                "Diagnosis": prediction_result.get("disease", prediction_result.get("disease_name", "N/A")),
                "Severity": prediction_result.get("severity", "N/A"),
                "Chlorophyll %": prediction_result.get("healthy_area_pct", 0.0),
                "Lesion %": prediction_result.get("diseased_area_pct", 0.0),
                "Confidence": prediction_result.get("confidence", "N/A"),
                "Soil %": current_sensors.get("soil_moisture", 0),
                "Temp (C)": current_sensors.get("temperature", 0.0),
                "Action": prediction_result.get("treatment", "")
            })

        if is_diseased:
            threading.Thread(target=dispatch_drive, args=("stop", 0), daemon=True).start()
            threading.Thread(target=trigger_buzzer_alert, daemon=True).start()

        return jsonify({"status": "success", "prediction": prediction_result}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/status", methods=["GET"])
def api_status():
    with state_lock:
        return jsonify(system_state), 200


@app.route("/uploads/<filename>")
def serve_upload(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


if __name__ == "__main__":
    print(f"Starting AGRIBOT AI Zero-Freeze Backend on http://127.0.0.1:{BACKEND_PORT}")
    app.run(host=BACKEND_HOST, port=BACKEND_PORT, debug=False, threaded=True)