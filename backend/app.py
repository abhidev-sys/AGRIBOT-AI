import os
import re
import json
import math
import time
import base64
import socket
import threading
import traceback
from datetime import datetime
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from flask import Flask, request, jsonify, send_from_directory, Response
import requests
import io
import asyncio

try:
    import edge_tts
    HAS_EDGE_TTS = True
except Exception:
    HAS_EDGE_TTS = False
try:
    import cv2
    import numpy as np
    HAS_CV2 = True
except Exception:
    HAS_CV2 = False

try:
    from ddgs import DDGS
    HAS_DDGS = True
except Exception:
    try:
        from ddgs import DDGS
        HAS_DDGS = True
    except Exception:
        HAS_DDGS = False

from ai_brain import analyze_leaf_and_sensors

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- Local Ollama + Live Web Config ---
OLLAMA_BASE = "http://127.0.0.1:11434"
OLLAMA_URL = f"{OLLAMA_BASE}/api/generate"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:4b")
DEFAULT_WEATHER_CITY = os.getenv("ROVER_CITY", "Jabalpur")

app = Flask(__name__)
try:
    app.json.sort_keys = False
except Exception:
    app.config["JSON_SORT_KEYS"] = False

# --- Shared Live System State ---
state = {
    "rover_connected": False,
    "rover_ip": None,
    "active_ollama_model": OLLAMA_MODEL,
    "web_search_ready": HAS_DDGS,
    "soil_moisture": 44,
    "temperature": 26.8,
    "humidity": 63.0,
    "distance_cm": 999.0,
    "obstacle": False,
    "command": "stop",
    "speed": 235,
    "soil_servo_deg": 10,
    "radar_servo_deg": 90,
    "autonomous_mode": False,
    "auto_station_ready": False,
    "auto_stage": "MANUAL READY",
    "last_audio": "NONE",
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
    "copilot_chat": [],
    # Virtual 2D Dead-Reckoning Trajectory & Disease Pin Map
    "pose": {
        "x_cm": 0.0,
        "y_cm": 0.0,
        "heading_deg": 90.0,
        "total_dist_cm": 0.0,
    },
    "trajectory": [{"x": 0.0, "y": 0.0, "cmd": "stop"}],
    "field_pins": [],
}
state_lock = threading.Lock()
prev_station_ready = False
last_kinematic_ts = time.time()


def get_all_local_ips() -> list:
    ips = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        primary = s.getsockname()[0]
        s.close()
        if primary and not primary.startswith("127."):
            ips.append(primary)
    except Exception:
        pass

    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if ip and not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    return ips or ["127.0.0.1"]


def get_local_ip() -> str:
    return get_all_local_ips()[0]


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


# =========================================================================
# VIRTUAL 2D FARM TRAJECTORY (SOFTWARE DEAD-RECKONING)
# =========================================================================
def update_dead_reckoning_locked(cmd: str, speed: int, dt: float):
    if dt <= 0.0 or dt > 3.0:
        return
    c = str(cmd or "stop").strip().lower()
    if c == "stop":
        return

    pwm_ratio = max(0.0, min(1.0, float(speed) / 255.0))
    linear_speed_cms = 28.0 * pwm_ratio
    angular_speed_dps = 115.0 * pwm_ratio

    pose = state["pose"]
    x = float(pose["x_cm"])
    y = float(pose["y_cm"])
    hdg = float(pose["heading_deg"])
    dist_acc = float(pose["total_dist_cm"])

    if c == "forward":
        step = linear_speed_cms * dt
        rad = math.radians(hdg)
        x += step * math.cos(rad)
        y += step * math.sin(rad)
        dist_acc += step
    elif c == "backward":
        step = linear_speed_cms * dt
        rad = math.radians(hdg)
        x -= step * math.cos(rad)
        y -= step * math.sin(rad)
        dist_acc += step
    elif c == "left":
        hdg = (hdg + angular_speed_dps * dt) % 360.0
    elif c == "right":
        hdg = (hdg - angular_speed_dps * dt) % 360.0

    pose["x_cm"] = round(x, 1)
    pose["y_cm"] = round(y, 1)
    pose["heading_deg"] = round(hdg, 1)
    pose["total_dist_cm"] = round(dist_acc, 1)

    traj = state["trajectory"]
    last_pt = traj[-1] if traj else {"x": 0.0, "y": 0.0}
    if math.hypot(x - last_pt["x"], y - last_pt["y"]) >= 2.0 or c in ("left", "right"):
        traj.append({"x": round(x, 1), "y": round(y, 1), "cmd": c})
        if len(traj) > 180:
            del traj[0]


# =========================================================================
# PRECISION AGRONOMY INDICES (VPD, DEW POINT, IRRIGATION DOSE)
# =========================================================================
def compute_agronomy_indices(soil: float, temp: float, humid: float) -> dict:
    t = max(-5.0, min(55.0, float(temp)))
    rh = max(1.0, min(100.0, float(humid)))
    s = max(0.0, min(100.0, float(soil)))

    svp = 0.61078 * math.exp((17.27 * t) / (t + 237.3))
    avp = svp * (rh / 100.0)
    vpd = round(max(0.0, svp - avp), 2)

    if vpd < 0.45:
        vpd_status = "Low Transpiration · Fungal Watch"
    elif vpd <= 1.25:
        vpd_status = "Optimal Stomatal Zone (0.45–1.25)"
    elif vpd <= 1.65:
        vpd_status = "Moderate Vapor Demand"
    else:
        vpd_status = "High Transpiration Stress"

    gamma = math.log(rh / 100.0) + ((17.27 * t) / (t + 237.3))
    dew_point = round((237.3 * gamma) / (17.27 - gamma), 1)
    dew_spread = round(max(0.0, t - dew_point), 1)

    if dew_spread <= 2.0 and rh >= 80:
        wetness_risk = 92
        wetness_label = "High Condensation & Spore Risk"
    elif dew_spread <= 4.0 or rh >= 75:
        wetness_risk = 64
        wetness_label = "Moderate Leaf Moisture Risk"
    else:
        wetness_risk = 22
        wetness_label = "Dry Canopy · Low Spore Risk"

    target_soil = 55.0
    if s >= 68.0:
        irrigation_ml = 0
        irrigation_note = "Soil sufficiently moist — skip watering"
    else:
        deficit = max(0.0, target_soil - s)
        heat_factor = 1.0 + max(0.0, (t - 25.0) * 0.03)
        irrigation_ml = int(round(max(40.0, deficit * 11.5 * heat_factor)))
        irrigation_note = f"Apply ~{irrigation_ml} mL/plant at root zone"

    return {
        "vpd_kpa": vpd,
        "vpd_status": vpd_status,
        "dew_point_c": dew_point,
        "dew_spread_c": dew_spread,
        "wetness_risk_pct": wetness_risk,
        "wetness_label": wetness_label,
        "irrigation_ml": irrigation_ml,
        "irrigation_note": irrigation_note,
    }


