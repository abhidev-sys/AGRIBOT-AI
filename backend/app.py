import os
import re
import json
import time
import socket
import threading
import traceback
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from flask import Flask, request, jsonify, send_from_directory
import requests

try:
    import cv2
    import numpy as np
    HAS_CV2 = True
except Exception:
    HAS_CV2 = False

from ai_brain import analyze_leaf_and_sensors

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:1.5b"

app = Flask(__name__)
try:
    app.json.sort_keys = False
except Exception:
    app.config["JSON_SORT_KEYS"] = False

# --- Shared Live System State ---
state = {
    "rover_connected": False,
    "rover_ip": None,
    "soil_moisture": 42,
    "temperature": 26.5,
    "humidity": 64.0,
    "distance_cm": 999.0,
    "obstacle": False,
    "command": "stop",
    "speed": 235,
    "soil_servo_deg": 10,
    "radar_servo_deg": 90,
    "autonomous_mode": False,
    "auto_station_ready": False,
    "auto_stage": "MANUAL READY",
    "mode": "OFFLINE",
    "disease_alert": False,
    "camera_trigger": False,
    "camera_trigger_ts": 0.0,
    "last_image_url": "/uploads/latest_leaf.jpg",
    "last_heatmap_url": "/uploads/latest_heatmap.jpg",
    "last_scan_time": None,
    "last_sensor_time": None,
    "latest_diagnosis": None,
    "history": [],
    "history_table": [],
}
state_lock = threading.Lock()
prev_station_ready = False


def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def get_local_subnet_prefix() -> str:
    ip = get_local_ip()
    if ip and ip != "127.0.0.1":
        return ".".join(ip.split(".")[:3])
    return "10.38.191"


def _parse_float(raw, fallback=0.0):
    if raw is None or isinstance(raw, bool):
        return fallback
    if isinstance(raw, (int, float)):
        return float(raw)
    s = str(raw).strip().replace("%", "").replace(",", "")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    if not m:
        return fallback
    try:
        return float(m.group(0))
    except ValueError:
        return fallback


def _parse_bool(raw, default=False):
    if isinstance(raw, bool):
        return raw
    if raw is None:
        return default
    return str(raw).strip().lower() in ("1", "true", "yes", "on")


def _extract_filename(val, fallback=None):
    if not val:
        return fallback
    name = os.path.basename(str(val).strip().split("?")[0].replace("\\", "/"))
    return name or fallback


def _pick_key(mapping, keys, default=None):
    if not isinstance(mapping, dict):
        return default
    for k in keys:
        if k in mapping and mapping[k] not in (None, "", [], {}):
            return mapping[k]
    return default


def _flatten_nested_dicts(raw):
    """Collects primary dict plus common nested sub-dicts from ai_brain.py."""
    sources = [raw]
    for sub_key in ("cv", "cv_metrics", "ml", "rf", "llm", "metrics", "fusion", "result", "details", "analysis"):
        sub = raw.get(sub_key)
        if isinstance(sub, dict):
            sources.append(sub)
    return sources


def _pick_anywhere(sources, keys, default=None):
    for src in sources:
        val = _pick_key(src, keys, None)
        if val is not None:
            return val
    return default


