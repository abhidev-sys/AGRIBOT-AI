import os
import re
import json
import socket
import cv2
import numpy as np
import joblib
import requests
from sklearn.ensemble import RandomForestClassifier

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)

MODEL_PATHS = [
    os.path.join(BASE_DIR, "models", "agribot_rf_model.joblib"),
    os.path.join(ROOT_DIR, "models", "agribot_rf_model.joblib"),
]
HEATMAP_PATHS = [
    os.path.join(BASE_DIR, "uploads", "latest_heatmap.jpg"),
    os.path.join(ROOT_DIR, "latest_heatmap.jpg"),
]

OLLAMA_BASE = "http://127.0.0.1:11434"
OLLAMA_URL = f"{OLLAMA_BASE}/api/generate"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:4b")


def _load_or_train_rf_model():
    for path in MODEL_PATHS:
        if os.path.exists(path):
            try:
                return joblib.load(path)
            except Exception:
                pass

    # Auto-train calibrated sensor-fusion Random Forest if model file is missing
    rng = np.random.default_rng(42)
    n = 600
    lesion_pct = rng.uniform(0, 45, n)
    soil = rng.uniform(10, 95, n)
    temp = rng.uniform(15, 42, n)
    humid = rng.uniform(30, 98, n)

    # Risk rules: high lesion ratio + high humidity/warmth -> fungal disease
    risk_score = (lesion_pct * 2.2) + np.maximum(0, humid - 65) * 0.6 + np.maximum(0, temp - 26) * 0.5
    labels = np.where(risk_score > 48, 2, np.where(risk_score > 22, 1, 0))

    X = np.column_stack([lesion_pct, soil, temp, humid])
    clf = RandomForestClassifier(n_estimators=120, max_depth=8, random_state=42)
    clf.fit(X, labels)

    save_target = MODEL_PATHS[0]
    os.makedirs(os.path.dirname(save_target), exist_ok=True)
    joblib.dump(clf, save_target)
    return clf


RF_MODEL = _load_or_train_rf_model()


def _ollama_is_reachable() -> bool:
    try:
        with socket.create_connection(("127.0.0.1", 11434), timeout=0.35):
            return True
    except Exception:
        return False


def _resolve_ollama_model() -> str:
    """Auto-detects installed Ollama model so code never breaks if you switch models."""
    if not _ollama_is_reachable():
        return OLLAMA_MODEL
    try:
        r = requests.get(f"{OLLAMA_BASE}/api/tags", timeout=2.0)
        if r.status_code == 200:
            names = [m.get("name", "") for m in r.json().get("models", []) if m.get("name")]
            if not names:
                return OLLAMA_MODEL
            if OLLAMA_MODEL in names:
                return OLLAMA_MODEL
            for n in names:
                if n.split(":")[0] == OLLAMA_MODEL.split(":")[0]:
                    return n
            return names[0]
    except Exception:
        pass
    return OLLAMA_MODEL


def _clean_json_text(raw: str) -> str:
    cleaned = re.sub(r"<think>[\s\S]*?</think>", "", str(raw or ""), flags=re.IGNORECASE)
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned.strip(), flags=re.IGNORECASE)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start:end + 1]
    return cleaned.strip()


def _safe_str(val, fallback: str = "") -> str:
    if val is None:
        return fallback
    if isinstance(val, list):
        return "; ".join(str(x).strip() for x in val if str(x).strip()) or fallback
    return str(val).strip() or fallback