def _compute_leaf_surface_metrics(image_path: str):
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
        hue, sat, val = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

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

        h_px, c_px, l_px = int(healthy.sum()), int(chlorotic.sum()), int(lesion.sum())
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


# =========================================================================
# CRASH-PROOF LOCAL OLLAMA ENGINE (QWEN3.5:4B + AUTO-DETECT + WARMUP)
# =========================================================================
def _ollama_is_reachable() -> bool:
    try:
        with socket.create_connection(("127.0.0.1", 11434), timeout=0.35):
            return True
    except Exception:
        return False


def _resolve_ollama_model() -> str:
    if not _ollama_is_reachable():
        return OLLAMA_MODEL
    try:
        r = requests.get(f"{OLLAMA_BASE}/api/tags", timeout=2.0)
        if r.status_code == 200:
            names = [m.get("name", "") for m in r.json().get("models", []) if m.get("name")]
            if not names:
                return OLLAMA_MODEL
            if OLLAMA_MODEL in names:
                chosen = OLLAMA_MODEL
            else:
                chosen = next((n for n in names if n.split(":")[0] == OLLAMA_MODEL.split(":")[0]), names[0])
            with state_lock:
                state["active_ollama_model"] = chosen
            return chosen
    except Exception:
        pass
    return OLLAMA_MODEL


def _clean_llm_output(text: str) -> str:
    cleaned = re.sub(r"<think>[\s\S]*?</think>", "", str(text or ""), flags=re.IGNORECASE)
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned.strip(), flags=re.IGNORECASE)
    return cleaned.strip()


def _call_ollama_safe(prompt: str, expect_json: bool = False, temperature: float = 0.25, max_tokens: int = 160):
    if not _ollama_is_reachable():
        return None, None

    active_model = _resolve_ollama_model()
    payload = {
        "model": active_model,
        "prompt": prompt,
        "stream": False,
        "keep_alive": "30m",
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
            "num_ctx": 1024,
            "num_thread": 6,
            "top_k": 20,
        },
    }
    if expect_json:
        payload["format"] = "json"
    if "qwen3" in active_model.lower():
        payload["think"] = False

    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=90)
        if resp.status_code != 200:
            return None, active_model
        raw_text = _clean_llm_output(resp.json().get("response", ""))
        return (raw_text or None), active_model
    except Exception as e:
        print(f"[OLLAMA WARN] {e}")
        return None, active_model

def warmup_ollama_background():
    if not _ollama_is_reachable():
        print("[OLLAMA] Not running yet (auto-connects when Ollama starts).")
        return
    model = _resolve_ollama_model()
    print(f"[OLLAMA] Warming up {model} into RAM...")
    txt, used = _call_ollama_safe("Reply with OK.", expect_json=False, temperature=0.0, max_tokens=5)
    if txt:
        print(f"[OLLAMA READY] {used} loaded and warm in RAM!")
    else:
        print(f"[OLLAMA WARN] Warmup skipped for {used} (fallback engine active).")


# =========================================================================
# FREE REAL-TIME WEB SEARCH & LIVE WEATHER ENGINE (AUTO-OFFLINE SAFE)
# =========================================================================
WEATHER_KEYWORDS = (
    "weather", "mausam", "barish", "baarish", "rain", "forecast", "temperature outside",
    "aaj ka mausam", "kal ka mausam", "humidity outside", "wind", "storm", "dhoop",
)

WEB_SEARCH_KEYWORDS = (
    "mandi", "bhav", "rate", "price", "keemat", "daam", "market", "latest", "news",
    "today", "aaj", "kal", "tomorrow", "2026", "2027", "yojana", "scheme", "subsidy",
    "pm-kisan", "pm kisan", "kisan", "msp", "fertilizer price", "fungicide", "pesticide",
    "brand", "buy", "online", "search", "web", "internet", "weather", "mausam", "barish",
    "rain", "forecast", "india", "madhya pradesh", "jabalpur", "indore", "bhopal",
)


def _extract_city_from_query(question: str) -> str:
    m = re.search(r"\b(?:in|at|for|of|mein|me)\s+([A-Za-z]{3,20}(?:\s+[A-Za-z]{3,15})?)", question, flags=re.IGNORECASE)
    if m:
        cand = m.group(1).strip()
        stop_words = {"hindi", "english", "hinglish", "field", "farm", "soil", "leaf", "plant", "today", "aaj", "kal"}
        if cand.lower().split()[0] not in stop_words:
            return cand
    return DEFAULT_WEATHER_CITY


def _fetch_live_weather(city: str) -> tuple:
    try:
        url = f"https://wttr.in/{quote(city)}?format=j1"
        r = requests.get(url, headers={"User-Agent": "TERRAGENESIS-AI/1.0"}, timeout=3.5)
        if r.status_code != 200:
            return "", None
        data = r.json()
        cur = (data.get("current_condition") or [{}])[0]
        area = ((data.get("nearest_area") or [{}])[0].get("areaName") or [{"value": city}])[0].get("value", city)
        desc = (cur.get("weatherDesc") or [{"value": "Clear"}])[0].get("value", "Clear")
        temp_c = cur.get("temp_C", "?")
        feels_c = cur.get("FeelsLikeC", "?")
        hum = cur.get("humidity", "?")
        wind = cur.get("windspeedKmph", "?")
        precip = cur.get("precipMM", "0")

        forecast_lines = []
        for idx, day in enumerate((data.get("weather") or [])[:2]):
            label = "Today" if idx == 0 else "Tomorrow"
            max_t = day.get("maxtempC", "?")
            min_t = day.get("mintempC", "?")
            hourly = day.get("hourly") or []
            rain_probs = [int(h.get("chanceofrain", 0)) for h in hourly if str(h.get("chanceofrain", "")).isdigit()]
            max_rain = max(rain_probs) if rain_probs else 0
            forecast_lines.append(f"{label}: {min_t}C–{max_t}C, max rain chance {max_rain}%")

        summary = (
            f"LIVE WEATHER ({area}): {desc}, Temp {temp_c}C (Feels {feels_c}C), "
            f"Humidity {hum}%, Wind {wind} km/h, Rainfall {precip} mm. "
            + " | ".join(forecast_lines)
        )
        return summary, f"Live Weather ({area})"
    except Exception:
        return "", None