def _compute_leaf_surface_metrics(image_path: str):
    """Fast OpenCV HSV estimation for Healthy / Chlorotic Stress / Lesion %."""
    if not HAS_CV2 or not os.path.exists(image_path):
        return None
    try:
        img = cv2.imread(image_path)
        if img is None or img.size == 0:
            return None
        h, w = img.shape[:2]
        scale = min(1.0, 512.0 / max(h, w))
        if scale < 1.0:
            img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        hue = hsv[:, :, 0]
        sat = hsv[:, :, 1]
        val = hsv[:, :, 2]

        # Exclude neutral bright white backdrop and very dark shadows
        bg_white = (sat < 26) & (val > 205)
        bg_black = val <= 22
        leaf_mask = (~bg_white) & (~bg_black)
        if int(leaf_mask.sum()) < int(0.05 * leaf_mask.size):
            leaf_mask = np.ones_like(hue, dtype=bool)

        healthy = leaf_mask & (hue >= 30) & (hue <= 95) & (sat >= 30) & (val >= 35)
        chlorotic = leaf_mask & (hue >= 17) & (hue < 30) & (sat >= 35) & (val >= 50)
        lesion = leaf_mask & (~healthy) & (~chlorotic) & (
            (((hue < 17) | (hue >= 165)) & (sat >= 26) & (val >= 20)) | (val < 90)
        )

        h_px = int(healthy.sum())
        c_px = int(chlorotic.sum())
        l_px = int(lesion.sum())
        total = h_px + c_px + l_px
        if total <= 0:
            return None

        healthy_pct = round((h_px / total) * 100.0, 1)
        chlorotic_pct = round((c_px / total) * 100.0, 1)
        lesion_pct = round(max(0.0, 100.0 - healthy_pct - chlorotic_pct), 1)
        return {
            "healthy_area_pct": healthy_pct,
            "chlorotic_area_pct": chlorotic_pct,
            "diseased_area_pct": lesion_pct,
        }
    except Exception:
        return None


def _compute_env_risks(soil: float, temp: float, humid: float):
    """Transparent environmental stress indicators derived directly from telemetry."""
    if soil < 25:
        soil_risk, soil_lbl = 86, "Dry / Drought Stress"
    elif soil < 35:
        soil_risk, soil_lbl = 48, "Slightly Dry"
    elif soil <= 70:
        soil_risk, soil_lbl = 16, "Optimal Range"
    else:
        soil_risk, soil_lbl = min(88, int(55 + (soil - 70) * 1.2)), "Over-Wet / Root Risk"

    if humid > 80:
        hum_risk, hum_lbl = 88, "High Fungal Risk"
    elif humid > 70:
        hum_risk, hum_lbl = 62, "Elevated Moisture"
    elif humid >= 40:
        hum_risk, hum_lbl = 20, "Balanced Air"
    else:
        hum_risk, hum_lbl = 46, "Dry Air Stress"

    if temp > 36:
        temp_risk, temp_lbl = 84, "High Heat Stress"
    elif temp > 30:
        temp_risk, temp_lbl = 50, "Warm Stress"
    elif temp >= 18:
        temp_risk, temp_lbl = 16, "Ideal Temperature"
    else:
        temp_risk, temp_lbl = 44, "Cool Conditions"

    return {
        "soil": {"pct": soil_risk, "label": soil_lbl},
        "humidity": {"pct": hum_risk, "label": hum_lbl},
        "temperature": {"pct": temp_risk, "label": temp_lbl},
    }


def _ollama_is_reachable() -> bool:
    try:
        with socket.create_connection(("127.0.0.1", 11434), timeout=0.25):
            return True
    except Exception:
        return False


def _query_local_ollama(disease, severity, h_pct, c_pct, d_pct, soil, temp, humid):
    if not _ollama_is_reachable():
        return None, None
    prompt = (
        f"You are an agronomist advising a farmer. Respond strictly in JSON with two string keys: "
        f'"observation" and "treatment".\n'
        f"Detected condition: {disease}\n"
        f"Severity: {severity}\n"
        f"Leaf tissue ratio: healthy={h_pct}%, yellow_stress={c_pct}%, lesion_infected={d_pct}%\n"
        f"Sensors: soil_moisture={soil}%, temperature={temp}C, humidity={humid}%\n"
        f"Keep observation to 2-3 clear sentences explaining visual + sensor correlation. "
        f"Keep treatment to 3-4 concise numbered practical action steps (sanitation, irrigation/airflow, "
        f"approved preventive spray per label guidance, and follow-up monitoring)."
    )
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "format": "json",
                "stream": False,
                "options": {"temperature": 0.2, "num_predict": 240},
            },
            timeout=25,
        )
        if resp.status_code != 200:
            return None, None
        raw_text = str(resp.json().get("response", "")).strip()
        if not raw_text:
            return None, None
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.IGNORECASE).strip()
        parsed = json.loads(cleaned)
        obs = str(parsed.get("observation", "")).strip()
        tx = str(parsed.get("treatment", "")).strip()
        if obs or tx:
            return obs or None, tx or None
    except Exception:
        pass
    return None, None