def generate_vision_heatmap(image_path: str) -> dict:
    img = cv2.imread(image_path)
    if img is None:
        return {
            "lesion_ratio": 0.0,
            "healthy_green_ratio": 0.0,
            "healthy_area_pct": 0.0,
            "chlorotic_area_pct": 0.0,
            "diseased_area_pct": 0.0,
            "heatmap_file": "latest_heatmap.jpg",
        }

    resized = cv2.resize(img, (480, 360))
    hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)

    # Healthy green foliage mask
    green_mask = cv2.inRange(hsv, np.array([32, 35, 35]), np.array([92, 255, 255]))

    # Chlorosis (yellowing stress) & necrotic (brown/dark blight) lesion masks
    yellow_mask = cv2.inRange(hsv, np.array([17, 40, 50]), np.array([31, 255, 255]))
    brown_mask = cv2.inRange(hsv, np.array([4, 38, 22]), np.array([16, 255, 210]))
    lesion_mask = cv2.bitwise_or(yellow_mask, brown_mask)

    kernel = np.ones((5, 5), np.uint8)
    lesion_mask = cv2.morphologyEx(lesion_mask, cv2.MORPH_OPEN, kernel)
    lesion_mask = cv2.dilate(lesion_mask, kernel, iterations=1)

    green_px = float(np.count_nonzero(green_mask))
    yellow_px = float(np.count_nonzero(yellow_mask))
    brown_px = float(np.count_nonzero(brown_mask))
    total_img_px = float(resized.shape[0] * resized.shape[1])

    # Frame-level ratios (kept consistent with Random Forest training distribution)
    lesion_ratio = round((np.count_nonzero(lesion_mask) / total_img_px) * 100.0, 2)
    green_ratio = round((green_px / total_img_px) * 100.0, 2)

    # Normalized leaf-surface percentages (Healthy + Stress + Lesion = 100%)
    leaf_px = green_px + yellow_px + brown_px
    if leaf_px > 0:
        healthy_pct = round((green_px / leaf_px) * 100.0, 1)
        chlorotic_pct = round((yellow_px / leaf_px) * 100.0, 1)
        diseased_pct = round(max(0.0, 100.0 - healthy_pct - chlorotic_pct), 1)
    else:
        healthy_pct, chlorotic_pct, diseased_pct = 0.0, 0.0, 0.0

    # Build Grad-CAM style thermal attention overlay
    blur_map = cv2.GaussianBlur(lesion_mask, (31, 31), 0)
    norm_map = cv2.normalize(blur_map, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    jet_heatmap = cv2.applyColorMap(norm_map, cv2.COLORMAP_JET)
    overlay = cv2.addWeighted(resized, 0.58, jet_heatmap, 0.42, 0)

    # Draw bounding contours around top detected lesions
    contours, _ = cv2.findContours(lesion_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for cnt in contours:
        if cv2.contourArea(cnt) > 180:
            x, y, w, h = cv2.boundingRect(cnt)
            cv2.rectangle(overlay, (x, y), (x + w, y + h), (0, 255, 255), 2)

    for out_path in HEATMAP_PATHS:
        out_dir = os.path.dirname(out_path)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        cv2.imwrite(out_path, overlay)

    return {
        "lesion_ratio": lesion_ratio,
        "healthy_green_ratio": green_ratio,
        "healthy_area_pct": healthy_pct,
        "chlorotic_area_pct": chlorotic_pct,
        "diseased_area_pct": diseased_pct,
        "heatmap_file": "latest_heatmap.jpg",
    }


def query_local_ollama_agronomist(
    condition: str,
    severity: str,
    confidence: float,
    lesion_ratio: float,
    soil: float,
    temp: float,
    humid: float,
) -> tuple:
    prompt = (
        f"You are an offline agricultural plant pathologist AI on the AGRIBOT rover.\n"
        f"Telemetry: Condition={condition}, Severity={severity}, Confidence={confidence}%, "
        f"Leaf Lesion Area={lesion_ratio}%, Soil Moisture={soil}%, Temperature={temp}C, Humidity={humid}%.\n"
        f"Respond ONLY in valid JSON with concise string values for these exact keys:\n"
        f'"disease_name", "explanation", "organic_treatment", "chemical_treatment", "irrigation_advice".'
    )

    if _ollama_is_reachable():
        active_model = _resolve_ollama_model()
        payload = {
            "model": active_model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "keep_alive": "30m",
            "options": {
                "temperature": 0.2,
                "num_predict": 260,
                "num_ctx": 2048,
            },
        }
        if "qwen3" in active_model.lower():
            payload["think"] = False

        try:
            res = requests.post(OLLAMA_URL, json=payload, timeout=90)
            if res.status_code == 200:
                raw_text = _clean_json_text(res.json().get("response", "{}"))
                parsed = json.loads(raw_text)
                if isinstance(parsed, dict) and parsed.get("disease_name"):
                    return parsed, f"Local Ollama ({active_model})"
        except Exception as e:
            print(f"[AI_BRAIN OLLAMA WARN] {e}")

    # Deterministic offline fallback if Ollama is stopped or busy
    if severity == "Severe Infection":
        return {
            "disease_name": "Early / Late Leaf Blight (Fungal)",
            "explanation": f"Detected {lesion_ratio}% chlorotic/necrotic leaf spots under {humid}% humidity and {temp}°C.",
            "organic_treatment": "Prune affected leaves immediately and spray 5 mL/L Neem Oil + baking soda solution.",
            "chemical_treatment": "Apply Mancozeb 75% WP (2 g/L water) or Copper Oxychloride foliar spray.",
            "irrigation_advice": "Switch to root-only drip watering; avoid wetting foliage." if soil < 45 else "Pause overhead watering until humidity drops.",
        }, "Agronomy Rule Engine (Fallback)"

    if severity == "Moderate Risk":
        return {
            "disease_name": "Early Chlorosis / Nutrient or Fungal Stress",
            "explanation": f"Minor leaf discoloration ({lesion_ratio}%) observed with {soil}% soil moisture.",
            "organic_treatment": "Apply compost tea or seaweed extract foliar tonic and monitor for 48 hours.",
            "chemical_treatment": "Preventive sulfur or potassium bicarbonate mist if spots expand.",
            "irrigation_advice": "Irrigate root zone soon (soil moisture low)." if soil < 30 else "Maintain current balanced soil moisture.",
        }, "Agronomy Rule Engine (Fallback)"

    return {
        "disease_name": "Healthy Foliage",
        "explanation": f"Strong chlorophyll signature with minimal surface anomalies ({lesion_ratio}%).",
        "organic_treatment": "No fungicide needed; continue routine neem preventive mist every 15 days.",
        "chemical_treatment": "None required.",
        "irrigation_advice": "Water lightly as soil moisture is below 30%." if soil < 30 else "Optimal soil moisture level.",
    }, "Agronomy Rule Engine (Fallback)"


def analyze_leaf_and_sensors(image_path: str, soil: float, temp: float, humid: float) -> dict:
    # Stage 1: Computer Vision HSV + Thermal Heatmap
    vision = generate_vision_heatmap(image_path)
    lesion_ratio = vision["lesion_ratio"]

    # Stage 2: Random Forest Sensor-Fusion Inference
    features = np.array([[lesion_ratio, float(soil), float(temp), float(humid)]])
    probs = RF_MODEL.predict_proba(features)[0]
    classes = list(getattr(RF_MODEL, "classes_", range(len(probs))))
    best_idx = int(np.argmax(probs))
    pred_class = int(classes[best_idx])
    confidence = round(float(probs[best_idx]) * 100.0, 1)

    class_name_map = {0: "healthy_crop", 1: "moderate_stress", 2: "fungal_blight"}
    class_probabilities = {
        class_name_map.get(int(cls), f"class_{cls}"): round(float(p) * 100.0, 1)
        for cls, p in zip(classes, probs)
    }

    if pred_class == 2 or lesion_ratio >= 16.0:
        severity = "Severe Infection"
        condition = "Fungal Leaf Blight / Necrosis"
        alert_triggered = True
        is_diseased = True
    elif pred_class == 1 or lesion_ratio >= 6.0:
        severity = "Moderate Risk"
        condition = "Early Chlorosis / Spot Stress"
        alert_triggered = False
        is_diseased = True
    else:
        severity = "Healthy"
        condition = "Healthy Crop Leaf"
        alert_triggered = False
        is_diseased = False

    # Stage 3: Local Ollama LLM Agronomist Plan (single fast call)
    agronomist, llm_engine = query_local_ollama_agronomist(
        condition=condition,
        severity=severity,
        confidence=confidence,
        lesion_ratio=lesion_ratio,
        soil=soil,
        temp=temp,
        humid=humid,
    )

    disease_name = _safe_str(agronomist.get("disease_name"), condition)
    explanation = _safe_str(agronomist.get("explanation"), f"Detected {condition} ({lesion_ratio}% lesion area).")
    organic_tx = _safe_str(agronomist.get("organic_treatment"), "Continue routine canopy monitoring.")
    chemical_tx = _safe_str(agronomist.get("chemical_treatment"), "None required.")
    irrigation_tx = _safe_str(agronomist.get("irrigation_advice"), "Maintain balanced root-zone moisture.")

    # Unified treatment block so backend/app.py doesn't make a redundant 2nd Ollama call
    combined_treatment = (
        f"1. Organic Care: {organic_tx}\n"
        f"2. Chemical Control: {chemical_tx}\n"
        f"3. Irrigation Advice: {irrigation_tx}"
    )

    return {
        "condition": condition,
        "disease_name": disease_name,
        "severity": severity,
        "confidence": confidence,
        "is_diseased": is_diseased,
        "alert_triggered": alert_triggered,
        "lesion_ratio": lesion_ratio,
        "healthy_green_ratio": vision["healthy_green_ratio"],
        "healthy_area_pct": vision["healthy_area_pct"],
        "chlorotic_area_pct": vision["chlorotic_area_pct"],
        "diseased_area_pct": vision["diseased_area_pct"],
        "heatmap_image": vision["heatmap_file"],
        "class_probabilities": class_probabilities,
        "explanation": explanation,
        "symptoms": explanation,
        "treatment": combined_treatment,
        "organic_treatment": organic_tx,
        "chemical_treatment": chemical_tx,
        "irrigation_advice": irrigation_tx,
        "architecture": f"OpenCV Grad-CAM + RF + {llm_engine}",
        "sensors_at_scan": {
            "soil_moisture": soil,
            "temperature": temp,
            "humidity": humid,
        },
    }