def _run_ddg_web_search(query: str, max_results: int = 4) -> tuple:
    if not HAS_DDGS:
        return "", []
    try:
        snippets = []
        sources = []
        with DDGS() as ddgs:
            results = list(ddgs.text(query, region="in-en", max_results=max_results))
        for item in results[:max_results]:
            title = str(item.get("title", "")).strip()
            body = str(item.get("body") or item.get("snippet") or "").strip()
            href = str(item.get("href") or item.get("link") or "").strip()
            if title or body:
                snippets.append(f"- {title}: {body[:240]}")
                if title:
                    sources.append(f"{title} ({href})" if href else title)
        return "\n".join(snippets), sources
    except Exception as e:
        print(f"[WEB SEARCH WARN] Offline or rate-limited: {e}")
        return "", []


def _smart_web_context(question: str, web_mode: str = "auto") -> tuple:
    """Fetches live weather & DuckDuckGo results when online and relevant; silent fallback offline."""
    mode = str(web_mode or "auto").strip().lower()
    if mode in ("off", "false", "0", "none"):
        return "", [], False

    q_low = question.lower()
    wants_weather = any(k in q_low for k in WEATHER_KEYWORDS)
    wants_web = (mode in ("always", "on", "true", "1")) or wants_weather or any(k in q_low for k in WEB_SEARCH_KEYWORDS)

    if not wants_web:
        return "", [], False

    blocks = []
    sources = []

    if wants_weather:
        city = _extract_city_from_query(question)
        w_txt, w_src = _fetch_live_weather(city)
        if w_txt:
            blocks.append(w_txt)
            if w_src:
                sources.append(w_src)

    # Run DuckDuckGo web search for prices, schemes, news, pesticides, or general latest info
    if not wants_weather or mode in ("always", "on", "true", "1") or len(blocks) == 0:
        search_q = question
        if any(k in q_low for k in ("mandi", "bhav", "rate", "price", "msp")) and "india" not in q_low:
            search_q = f"{question} India {datetime.now().year}"
        ddg_txt, ddg_srcs = _run_ddg_web_search(search_q, max_results=4)
        if ddg_txt:
            blocks.append("LIVE WEB SEARCH RESULTS:\n" + ddg_txt)
            sources.extend(ddg_srcs)

    if not blocks:
        return "", [], False
    return "\n\n".join(blocks), sources[:4], True


def _query_local_ollama(disease, severity, h_pct, c_pct, d_pct, soil, temp, humid):
    prompt = (
        f"You are an agronomist advising a farmer. Respond strictly in JSON with two string keys: "
        f'"observation" and "treatment".\n'
        f"Detected condition: {disease}\nSeverity: {severity}\n"
        f"Leaf tissue ratio: healthy={h_pct}%, yellow_stress={c_pct}%, lesion_infected={d_pct}%\n"
        f"Sensors: soil_moisture={soil}%, temperature={temp}C, humidity={humid}%\n"
        f"Keep observation to 2-3 clear sentences explaining visual + sensor correlation. "
        f"Keep treatment to 3-4 concise numbered practical action steps."
    )
    raw_text, active_model = _call_ollama_safe(prompt, expect_json=True, temperature=0.2, max_tokens=280)
    if not raw_text:
        return None, None, active_model
    try:
        start = raw_text.find("{")
        end = raw_text.rfind("}")
        if start != -1 and end != -1 and end > start:
            raw_text = raw_text[start:end + 1]
        parsed = json.loads(raw_text)
        obs = str(parsed.get("observation", "")).strip()
        tx = str(parsed.get("treatment", "")).strip()
        if obs or tx:
            return obs or None, tx or None, active_model
    except Exception:
        pass
    return None, None, active_model