def _build_rule_guidance(disease, severity, h_pct, c_pct, d_pct, soil, temp, humid):
    dl = disease.lower()
    if any(k in dl for k in ("blight", "fungal", "mold", "mildew", "rust", "rot", "spot")):
        hum_note = (
            f"Elevated humidity ({humid:.1f}%) promotes fungal spore germination and spread."
            if humid >= 70
            else f"Current humidity ({humid:.1f}%) is moderate, so the infection likely started earlier or from leaf wetness."
        )
        obs = (
            f"Attention map highlights discolored/necrotic lesion clusters across roughly {d_pct:.1f}% of leaf tissue "
            f"(with {c_pct:.1f}% yellowing stress and {h_pct:.1f}% healthy green area). "
            f"Condition classified as {disease} ({severity}) at {temp:.1f} C and {soil}% soil moisture. {hum_note}"
        )
        tx = (
            "1. Isolate & Prune: Remove heavily blighted lower leaves carefully and dispose away from the crop bed (do not compost).\n"
            "2. Reduce Leaf Wetness: Switch from overhead watering to soil-level irrigation and improve spacing/airflow around plants.\n"
            "3. Preventive Protection: Consider an approved copper-based or broad-spectrum preventive fungicide suitable for this crop, "
            "following exact label dosage and safety intervals (confirm with a local agri-extension officer for severe spread).\n"
            "4. Re-Scan: Re-inspect nearby plants in 3-5 days and pause automated watering if soil stays wet."
        )
    elif any(k in dl for k in ("stress", "irrigation", "dry", "drought", "wilt", "deficien")):
        obs = (
            f"Leaf surface shows {h_pct:.1f}% healthy tissue, {c_pct:.1f}% chlorotic yellowing, and {d_pct:.1f}% darker stress patches. "
            f"Combined with soil moisture at {soil}%, air temp {temp:.1f} C, and humidity {humid:.1f}%, "
            f"readings point to physiological or moisture stress ({disease} - {severity})."
        )
        tx = (
            "1. Check Root-Zone Moisture: Water slowly at the base if soil reads below 35%, or pause irrigation and improve drainage if above 75%.\n"
            "2. Shade / Airflow: During peak afternoon heat (>34 C), provide partial shade or mulching to reduce water loss.\n"
            "3. Nutrient Check: Inspect new growth vs lower leaves for yellowing patterns before applying balanced fertilizer per label rates.\n"
            "4. Follow-Up Scan: Re-test soil moisture and re-scan the leaf after 24-48 hours to confirm recovery."
        )
    elif "healthy" in dl:
        obs = (
            f"Foliage looks largely vigorous with ~{h_pct:.1f}% healthy green tissue ({c_pct:.1f}% light yellowing, {d_pct:.1f}% minor spots/shadow). "
            f"Telemetry reads soil {soil}%, temperature {temp:.1f} C, and humidity {humid:.1f}%."
        )
        tx = (
            "1. Maintain Routine: Continue regular soil-level watering when moisture drops near 35%.\n"
            "2. Airflow & Cleanliness: Keep lower foliage clear of soil splash and remove dead debris.\n"
            "3. Monitoring: Continue periodic rover patrols and watch closely if humidity stays above 78%."
        )
    else:
        obs = (
            f"Multi-modal scan classified {disease} ({severity}) with ~{h_pct:.1f}% healthy tissue, "
            f"{c_pct:.1f}% yellowing stress, and {d_pct:.1f}% lesion/darkened area at soil {soil}%, "
            f"temp {temp:.1f} C, and humidity {humid:.1f}%."
        )
        tx = (
            "1. Inspect Nearby Foliage: Check leaf undersides and adjacent plants for matching spots, pests, or wilting.\n"
            "2. Stabilize Environment: Keep watering at the root zone and avoid prolonged leaf wetness.\n"
            "3. Targeted Verification: If symptoms spread quickly, consult a local agronomy expert before applying chemical sprays.\n"
            "4. Re-Scan: Capture a fresh well-lit close-up in 24-48 hours to track progression."
        )
    return obs, tx


