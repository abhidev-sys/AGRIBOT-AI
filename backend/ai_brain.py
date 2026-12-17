import os
import json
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

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:1.5b"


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


def generate_vision_heatmap(image_path: str) -> dict:
    img = cv2.imread(image_path)
    if img is None:
        return {"lesion_ratio": 0.0, "healthy_green_ratio": 0.0, "heatmap_file": "latest_heatmap.jpg"}

    resized = cv2.resize(img, (480, 360))
    hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)

    # Healthy green foliage mask
    green_mask = cv2.inRange(hsv, np.array([32, 40, 35]), np.array([88, 255, 255]))

    # Chlorosis (yellowing) & necrotic (brown/dark blight) lesion masks
    yellow_mask = cv2.inRange(hsv, np.array([15, 45, 50]), np.array([31, 255, 255]))
    brown_mask = cv2.inRange(hsv, np.array([4, 40, 25]), np.array([16, 255, 210]))
    lesion_mask = cv2.bitwise_or(yellow_mask, brown_mask)

    kernel = np.ones((5, 5), np.uint8)
    lesion_mask = cv2.morphologyEx(lesion_mask, cv2.MORPH_OPEN, kernel)
    lesion_mask = cv2.dilate(lesion_mask, kernel, iterations=1)

    total_px = float(resized.shape[0] * resized.shape[1])
    lesion_ratio = round((np.count_nonzero(lesion_mask) / total_px) * 100.0, 2)
    green_ratio = round((np.count_nonzero(green_mask) / total_px) * 100.0, 2)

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
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        cv2.imwrite(out_path, overlay)

    return {
        "lesion_ratio": lesion_ratio,
        "healthy_green_ratio": green_ratio,
        "heatmap_file": "latest_heatmap.jpg",
    }


def query_local_ollama_agronomist(condition: str, severity: str, confidence: float,
                                  lesion_ratio: float, soil: float, temp: float, humid: float) -> dict:
    prompt = (
        f"You are an offline agricultural plant pathologist AI on AGRIBOT rover.\n"
        f"Sensor & Vision Telemetry: Condition={condition}, Severity={severity}, Confidence={confidence}%, "
        f"Leaf Lesion Area={lesion_ratio}%, Soil Moisture={soil}%, Temperature={temp}C, Humidity={humid}%.\n"
        f"Respond ONLY in valid JSON with keys: "
        f"\"disease_name\", \"explanation\", \"organic_treatment\", \"chemical_treatment\", \"irrigation_advice\"."
    )

    try:
        res = requests.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False, "format": "json"},
            timeout=10,
        )
        if res.status_code == 200:
            raw_text = res.json().get("response", "{}")
            parsed = json.loads(raw_text)
            if isinstance(parsed, dict) and "disease_name" in parsed:
                return parsed
    except Exception:
        pass

    # Fast deterministic fallback if Ollama background service is paused
    if severity == "Severe Infection":
        return {
            "disease_name": "Early / Late Leaf Blight (Fungal)",
            "explanation": f"Detected {lesion_ratio}% chlorotic/necrotic leaf spots under {humid}% humidity.",
            "organic_treatment": "Prune affected leaves immediately and spray 5ml/L Neem Oil + baking soda solution.",
            "chemical_treatment": "Apply Mancozeb 75% WP (2g/L water) or Copper Oxychloride foliar spray.",
            "irrigation_advice": "Switch to root-only drip watering; avoid wetting foliage." if soil < 45 else "Pause overhead watering until humidity drops.",
        }
    elif severity == "Moderate Risk":
        return {
            "disease_name": "Early Chlorosis / Nutrient or Fungal Stress",
            "explanation": f"Minor leaf discoloration ({lesion_ratio}%) observed with {soil}% soil moisture.",
            "organic_treatment": "Apply compost tea or seaweed extract foliar tonic and monitor for 48 hours.",
            "chemical_treatment": "Preventive sulfur or potassium bicarbonate mist if spots expand.",
            "irrigation_advice": "Irrigate root zone soon (soil moisture low)." if soil < 30 else "Maintain current balanced soil moisture.",
        }
    return {
        "disease_name": "Healthy Foliage",
        "explanation": f"Strong chlorophyll signature with minimal surface anomalies ({lesion_ratio}%).",
        "organic_treatment": "No fungicide needed; continue routine neem preventive mist every 15 days.",
        "chemical_treatment": "None required.",
        "irrigation_advice": "Water lightly as soil moisture is below 30%." if soil < 30 else "Optimal soil moisture level.",
    }


def analyze_leaf_and_sensors(image_path: str, soil: float, temp: float, humid: float) -> dict:
    # Stage 1: Computer Vision HSV + Thermal Heatmap
    vision = generate_vision_heatmap(image_path)
    lesion_ratio = vision["lesion_ratio"]

    # Stage 2: Random Forest Sensor-Fusion Inference
    features = np.array([[lesion_ratio, float(soil), float(temp), float(humid)]])
    probs = RF_MODEL.predict_proba(features)[0]
    pred_class = int(np.argmax(probs))
    confidence = round(float(np.max(probs)) * 100.0, 1)

    if pred_class == 2 or lesion_ratio >= 16.0:
        severity = "Severe Infection"
        condition = "Fungal Leaf Blight / Necrosis"
        alert_triggered = True
    elif pred_class == 1 or lesion_ratio >= 6.0:
        severity = "Moderate Risk"
        condition = "Early Chlorosis / Spot Stress"
        alert_triggered = False
    else:
        severity = "Healthy"
        condition = "Healthy Crop Leaf"
        alert_triggered = False

    # Stage 3: Local Ollama LLM Agronomist Plan
    agronomist = query_local_ollama_agronomist(
        condition=condition,
        severity=severity,
        confidence=confidence,
        lesion_ratio=lesion_ratio,
        soil=soil,
        temp=temp,
        humid=humid,
    )

    return {
        "condition": condition,
        "disease_name": agronomist.get("disease_name", condition),
        "severity": severity,
        "confidence": confidence,
        "lesion_ratio": lesion_ratio,
        "healthy_green_ratio": vision["healthy_green_ratio"],
        "alert_triggered": alert_triggered,
        "explanation": agronomist.get("explanation", ""),
        "organic_treatment": agronomist.get("organic_treatment", ""),
        "chemical_treatment": agronomist.get("chemical_treatment", ""),
        "irrigation_advice": agronomist.get("irrigation_advice", ""),
        "sensors_at_scan": {
            "soil_moisture": soil,
            "temperature": temp,
            "humidity": humid,
        },
    }