def _build_rule_guidance(disease, severity, h_pct, c_pct, d_pct, soil, temp, humid):
    dl = disease.lower()
    if any(k in dl for k in ("blight", "fungal", "mold", "mildew", "rust", "rot", "spot")):
        hum_note = (
            f"Elevated humidity ({humid:.1f}%) promotes fungal spore germination and spread."
            if humid >= 70
            else f"Current humidity ({humid:.1f}%) is moderate, so infection likely started from earlier leaf wetness."
        )
        obs = (
            f"Attention map highlights lesion clusters across ~{d_pct:.1f}% of leaf tissue "
            f"(with {c_pct:.1f}% yellowing stress and {h_pct:.1f}% healthy green area). "
            f"Classified as {disease} ({severity}) at {temp:.1f} C and {soil}% soil moisture. {hum_note}"
        )
        tx = (
            "1. Isolate & Prune: Remove heavily blighted lower leaves carefully and dispose away from the crop bed.\n"
            "2. Reduce Leaf Wetness: Water at root level instead of overhead spraying and improve airflow.\n"
            "3. Preventive Protection: Apply an approved preventive fungicide suitable for this crop per label dosage.\n"
            "4. Re-Scan: Re-inspect nearby plants in 3-5 days and pause watering if soil stays wet."
        )
    elif any(k in dl for k in ("stress", "irrigation", "dry", "drought", "wilt", "deficien")):
        obs = (
            f"Leaf surface shows {h_pct:.1f}% healthy tissue, {c_pct:.1f}% chlorotic yellowing, and {d_pct:.1f}% darker stress patches. "
            f"Combined with soil {soil}%, temp {temp:.1f} C, and humidity {humid:.1f}%, readings indicate moisture/thermal stress ({disease})."
        )
        tx = (
            "1. Root-Zone Watering: Irrigate slowly at the base if soil is below 35%, or improve drainage if above 75%.\n"
            "2. Heat Protection: Provide mulching or afternoon shade when temperature exceeds 34 C.\n"
            "3. Nutrient Check: Inspect lower vs. upper leaves before applying balanced fertilizer.\n"
            "4. Follow-Up Scan: Re-test soil moisture and re-scan the leaf after 24-48 hours."
        )
    elif "healthy" in dl:
        obs = (
            f"Foliage looks vigorous with ~{h_pct:.1f}% healthy green tissue ({c_pct:.1f}% light yellowing, {d_pct:.1f}% minor spots). "
            f"Telemetry reads soil {soil}%, temperature {temp:.1f} C, and humidity {humid:.1f}%."
        )
        tx = (
            "1. Maintain Routine: Continue regular root-level watering when soil drops near 35%.\n"
            "2. Canopy Hygiene: Keep lower leaves clear of soil splash and remove dead debris.\n"
            "3. Monitoring: Continue periodic rover patrols and watch closely if humidity exceeds 78%."
        )
    else:
        obs = (
            f"Multi-modal scan classified {disease} ({severity}) with ~{h_pct:.1f}% healthy tissue, "
            f"{c_pct:.1f}% yellowing stress, and {d_pct:.1f}% lesion area at soil {soil}%, temp {temp:.1f} C, humidity {humid:.1f}%."
        )
        tx = (
            "1. Inspect Nearby Foliage: Check leaf undersides and neighboring plants for matching spots or pests.\n"
            "2. Stabilize Moisture: Water at the root zone and avoid prolonged leaf wetness.\n"
            "3. Local Verification: Consult an agronomy specialist before applying targeted sprays.\n"
            "4. Re-Scan: Capture a fresh close-up in 24-48 hours to track progression."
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


def normalize_diagnosis(raw, leaf_path: str, soil: int, temp: float, humid: float, source_label: str, pose_snapshot: dict):
    if not isinstance(raw, dict):
        raw = {"disease": str(raw)}

    sources = _flatten_nested_dicts(raw)
    disease = str(_pick_anywhere(
        sources,
        ("disease", "disease_name", "label", "prediction", "diagnosis", "class_name", "condition", "title"),
        "Analysis Complete",
    )).strip()

    conf_raw = _pick_anywhere(sources, ("confidence", "confidence_pct", "confidence_score", "ml_confidence", "score", "probability"), None)
    conf_num = _parse_float(conf_raw, None)
    if conf_num is not None:
        if 0.0 < conf_num <= 1.0:
            conf_num *= 100.0
        conf_num = round(max(0.0, min(100.0, conf_num)), 1)
        conf_str = f"{conf_num:.1f}%"
    else:
        conf_str = "N/A"

    severity = str(_pick_anywhere(sources, ("severity", "severity_level", "risk_level", "infection_level"), "Moderate")).strip()
    sev_low = severity.lower()
    dis_low = disease.lower()

    explicit_diseased = _pick_anywhere(sources, ("is_diseased", "diseased", "infected", "alert_triggered"), None)
    if explicit_diseased is not None:
        is_diseased = _parse_bool(explicit_diseased, False)
    else:
        is_diseased = ("healthy" not in dis_low) or any(k in sev_low for k in ("high", "severe", "critical", "moderate"))

    status = _pick_anywhere(sources, ("status", "health_status", "badge"), None)
    if not status:
        if any(k in sev_low for k in ("severe", "critical", "high")) and is_diseased:
            status = "CRITICAL ALERT"
        elif is_diseased:
            status = "ACTION REQUIRED"
        else:
            status = "HEALTHY CROP"
    status = str(status).strip()

    raw_action = _pick_anywhere(sources, ("action", "rover_action", "recommended_action", "closed_loop_action"), None)
    if raw_action:
        action = str(raw_action).strip()
    elif is_diseased and any(k in sev_low for k in ("severe", "critical", "high")):
        action = "PAUSE_ROVER_&_SOS_ALARM"
    elif is_diseased:
        action = "FLAG_PIN_&_INSPECT"
    else:
        action = "CONTINUE_AUTO_PATROL"

    alert_flag = bool(
        _parse_bool(_pick_anywhere(sources, ("alert_triggered", "alert"), None), False)
        or (is_diseased and any(k in sev_low for k in ("severe", "critical", "high")))
    )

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

    probs = _normalize_probs(_pick_anywhere(sources, ("class_probabilities", "probabilities", "ml_probabilities", "probs", "class_probs"), {}))
    env_risk = _compute_env_risks(soil, temp, humid)
    agronomy = compute_agronomy_indices(soil, temp, humid)

    symptoms = _pick_anywhere(sources, ("symptoms", "observation", "vision_observation", "explanation", "findings", "reason", "summary", "description", "diagnosis_summary"), None)
    treatment = _pick_anywhere(sources, ("treatment", "remedy", "treatment_plan", "recommendation", "recommendations", "protocol", "cure", "advice", "llm_advice", "llm_response", "agronomist_advice", "management", "solution", "action_plan"), None)

    symptoms = str(symptoms).strip() if symptoms else ""
    treatment = str(treatment).strip() if treatment else ""
    llm_engine = "AI Brain Pipeline"

    if not symptoms or not treatment:
        oll_obs, oll_tx, active_model = _query_local_ollama(disease, severity, h_pct, c_pct, d_pct, soil, temp, humid)
        if oll_obs or oll_tx:
            if not symptoms and oll_obs:
                symptoms = oll_obs
            if not treatment and oll_tx:
                treatment = oll_tx
            llm_engine = f"Local Ollama ({active_model or OLLAMA_MODEL})"

    if not symptoms or not treatment:
        fb_obs, fb_tx = _build_rule_guidance(disease, severity, h_pct, c_pct, d_pct, soil, temp, humid)
        if not symptoms:
            symptoms = fb_obs
        if not treatment:
            treatment = fb_tx
        if llm_engine == "AI Brain Pipeline":
            llm_engine = "Agronomy Fallback Engine"

    raw_heat = _pick_anywhere(sources, ("heatmap_image", "heatmap_path", "heatmap"), "latest_heatmap.jpg")
    heat_name = _extract_filename(raw_heat, "latest_heatmap.jpg")
    if not os.path.exists(os.path.join(UPLOAD_DIR, heat_name)):
        heat_name = "latest_heatmap.jpg" if os.path.exists(os.path.join(UPLOAD_DIR, "latest_heatmap.jpg")) else None

    arch = str(_pick_anywhere(sources, ("architecture", "model", "pipeline"), "3-Stage Local AI Brain")).strip()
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
        "agronomy": agronomy,
        "symptoms": symptoms,
        "treatment": treatment,
        "soil_used": soil,
        "temp_used": round(float(temp), 1),
        "humid_used": round(float(humid), 1),
        "coord_x_cm": pose_snapshot.get("x_cm", 0.0),
        "coord_y_cm": pose_snapshot.get("y_cm", 0.0),
    }