def _normalize_probs(raw_probs):
    if not isinstance(raw_probs, dict) or not raw_probs:
        return {}
    cleaned = {}
    vals = []
    for k, v in raw_probs.items():
        fv = _parse_float(v, None)
        if fv is not None:
            cleaned[str(k)] = fv
            vals.append(fv)
    if not vals:
        return {}
    scale = 100.0 if max(vals) <= 1.0 else 1.0
    return {k: round(v * scale, 1) for k, v in cleaned.items()}


def normalize_diagnosis(raw, leaf_path: str, soil: int, temp: float, humid: float, source_label: str):
    if not isinstance(raw, dict):
        raw = {"disease": str(raw)}

    print(f"[AI BRAIN RAW KEYS] {list(raw.keys())}")
    sources = _flatten_nested_dicts(raw)

    disease = str(_pick_anywhere(
        sources,
        ("disease", "disease_name", "label", "prediction", "diagnosis", "class_name", "condition", "title"),
        "Analysis Complete",
    )).strip()

    conf_raw = _pick_anywhere(
        sources,
        ("confidence", "confidence_pct", "confidence_score", "ml_confidence", "score", "probability"),
        None,
    )
    conf_num = _parse_float(conf_raw, None)
    if conf_num is not None:
        if 0.0 < conf_num <= 1.0:
            conf_num *= 100.0
        conf_num = round(max(0.0, min(100.0, conf_num)), 1)
        conf_str = f"{conf_num:.1f}%"
    else:
        conf_str = "N/A"

    severity = str(_pick_anywhere(
        sources,
        ("severity", "severity_level", "risk_level", "infection_level"),
        "Moderate",
    )).strip()

    sev_low = severity.lower()
    dis_low = disease.lower()
    explicit_diseased = _pick_anywhere(sources, ("is_diseased", "diseased", "infected", "alert_triggered"), None)
    if explicit_diseased is not None:
        is_diseased = _parse_bool(explicit_diseased, False)
    else:
        is_diseased = (
            ("healthy" not in dis_low)
            or any(k in sev_low for k in ("high", "severe", "critical", "moderate"))
        )

    status = _pick_anywhere(sources, ("status", "health_status", "badge"), None)
    if not status:
        if any(k in sev_low for k in ("severe", "critical", "high")) and is_diseased:
            status = "CRITICAL ALERT"
        elif is_diseased:
            status = "ACTION REQUIRED"
        else:
            status = "HEALTHY CROP"
    status = str(status).strip()

    raw_action = _pick_anywhere(
        sources,
        ("action", "rover_action", "recommended_action", "closed_loop_action"),
        None,
    )
    if raw_action:
        action = str(raw_action).strip()
    elif is_diseased and any(k in sev_low for k in ("severe", "critical", "high")):
        action = "PAUSE_ROVER_&_ALERT"
    elif is_diseased:
        action = "FLAG_ZONE_&_INSPECT"
    else:
        action = "CONTINUE_AUTO_PATROL"

    alert_flag = bool(
        _parse_bool(_pick_anywhere(sources, ("alert_triggered", "alert"), None), False)
        or (is_diseased and any(k in sev_low for k in ("severe", "critical", "high")))
    )

    # Extract leaf surface percentages from ai_brain.py, else compute via OpenCV directly
    raw_h = _pick_anywhere(sources, ("healthy_area_pct", "healthy_pct", "healthy_percent", "green_pct", "healthy_area"), None)
    raw_c = _pick_anywhere(sources, ("chlorotic_area_pct", "yellow_pct", "stress_area_pct", "chlorotic_pct"), None)
    raw_d = _pick_anywhere(sources, ("diseased_area_pct", "diseased_pct", "infected_area_pct", "infected_pct", "lesion_pct", "lesion_area_pct", "affected_pct"), None)

    h_pct = _parse_float(raw_h, 0.0)
    c_pct = _parse_float(raw_c, 0.0)
    d_pct = _parse_float(raw_d, 0.0)
    if h_pct == 0.0 and d_pct == 0.0:
        cv_est = _compute_leaf_surface_metrics(leaf_path)
        if cv_est:
            h_pct = cv_est["healthy_area_pct"]
            c_pct = cv_est["chlorotic_area_pct"]
            d_pct = cv_est["diseased_area_pct"]
            surface_method = "OpenCV HSV Leaf Segmentation"
        else:
            surface_method = "Unavailable"
    else:
        surface_method = "AI Brain CV Output"

    probs = _normalize_probs(_pick_anywhere(
        sources,
        ("class_probabilities", "probabilities", "ml_probabilities", "probs", "class_probs"),
        {},
    ))
    env_risk = _compute_env_risks(soil, temp, humid)

    symptoms = _pick_anywhere(
        sources,
        ("symptoms", "observation", "vision_observation", "explanation", "findings", "reason", "summary", "description", "diagnosis_summary"),
        None,
    )
    treatment = _pick_anywhere(
        sources,
        ("treatment", "remedy", "treatment_plan", "recommendation", "recommendations", "protocol", "cure", "advice", "llm_advice", "llm_response", "agronomist_advice", "management", "solution", "action_plan"),
        None,
    )

    symptoms = str(symptoms).strip() if symptoms else ""
    treatment = str(treatment).strip() if treatment else ""
    llm_engine = "AI Brain Pipeline"

    if not symptoms or not treatment:
        oll_obs, oll_tx = _query_local_ollama(disease, severity, h_pct, c_pct, d_pct, soil, temp, humid)
        if oll_obs or oll_tx:
            if not symptoms and oll_obs:
                symptoms = oll_obs
            if not treatment and oll_tx:
                treatment = oll_tx
            llm_engine = f"Local Ollama ({OLLAMA_MODEL})"

    if not symptoms or not treatment:
        fb_obs, fb_tx = _build_rule_guidance(disease, severity, h_pct, c_pct, d_pct, soil, temp, humid)
        if not symptoms:
            symptoms = fb_obs
        if not treatment:
            treatment = fb_tx
        if llm_engine == "AI Brain Pipeline":
            llm_engine = "Agronomy Fallback Engine (Local Ollama offline)"

    raw_heat = _pick_anywhere(sources, ("heatmap_image", "heatmap_path", "heatmap"), "latest_heatmap.jpg")
    heat_name = _extract_filename(raw_heat, "latest_heatmap.jpg")
    if not os.path.exists(os.path.join(UPLOAD_DIR, heat_name)):
        heat_name = "latest_heatmap.jpg" if os.path.exists(os.path.join(UPLOAD_DIR, "latest_heatmap.jpg")) else None

    arch = str(_pick_anywhere(sources, ("architecture", "model", "pipeline"), "3-Stage Local AI Brain")).strip()

    # Keep any extra useful scalar fields from ai_brain.py for transparent viva display
    known_skip = {
        "disease", "disease_name", "label", "prediction", "diagnosis", "class_name", "condition", "title",
        "confidence", "confidence_pct", "confidence_score", "ml_confidence", "score", "probability",
        "severity", "severity_level", "risk_level", "infection_level",
        "status", "health_status", "badge", "action", "rover_action", "recommended_action", "closed_loop_action",
        "is_diseased", "diseased", "infected", "alert_triggered", "alert",
        "healthy_area_pct", "healthy_pct", "healthy_percent", "green_pct", "healthy_area",
        "chlorotic_area_pct", "yellow_pct", "stress_area_pct", "chlorotic_pct",
        "diseased_area_pct", "diseased_pct", "infected_area_pct", "infected_pct", "lesion_pct", "lesion_area_pct", "affected_pct",
        "class_probabilities", "probabilities", "ml_probabilities", "probs", "class_probs",
        "symptoms", "observation", "vision_observation", "explanation", "findings", "reason", "summary", "description", "diagnosis_summary",
        "treatment", "remedy", "treatment_plan", "recommendation", "recommendations", "protocol", "cure", "advice", "llm_advice", "llm_response", "agronomist_advice", "management", "solution", "action_plan",
        "heatmap_image", "heatmap_path", "heatmap", "latest_image", "architecture", "model", "pipeline",
    }
    extra_fields = {}
    for k, v in raw.items():
        if k not in known_skip and isinstance(v, (str, int, float, bool)) and len(str(v)) <= 200:
            extra_fields[k] = v

    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    scan_id = str(int(time.time() * 1000))

    return {
        "disease": disease,
        "status": status,
        "confidence": conf_str,
        "confidence_num": conf_num if conf_num is not None else 0.0,
        "severity": severity,
        "is_diseased": is_diseased,
        "alert_triggered": alert_flag,
        "action": action,
        "architecture": arch,
        "llm_engine": llm_engine,
        "source": source_label,
        "timestamp": stamp,
        "scan_id": scan_id,
        "latest_image": "latest_leaf.jpg",
        "heatmap_image": heat_name,
        "healthy_area_pct": round(h_pct, 1),
        "chlorotic_area_pct": round(c_pct, 1),
        "diseased_area_pct": round(d_pct, 1),
        "surface_method": surface_method,
        "class_probabilities": probs,
        "env_risk": env_risk,
        "symptoms": symptoms,
        "treatment": treatment,
        "soil_used": soil,
        "temp_used": round(float(temp), 1),
        "humid_used": round(float(humid), 1),
        "extra_fields": extra_fields,
    }


def build_status_payload():
    """Returns BOTH nested keys (for Streamlit dashboard) and flat keys (legacy)."""
    with state_lock:
        rover_connected = bool(state["rover_connected"])
        rover_ip = state["rover_ip"]
        latest_diag = dict(state["latest_diagnosis"]) if isinstance(state["latest_diagnosis"], dict) else None
        latest_leaf = _extract_filename(state.get("last_image_url"), "latest_leaf.jpg")
        latest_heat = _extract_filename(state.get("last_heatmap_url"), "latest_heatmap.jpg")

        payload = dict(state)
        payload.update({
            "robot_connected": rover_connected,
            "active_endpoint": rover_ip if rover_ip else "Searching...",
            "disease_alert": bool(state["disease_alert"]),
            "sensors": {
                "soil_moisture": state["soil_moisture"],
                "temperature": state["temperature"],
                "humidity": state["humidity"],
                "distance_cm": state["distance_cm"],
                "obstacle": state["obstacle"],
                "updated_at": state["last_sensor_time"] or "Standby",
            },
            "movement": {
                "command": state["command"],
                "speed": state["speed"],
            },
            "camera": {
                "latest_image": latest_leaf if os.path.exists(os.path.join(UPLOAD_DIR, latest_leaf)) else None,
                "latest_heatmap": latest_heat if (latest_heat and os.path.exists(os.path.join(UPLOAD_DIR, latest_heat))) else None,
                "last_scan_time": state["last_scan_time"],
                "trigger_pending": state["camera_trigger"],
            },
            "prediction": latest_diag,
            "scan_history": list(state["history_table"]),
        })
        return payload