def build_status_payload():
    with state_lock:
        rover_connected = bool(state["rover_connected"])
        rover_ip = state["rover_ip"]
        latest_diag = dict(state["latest_diagnosis"]) if isinstance(state["latest_diagnosis"], dict) else None
        latest_leaf = _extract_filename(state.get("last_image_url"), "latest_leaf.jpg")
        latest_heat = _extract_filename(state.get("last_heatmap_url"), "latest_heatmap.jpg")
        live_agronomy = compute_agronomy_indices(state["soil_moisture"], state["temperature"], state["humidity"])

        payload = dict(state)
        payload.update({
            "robot_connected": rover_connected,
            "active_endpoint": rover_ip if rover_ip else "Searching...",
            "disease_alert": bool(state["disease_alert"]),
            "agronomy": live_agronomy,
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
            "pose": dict(state["pose"]),
            "trajectory": list(state["trajectory"]),
            "field_pins": list(state["field_pins"]),
            "copilot_chat": list(state["copilot_chat"]),
        })
        return payload


def probe_rover_ip(ip: str):
    try:
        r = requests.get(f"http://{ip}/status", timeout=0.8)
        if r.status_code == 200 and "soil_moisture" in r.json():
            return ip
    except Exception:
        pass
    return None


def discover_rover():
    my_ips = get_all_local_ips()
    candidates = ["agribot.local", "192.168.4.1"]
    seen_prefixes = set()

    for my_ip in my_ips:
        parts = my_ip.split(".")
        if len(parts) == 4:
            prefix = ".".join(parts[:3])
            if prefix not in seen_prefixes:
                seen_prefixes.add(prefix)
                for i in range(1, 255):
                    cand = f"{prefix}.{i}"
                    if cand not in my_ips:
                        candidates.append(cand)

    with ThreadPoolExecutor(max_workers=25) as pool:
        for found in pool.map(probe_rover_ip, candidates):
            if found:
                return found
    return None


def rover_telemetry_worker():
    global prev_station_ready, last_kinematic_ts
    last_scan_attempt = 0.0

    while True:
        now = time.time()
        dt = now - last_kinematic_ts
        last_kinematic_ts = now

        with state_lock:
            rover_ip = state["rover_ip"]
            update_dead_reckoning_locked(state["command"], state["speed"], dt)

        if not rover_ip and (now - last_scan_attempt > 3.5):
            last_scan_attempt = now
            found_ip = discover_rover()
            if found_ip:
                with state_lock:
                    state["rover_ip"] = found_ip
                rover_ip = found_ip
                print(f"[ROVER LINKED] Main ESP32 DevKit found at http://{found_ip}")

        if rover_ip:
            try:
                r = requests.get(f"http://{rover_ip}/status", timeout=1.5)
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
                        state["last_audio"] = data.get("last_audio", "NONE")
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

        time.sleep(0.6)