def probe_rover_ip(ip: str):
    try:
        r = requests.get(f"http://{ip}/status", timeout=0.45)
        if r.status_code == 200 and "soil_moisture" in r.json():
            return ip
    except Exception:
        pass
    return None


def discover_rover():
    my_ip = get_local_ip()
    candidates = ["agribot.local", "192.168.4.1"]
    prefix = get_local_subnet_prefix()
    for i in range(1, 255):
        cand = f"{prefix}.{i}"
        if cand != my_ip:
            candidates.append(cand)

    with ThreadPoolExecutor(max_workers=40) as pool:
        for found in pool.map(probe_rover_ip, candidates):
            if found:
                return found
    return None


def rover_telemetry_worker():
    global prev_station_ready
    last_scan_attempt = 0.0

    while True:
        with state_lock:
            rover_ip = state["rover_ip"]

        if not rover_ip and (time.time() - last_scan_attempt > 4.0):
            last_scan_attempt = time.time()
            found_ip = discover_rover()
            if found_ip:
                with state_lock:
                    state["rover_ip"] = found_ip
                rover_ip = found_ip
                print(f"[ROVER LINKED] Main ESP32 DevKit found at http://{found_ip}")

        if rover_ip:
            try:
                r = requests.get(f"http://{rover_ip}/status", timeout=1.2)
                if r.status_code == 200:
                    data = r.json()
                    station_now = bool(data.get("auto_station_ready", False))
                    now_str = datetime.now().strftime("%H:%M:%S")
                    with state_lock:
                        state["rover_connected"] = True
                        state["soil_moisture"] = data.get("soil_moisture", 0)
                        state["temperature"] = data.get("temperature", 0.0)
                        state["humidity"] = data.get("humidity", 0.0)
                        state["distance_cm"] = data.get("distance_cm", 999.0)
                        state["obstacle"] = bool(data.get("obstacle", False))
                        state["command"] = data.get("command", "stop")
                        state["speed"] = data.get("speed", 235)
                        state["soil_servo_deg"] = data.get("soil_servo_deg", 10)
                        state["radar_servo_deg"] = data.get("radar_servo_deg", 90)
                        state["autonomous_mode"] = bool(data.get("autonomous_mode", False))
                        state["auto_station_ready"] = station_now
                        state["auto_stage"] = data.get("auto_stage", "READY")
                        state["mode"] = data.get("mode", "GALAXY A17")
                        state["last_sensor_time"] = now_str

                        if station_now and not prev_station_ready:
                            state["camera_trigger"] = True
                            state["camera_trigger_ts"] = time.time()
                            print("[AUTO STATION] Triggering ESP32-CAM leaf capture...")

                    prev_station_ready = station_now
                else:
                    raise RuntimeError("Bad status")
            except Exception:
                with state_lock:
                    state["rover_connected"] = False
                    state["rover_ip"] = None
                    state["mode"] = "SEARCHING ROVER..."
                prev_station_ready = False

        time.sleep(1.0)


@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    resp = send_from_directory(UPLOAD_DIR, filename, max_age=0)
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Expires"] = "0"
    return resp


@app.route("/api/status", methods=["GET"])
@app.route("/api/state", methods=["GET"])
def api_status():
    resp = jsonify(build_status_payload())
    resp.headers["Cache-Control"] = "no-store"
    return resp


@app.route("/api/camera_trigger", methods=["GET"])
def api_camera_trigger():
    with state_lock:
        if state["camera_trigger"] and (time.time() - state["camera_trigger_ts"] > 8.0):
            state["camera_trigger"] = False
        should_capture = state["camera_trigger"]
        if should_capture:
            state["camera_trigger"] = False
        return jsonify({"capture": should_capture})


@app.route("/api/camera", methods=["GET", "POST"])
@app.route("/api/capture", methods=["GET", "POST"])
@app.route("/api/trigger_capture", methods=["GET", "POST"])
def api_trigger_capture():
    with state_lock:
        state["camera_trigger"] = True
        state["camera_trigger_ts"] = time.time()
    return jsonify({"status": "capture_queued", "capture": True})


@app.route("/api/clear_history", methods=["POST"])
def api_clear_history():
    with state_lock:
        state["history"] = []
        state["history_table"] = []
        state["latest_diagnosis"] = None
        state["disease_alert"] = False
    return jsonify({"status": "cleared"})