# =========================================================================
# 1-CLICK PRINTABLE FARM HEALTH CERTIFICATE (HTML REPORT)
# =========================================================================
def _file_to_data_uri(filepath: str) -> str:
    if not filepath or not os.path.exists(filepath):
        return ""
    try:
        with open(filepath, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    except Exception:
        return ""


def generate_printable_certificate_html() -> str:
    with state_lock:
        diag = dict(state["latest_diagnosis"]) if isinstance(state["latest_diagnosis"], dict) else None
        hist = list(state["history_table"])
        pose = dict(state["pose"])
        soil = state["soil_moisture"]
        temp = state["temperature"]
        hum = state["humidity"]

    agro = diag.get("agronomy") if (diag and isinstance(diag.get("agronomy"), dict)) else compute_agronomy_indices(soil, temp, hum)
    leaf_uri = _file_to_data_uri(os.path.join(UPLOAD_DIR, "latest_leaf.jpg"))
    heat_uri = _file_to_data_uri(os.path.join(UPLOAD_DIR, "latest_heatmap.jpg"))
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    disease = diag.get("disease", "No Leaf Scanned Yet") if diag else "No Leaf Scanned Yet"
    status = diag.get("status", "STANDBY") if diag else "STANDBY"
    conf = diag.get("confidence", "N/A") if diag else "N/A"
    sev = diag.get("severity", "N/A") if diag else "N/A"
    h_pct = diag.get("healthy_area_pct", 0.0) if diag else 0.0
    c_pct = diag.get("chlorotic_area_pct", 0.0) if diag else 0.0
    d_pct = diag.get("diseased_area_pct", 0.0) if diag else 0.0
    symptoms = str(diag.get("symptoms", "Run a leaf scan to populate diagnostic observations.")).replace("\n", "<br>") if diag else "Run a leaf scan to populate diagnostic observations."
    treatment = str(diag.get("treatment", "Run a leaf scan to generate an agronomist treatment plan.")).replace("\n", "<br>") if diag else "Run a leaf scan to generate an agronomist treatment plan."

    rows_html = ""
    for r in hist[:15]:
        rows_html += (
            f"<tr><td>{r.get('Timestamp','')}</td><td>{r.get('Source','')}</td>"
            f"<td><b>{r.get('Disease','')}</b></td><td>{r.get('Severity','')}</td>"
            f"<td>{r.get('Confidence','')}</td><td>{r.get('Healthy %',0)}% / {r.get('Diseased %',0)}%</td>"
            f"<td>({r.get('X (cm)',0)}, {r.get('Y (cm)',0)})</td></tr>"
        )
    if not rows_html:
        rows_html = "<tr><td colspan='7' style='text-align:center;color:#64748b;'>No scans recorded in this session yet.</td></tr>"

    img_block = ""
    if leaf_uri or heat_uri:
        img_block = "<div class='img-grid'>"
        if leaf_uri:
            img_block += f"<div class='img-box'><img src='{leaf_uri}'><div class='cap'>1. Captured / Uploaded Leaf Sample</div></div>"
        if heat_uri:
            img_block += f"<div class='img-box'><img src='{heat_uri}'><div class='cap'>2. Grad-CAM Lesion Attention Map</div></div>"
        img_block += "</div>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>TERRAGENESIS AI — Farm Health & Pathology Certificate</title>
<style>
  body {{ font-family: 'Segoe UI', system-ui, sans-serif; background: #f1f5f9; color: #0f172a; margin: 0; padding: 24px; }}
  .sheet {{ max-width: 920px; margin: 0 auto; background: #ffffff; border-radius: 16px; padding: 32px 36px; box-shadow: 0 12px 36px rgba(15,23,42,0.10); border-top: 6px solid #059669; }}
  .top {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #e2e8f0; padding-bottom: 16px; margin-bottom: 20px; }}
  .brand {{ font-size: 22px; font-weight: 800; color: #0f172a; }}
  .brand span {{ color: #059669; }}
  .meta {{ font-size: 12px; color: #475569; text-align: right; }}
  .hero {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 12px; padding: 16px 20px; margin-bottom: 18px; display: flex; justify-content: space-between; align-items: center; }}
  .badge {{ background: #dcfce7; color: #166534; padding: 6px 14px; border-radius: 999px; font-weight: 800; font-size: 12px; }}
  .grid4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 18px; }}
  .kpi {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 12px; }}
  .kpi-l {{ font-size: 11px; color: #64748b; font-weight: 700; text-transform: uppercase; }}
  .kpi-v {{ font-size: 17px; font-weight: 800; color: #0f172a; margin-top: 4px; }}
  .img-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 18px; }}
  .img-box {{ border: 1px solid #e2e8f0; border-radius: 10px; padding: 8px; text-align: center; background: #f8fafc; }}
  .img-box img {{ width: 100%; max-height: 240px; object-fit: contain; border-radius: 6px; }}
  .cap {{ font-size: 11.5px; color: #475569; font-weight: 600; margin-top: 6px; }}
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 20px; }}
  .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-left: 4px solid #0284c7; border-radius: 10px; padding: 14px; font-size: 13px; line-height: 1.6; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12px; margin-top: 8px; }}
  th, td {{ border: 1px solid #e2e8f0; padding: 8px 10px; text-align: left; }}
  th {{ background: #f1f5f9; font-weight: 700; }}
  .print-btn {{ background: #059669; color: #fff; border: none; padding: 10px 18px; border-radius: 8px; font-weight: 700; cursor: pointer; margin-bottom: 14px; }}
  @media print {{ .print-btn {{ display: none; }} body {{ background: #fff; padding: 0; }} .sheet {{ box-shadow: none; }} }}
</style>
</head>
<body>
  <div class="sheet">
    <button class="print-btn" onclick="window.print()">🖨️ Print / Save as PDF Certificate</button>
    <div class="top">
      <div><div class="brand">🌱 TERRAGENESIS <span>AI</span> — Crop Health Certificate</div>
      <div style="font-size:12.5px;color:#64748b;margin-top:3px;">Autonomous Edge Rover Telemetry • Grad-CAM Vision • Random Forest Fusion</div></div>
      <div class="meta">Generated: <b>{now_str}</b><br>Rover Position: <b>({pose['x_cm']} cm, {pose['y_cm']} cm)</b></div>
    </div>
    <div class="hero">
      <div><div style="font-size:11px;color:#64748b;font-weight:700;">PRIMARY DIAGNOSIS</div>
      <div style="font-size:21px;font-weight:800;margin-top:2px;">{disease}</div>
      <div style="font-size:12px;color:#475569;margin-top:3px;">Confidence: <b>{conf}</b> · Severity: <b>{sev}</b> · Tissue: Healthy {h_pct}% | Stress {c_pct}% | Lesion {d_pct}%</div></div>
      <div class="badge">{status}</div>
    </div>
    <div class="grid4">
      <div class="kpi"><div class="kpi-l">Soil Moisture</div><div class="kpi-v">{soil}%</div></div>
      <div class="kpi"><div class="kpi-l">Vapor Pressure Deficit</div><div class="kpi-v">{agro['vpd_kpa']} kPa</div></div>
      <div class="kpi"><div class="kpi-l">Dew Point / Spread</div><div class="kpi-v">{agro['dew_point_c']}°C (Δ{agro['dew_spread_c']}°)</div></div>
      <div class="kpi"><div class="kpi-l">Smart Irrigation Dose</div><div class="kpi-v">{agro['irrigation_ml']} mL/plant</div></div>
    </div>
    {img_block}
    <div class="two-col">
      <div class="card"><b>🔬 Multi-Modal Vision + Telemetry Observation</b><br><br>{symptoms}</div>
      <div class="card" style="border-left-color:#059669;"><b>💊 Agronomist Treatment Protocol</b><br><br>{treatment}</div>
    </div>
    <div style="font-size:14px;font-weight:800;margin-bottom:4px;">📋 Session Field Scan Audit Log</div>
    <table>
      <thead><tr><th>Timestamp</th><th>Source</th><th>Condition</th><th>Severity</th><th>Confidence</th><th>Healthy / Lesion</th><th>Field (X, Y)</th></tr></thead>
      <tbody>{rows_html}</tbody>
    </table>
  </div>
</body>
</html>"""


# =========================================================================
# FLASK HTTP ROUTES
# =========================================================================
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


@app.route("/api/set_rover_ip", methods=["GET", "POST"])
def api_set_rover_ip():
    data = request.get_json(silent=True) or request.values
    ip = str(data.get("ip", "")).strip().replace("http://", "").replace("https://", "").strip("/")
    if not ip:
        return jsonify({"status": "error", "message": "Missing IP"}), 400
    found = probe_rover_ip(ip)
    if found:
        with state_lock:
            state["rover_ip"] = found
            state["rover_connected"] = True
        return jsonify({"status": "ok", "rover_ip": found})
    return jsonify({"status": "unreachable", "message": f"Could not reach http://{ip}/status"}), 502


@app.route("/api/reset_map", methods=["POST"])
def api_reset_map():
    with state_lock:
        state["pose"] = {"x_cm": 0.0, "y_cm": 0.0, "heading_deg": 90.0, "total_dist_cm": 0.0}
        state["trajectory"] = [{"x": 0.0, "y": 0.0, "cmd": "stop"}]
        state["field_pins"] = []
    return jsonify({"status": "map_reset"})


@app.route("/api/audio", methods=["GET", "POST"])
def api_audio():
    data = request.get_json(silent=True) or request.values
    pattern = str(data.get("pattern", "beep")).strip().lower()
    with state_lock:
        rover_ip = state["rover_ip"]
        state["last_audio"] = pattern.upper()
    if rover_ip:
        try:
            requests.get(f"http://{rover_ip}/audio?pattern={pattern}", timeout=1.0)
            return jsonify({"status": "ok", "pattern": pattern, "sent_to_rover": True})
        except Exception:
            pass
    return jsonify({"status": "queued_offline", "pattern": pattern, "sent_to_rover": False})


@app.route("/api/copilot", methods=["POST"])
def api_copilot():
    data = request.get_json(silent=True) or request.values
    question = str(data.get("question", "")).strip()
    web_mode = str(data.get("web_mode", "auto")).strip().lower()
    if not question:
        return jsonify({"error": "Empty question"}), 400

    with state_lock:
        soil = state["soil_moisture"]
        temp = state["temperature"]
        hum = state["humidity"]
        pose = dict(state["pose"])
        diag = dict(state["latest_diagnosis"]) if isinstance(state["latest_diagnosis"], dict) else None
        pins_count = len(state["field_pins"])

    agro = compute_agronomy_indices(soil, temp, hum)
    diag_summary = (
        f"Latest leaf scan: {diag.get('disease')} (Severity: {diag.get('severity')}, "
        f"Confidence: {diag.get('confidence')}, Healthy: {diag.get('healthy_area_pct')}%, "
        f"Lesion: {diag.get('diseased_area_pct')}%). Treatment: {diag.get('treatment')}"
        if diag else "No leaf image has been scanned yet."
    )

    # Smart Real-Time Web + Weather Lookup (fails silently if offline)
    web_context, web_sources, web_used = _smart_web_context(question, web_mode=web_mode)
    now_human = datetime.now().strftime("%A, %d %B %Y, %I:%M %p")

    answer = ""
    source = f"Local Ollama ({OLLAMA_MODEL})"

    if _ollama_is_reachable():
        web_section = (
            f"\n\nREAL-TIME INTERNET & WEATHER DATA (TRUST THIS FOR TODAY'S INFO):\n{web_context}"
            if web_context else ""
        )
        prompt = (
            f"You are TERRA-BOT (TERRAGENESIS AI), an expert precision agriculture & plant pathology co-pilot.\n"
            f"Current Date & Time: {now_human}\n"
            f"Instructions:\n"
            f"- Answer directly in 2-3 short, crisp sentences (max 55 words) so response and speech stay fast.\n"
            f"- LANGUAGE RULE FOR CLEAR VOICE: If the user asks in Hindi or Hinglish, write Hindi words in pure Devanagari script (हिंदी) while keeping technical terms like VPD, Soil Moisture, Neem Oil, Mancozeb in English. If the user asks in pure English, reply in pure clear English.\n"
            f"- Keep sentences short and natural so voice speech sounds clear.\n"
            f"- Use LIVE ROVER TELEMETRY for crop/irrigation/rover questions, and REAL-TIME INTERNET & WEATHER DATA when provided.\n"
            f"- Never invent today's mandi prices or live weather if no internet data is provided.\n\n"
            f"LIVE ROVER TELEMETRY:\n"
            f"- Soil Moisture: {soil}% | Air Temp: {temp}°C | Humidity: {hum}%\n"
            f"- VPD: {agro['vpd_kpa']} kPa ({agro['vpd_status']})\n"
            f"- Dew Point: {agro['dew_point_c']}°C (Spread: {agro['dew_spread_c']}°C, {agro['wetness_label']})\n"
            f"- Recommended Irrigation: {agro['irrigation_ml']} mL/plant ({agro['irrigation_note']})\n"
            f"- Field Position: ({pose['x_cm']} cm, {pose['y_cm']} cm), Total Scanned Plants: {pins_count}\n"
            f"- {diag_summary}"
            f"{web_section}\n\n"
            f"USER QUESTION: {question}"
        )
        reply_txt, active_model = _call_ollama_safe(prompt, expect_json=False, temperature=0.3, max_tokens=150)
        if reply_txt:
            answer = reply_txt
            source = f"Local Ollama ({active_model})" + (" + 🌐 Live Web" if web_used else "")

    if not answer:
        source = "Agronomy Rule Co-Pilot" + (" + 🌐 Live Web" if web_used else " (Offline)")
        base_msg = (
            f"Live Telemetry (Soil {soil}%, Temp {temp}°C, RH {hum}%, VPD {agro['vpd_kpa']} kPa): "
            f"{agro['irrigation_note']}. Canopy: {agro['wetness_label']} (Dew point {agro['dew_point_c']}°C). "
            + (f"Latest scan: {diag.get('disease')} ({diag.get('severity')})." if diag else "Scan a leaf for pathology specifics.")
        )
        answer = f"{web_context}\n\n{base_msg}" if web_context else base_msg

    ts = datetime.now().strftime("%H:%M:%S")
    with state_lock:
        state["copilot_chat"].append({
            "ts": ts,
            "q": question,
            "a": answer,
            "engine": source,
            "web_used": web_used,
            "sources": web_sources,
        })
        state["copilot_chat"] = state["copilot_chat"][-12:]

    return jsonify({
        "status": "ok",
        "answer": answer,
        "engine": source,
        "web_used": web_used,
        "sources": web_sources,
        "timestamp": ts,
    })

# =========================================================================
# NEURAL HINDI + ENGLISH VOICE ENGINE (EDGE-TTS WITH CORS SUPPORT)
# =========================================================================
ALLOWED_TTS_VOICES = {
    "hi-IN-MadhurNeural",   # Natural Hindi + English (Male)
    "hi-IN-SwaraNeural",    # Natural Hindi + English (Female)
    "en-IN-PrabhatNeural",  # Natural Indian English (Male)
    "en-IN-NeerjaNeural",   # Natural Indian English (Female)
}


def _clean_text_for_speech(text: str) -> str:
    t = str(text or "")
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"[*_`#>•●⚡🤖🌿💧🌡️🌦️🌾💊🔬🛡️📋🔊🔇]", " ", t)
    t = t.replace("°C", " degree Celsius ").replace("kPa", " kilopascal ").replace("mL", " ml ")
    t = re.sub(r"\s+", " ", t).strip()
    return t[:900]


async def _synth_edge_tts_bytes(text: str, voice: str, rate: str = "+0%") -> bytes:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    buf = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk.get("type") == "audio":
            buf.write(chunk["data"])
    return buf.getvalue()


@app.route("/api/tts", methods=["POST", "OPTIONS"])
def api_tts():
    if request.method == "OPTIONS":
        resp = Response("", status=204)
        resp.headers["Access-Control-Allow-Origin"] = "*"
        resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
        resp.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
        return resp

    if not HAS_EDGE_TTS:
        resp = jsonify({"error": "edge-tts not installed"})
        resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp, 503

    data = request.get_json(silent=True) or {}
    clean_text = _clean_text_for_speech(data.get("text", ""))
    if not clean_text:
        resp = jsonify({"error": "Empty text"})
        resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp, 400

    req_voice = str(data.get("voice", "auto")).strip()
    if req_voice in ALLOWED_TTS_VOICES:
        chosen_voice = req_voice
    else:
        has_hindi = bool(re.search(r"[\u0900-\u097F]", clean_text))
        chosen_voice = "hi-IN-MadhurNeural" if has_hindi else "en-IN-PrabhatNeural"

    try:
        audio_bytes = asyncio.run(_synth_edge_tts_bytes(clean_text, chosen_voice, rate="+12%"))
        if not audio_bytes:
            raise RuntimeError("Empty audio stream")
        resp = Response(audio_bytes, mimetype="audio/mpeg")
        resp.headers["Access-Control-Allow-Origin"] = "*"
        resp.headers["Cache-Control"] = "no-store"
        return resp
    except Exception as e:
        print(f"[TTS WARN] {e}")
        resp = jsonify({"error": str(e)})
        resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp, 502
    
@app.route("/api/report_html", methods=["GET"])
def api_report_html():
    html_doc = generate_printable_certificate_html()
    return Response(
        html_doc,
        mimetype="text/html",
        headers={"Content-Disposition": "attachment; filename=TERRAGENESIS_Farm_Health_Certificate.html"},
    )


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
        state["field_pins"] = []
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
        pose_snap = dict(state["pose"])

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

    diagnosis = normalize_diagnosis(raw_diag, leaf_path, soil, temp, humid, source_label, pose_snap)

    history_row = {
        "Timestamp": diagnosis["timestamp"],
        "Source": diagnosis["source"],
        "Disease": diagnosis["disease"],
        "Severity": diagnosis["severity"],
        "Confidence": diagnosis["confidence"],
        "Healthy %": diagnosis["healthy_area_pct"],
        "Diseased %": diagnosis["diseased_area_pct"],
        "VPD (kPa)": diagnosis["agronomy"]["vpd_kpa"],
        "Irrigation (mL)": diagnosis["agronomy"]["irrigation_ml"],
        "X (cm)": pose_snap["x_cm"],
        "Y (cm)": pose_snap["y_cm"],
        "Status": diagnosis["status"],
    }

    pin_entry = {
        "x": pose_snap["x_cm"],
        "y": pose_snap["y_cm"],
        "disease": diagnosis["disease"],
        "is_diseased": diagnosis["is_diseased"],
        "severity": diagnosis["severity"],
        "confidence": diagnosis["confidence"],
        "timestamp": diagnosis["timestamp"],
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
        state["field_pins"].append(pin_entry)
        state["field_pins"] = state["field_pins"][-50:]

    if diagnosis.get("alert_triggered") and rover_ip:
        try:
            requests.get(f"http://{rover_ip}/alert", timeout=1.2)
            print("[CLOSED-LOOP SOS] Severe leaf infection -> Rover halted & SOS alarm sounded!")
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
            requests.get(f"http://{rover_ip}/control?cmd={cmd}&speed={speed}", timeout=1.2)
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
            requests.get(f"http://{rover_ip}/auto?enabled={1 if enabled else 0}", timeout=1.2)
        except Exception:
            pass
    return jsonify({"status": "ok", "autonomous": enabled, "autonomous_mode": enabled})

@app.route("/mobile_cam")
def mobile_cam():
    return """
    <!DOCTYPE html>
    <html>
    <head>
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>AGRIBOT Phone Leaf Scanner</title>
      <style>
        body { background:#0b0f14; color:#e6edf3; font-family:sans-serif; text-align:center; padding:16px; }
        video, img { width:100%; max-width:420px; border-radius:12px; border:2px solid #84cc16; }
        button { background:#84cc16; color:#0b0f14; font-weight:bold; font-size:18px; padding:14px 24px; border:none; border-radius:10px; margin:12px 0; width:100%; max-width:420px; }
        .card { background:#161b22; padding:14px; border-radius:12px; max-width:420px; margin:12px auto; text-align:left; }
      </style>
    </head>
    <body>
      <h2>AGRIBOT Mobile Vision Node</h2>
      <video id="vid" autoplay playsinline></video>
      <canvas id="cvs" style="display:none;"></canvas>
      <button onclick="scanLeaf()">Capture & Analyze Leaf</button>
      <div id="res" class="card">Camera ready. Point at leaf and tap Capture.</div>
      <script>
        navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } })
          .then(s => document.getElementById('vid').srcObject = s)
          .catch(e => document.getElementById('res').innerText = "Camera permission error: " + e);

        async function scanLeaf() {
          const v = document.getElementById('vid'), c = document.getElementById('cvs'), r = document.getElementById('res');
          c.width = v.videoWidth || 640; c.height = v.videoHeight || 480;
          c.getContext('2d').drawImage(v, 0, 0, c.width, c.height);
          r.innerText = "Analyzing leaf with AI + Grad-CAM...";
          c.toBlob(async (blob) => {
            const res = await fetch('/api/predict', { method: 'POST', headers: {'Content-Type': 'image/jpeg'}, body: blob });
            const data = await res.json();
            r.innerHTML = "<b>Diagnosis:</b> " + (data.prediction || data.disease || "Done") +
                          "<br><b>Confidence:</b> " + (data.confidence || "-") +
                          "<br><br><i>Dashboard updated! Check 03 // Leaf Scan & Pathology.</i>";
          }, 'image/jpeg', 0.9);
        }
      </script>
    </body>
    </html>
    """

if __name__ == "__main__":
    threading.Thread(target=rover_telemetry_worker, daemon=True).start()
    threading.Thread(target=warmup_ollama_background, daemon=True).start()
    all_ips = get_all_local_ips()
    print(f"[AGRIBOT SERVER] Starting on http://0.0.0.0:5000 | Model: {OLLAMA_MODEL} | Web Search: {HAS_DDGS}")
    print(f"[NETWORK] Laptop IPs: {', '.join(all_ips)}")
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)