@app.route("/api/predict", methods=["POST"])
def api_predict():
    leaf_path = os.path.join(UPLOAD_DIR, "latest_leaf.jpg")
    source_label = request.form.get("source", "").strip()

    if "file" in request.files and request.files["file"].filename:
        request.files["file"].save(leaf_path)
        if not source_label:
            source_label = "Manual Upload"
    elif "image" in request.files and request.files["image"].filename:
        request.files["image"].save(leaf_path)
        if not source_label:
            source_label = "ESP32-CAM Live"
    elif request.data:
        with open(leaf_path, "wb") as out_f:
            out_f.write(request.data)
        if not source_label:
            source_label = "ESP32-CAM Live"
    else:
        return jsonify({"error": "No image payload received"}), 400

    with state_lock:
        soil = state["soil_moisture"]
        temp = state["temperature"]
        humid = state["humidity"]
        rover_ip = state["rover_ip"]

    if "soil" in request.form:
        soil = int(round(_parse_float(request.form.get("soil"), soil)))
    if "temp" in request.form:
        temp = _parse_float(request.form.get("temp"), temp)
    if "humidity" in request.form:
        humid = _parse_float(request.form.get("humidity"), humid)
    elif "humid" in request.form:
        humid = _parse_float(request.form.get("humid"), humid)

    try:
        raw_diag = analyze_leaf_and_sensors(leaf_path, soil=soil, temp=temp, humid=humid)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"AI inference failed: {e}"}), 500

    diagnosis = normalize_diagnosis(raw_diag, leaf_path, soil, temp, humid, source_label)

    history_row = {
        "Timestamp": diagnosis["timestamp"],
        "Source": diagnosis["source"],
        "Disease": diagnosis["disease"],
        "Severity": diagnosis["severity"],
        "Confidence": diagnosis["confidence"],
        "Healthy %": diagnosis["healthy_area_pct"],
        "Stress %": diagnosis["chlorotic_area_pct"],
        "Diseased %": diagnosis["diseased_area_pct"],
        "Soil %": soil,
        "Temp (°C)": round(float(temp), 1),
        "Humidity %": round(float(humid), 1),
        "Status": diagnosis["status"],
        "Action": diagnosis["action"],
    }

    with state_lock:
        state["latest_diagnosis"] = diagnosis
        state["last_scan_time"] = diagnosis["timestamp"]
        state["last_image_url"] = "/uploads/latest_leaf.jpg"
        state["last_heatmap_url"] = f"/uploads/{diagnosis['heatmap_image']}" if diagnosis.get("heatmap_image") else None
        state["disease_alert"] = diagnosis["is_diseased"]
        state["history"].insert(0, diagnosis)
        state["history"] = state["history"][:30]
        state["history_table"].insert(0, history_row)
        state["history_table"] = state["history_table"][:30]

    print(
        f"[AI SCAN] {diagnosis['timestamp']} | {diagnosis['source']} | {diagnosis['disease']} "
        f"| {diagnosis['confidence']} | H={diagnosis['healthy_area_pct']}% D={diagnosis['diseased_area_pct']}%"
    )

    if diagnosis.get("alert_triggered") and rover_ip:
        try:
            requests.get(f"http://{rover_ip}/alert", timeout=1.2)
            print("[CLOSED-LOOP ALERT] Severe leaf infection detected -> Rover paused!")
        except Exception:
            pass

    return jsonify({"status": "ok", "diagnosis": diagnosis})


@app.route("/api/move", methods=["GET", "POST"])
@app.route("/api/control", methods=["GET", "POST"])
def api_control():
    data = request.get_json(silent=True) or request.values
    cmd = str(data.get("command") or data.get("cmd") or "stop").strip().lower()
    if cmd not in ("forward", "backward", "left", "right", "stop"):
        cmd = "stop"
    speed = int(max(0, min(255, _parse_float(data.get("speed", 235), 235))))

    with state_lock:
        rover_ip = state["rover_ip"]
        state["command"] = cmd
        state["speed"] = speed
        if cmd == "stop":
            state["autonomous_mode"] = False
            state["disease_alert"] = False

    if rover_ip:
        try:
            requests.get(f"http://{rover_ip}/control?cmd={cmd}&speed={speed}", timeout=1.0)
        except Exception:
            pass
    return jsonify({"status": "ok", "cmd": cmd, "command": cmd, "speed": speed})


@app.route("/api/autonomous", methods=["GET", "POST"])
@app.route("/api/auto", methods=["GET", "POST"])
def api_auto():
    data = request.get_json(silent=True) or request.values
    enabled = _parse_bool(data.get("enabled"), default=True)

    with state_lock:
        rover_ip = state["rover_ip"]
        state["autonomous_mode"] = enabled
        if enabled:
            state["disease_alert"] = False

    if rover_ip:
        try:
            requests.get(f"http://{rover_ip}/auto?enabled={1 if enabled else 0}", timeout=1.0)
        except Exception:
            pass
    return jsonify({"status": "ok", "autonomous": enabled, "autonomous_mode": enabled})


if __name__ == "__main__":
    t = threading.Thread(target=rover_telemetry_worker, daemon=True)
    t.start()
    lan_ip = get_local_ip()
    print(f"[AGRIBOT SERVER] Starting on http://0.0.0.0:5000 (REAL LAN IP: {lan_ip}:5000)")
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)