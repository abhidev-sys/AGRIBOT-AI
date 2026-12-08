import os
import json
import cv2
import numpy as np
from PIL import Image
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from config.settings import GEMINI_API_KEY, CONFIDENCE_THRESHOLD

client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


class LeafAnalysisSchema(BaseModel):
    is_leaf_clear: bool = Field(description="True if a plant leaf is clearly visible in the image")
    plant_name: str = Field(description="Plant or crop name, e.g., Tomato, Potato, Rose, Mango, Unknown")
    health_status: str = Field(description="'Healthy' or 'Diseased'")
    disease_name: str = Field(description="Exact disease or deficiency name, or 'Healthy' if healthy")
    confidence_score: int = Field(description="Confidence percentage between 0 and 100")
    symptoms: str = Field(description="Visible symptoms on the leaf in 1-2 concise sentences")
    treatment: str = Field(description="Sensor-fused practical agricultural treatment and irrigation advice in 1-2 sentences")


def analyze_leaf_opencv_and_heatmap(image_path: str):
    """
    OpenCV HSV Color Segmentation:
    Calculates Healthy Chlorophyll % vs Diseased Lesion %, determines severity,
    and saves a visual diagnostic heatmap overlay image in the uploads folder.
    """
    img = cv2.imread(image_path)
    if img is None:
        return 0.0, 0.0, "Image Read Error", None

    resized = cv2.resize(img, (512, 512))
    hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)

    # Total leaf mask (excludes neutral white/black background)
    lower_leaf = np.array([8, 25, 25])
    upper_leaf = np.array([95, 255, 255])
    leaf_mask = cv2.inRange(hsv, lower_leaf, upper_leaf)

    kernel = np.ones((5, 5), np.uint8)
    leaf_mask = cv2.morphologyEx(leaf_mask, cv2.MORPH_CLOSE, kernel)

    total_leaf_px = int(cv2.countNonZero(leaf_mask))
    if total_leaf_px < 500:
        total_leaf_px = 512 * 512
        leaf_mask = np.ones((512, 512), dtype=np.uint8) * 255

    # Healthy green chlorophyll mask
    healthy_mask = cv2.inRange(hsv, np.array([33, 35, 30]), np.array([92, 255, 255]))
    healthy_mask = cv2.bitwise_and(healthy_mask, leaf_mask)

    # Diseased spots (Yellowing, Brown blight, Necrotic dark lesions)
    infected_mask = cv2.inRange(hsv, np.array([8, 45, 25]), np.array([32, 255, 225]))
    infected_mask = cv2.bitwise_and(infected_mask, leaf_mask)

    healthy_px = int(cv2.countNonZero(healthy_mask))
    infected_px = int(cv2.countNonZero(infected_mask))

    healthy_pct = round(min((healthy_px / total_leaf_px) * 100.0, 100.0), 1)
    infection_pct = round(min((infected_px / total_leaf_px) * 100.0, 100.0), 1)

    if infection_pct < 5.0:
        severity = "Minimal / Healthy (less than 5%)"
    elif infection_pct < 20.0:
        severity = "Low Severity (5% - 20%)"
    elif infection_pct < 45.0:
        severity = "Moderate Severity (20% - 45%)"
    else:
        severity = "Severe Infection (greater than 45%)"

    # Generate Visual Diagnostic Heatmap Overlay
    overlay = resized.copy()
    overlay[healthy_mask > 0] = (40, 210, 65)      # Neon Green = Healthy Chlorophyll
    overlay[infected_mask > 0] = (30, 35, 245)     # Bright Red = Infected / Necrotic Zone
    heatmap = cv2.addWeighted(resized, 0.52, overlay, 0.48, 0)

    # Draw HUD Telemetry Stamp on Heatmap
    cv2.rectangle(heatmap, (10, 10), (502, 54), (10, 15, 30), -1)
    cv2.rectangle(heatmap, (10, 10), (502, 54), (34, 211, 238), 1)
    cv2.putText(
        heatmap,
        f"CHLOROPHYLL: {healthy_pct}%  |  LESION AREA: {infection_pct}%",
        (22, 38),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.58,
        (56, 189, 248),
        2
    )

    base_dir = os.path.dirname(image_path)
    base_name = os.path.basename(image_path)
    heatmap_filename = f"heatmap_{base_name}"
    heatmap_path = os.path.join(base_dir, heatmap_filename)
    cv2.imwrite(heatmap_path, heatmap)

    return healthy_pct, infection_pct, severity, heatmap_filename


def run_leaf_prediction(image_path: str, sensors: dict = None) -> dict:
    """
    Complete Sensor-Fused Leaf Disease Detection + OpenCV Heatmap + Severity Pipeline.
    Compatible with both offline OpenCV fallback and online Gemini 2.5 Flash Vision API.
    """
    sensors = sensors or {}
    soil = sensors.get("soil_moisture", "N/A")
    temp = sensors.get("temperature", "N/A")
    hum = sensors.get("humidity", "N/A")

    healthy_pct, infection_pct, severity, heatmap_filename = analyze_leaf_opencv_and_heatmap(image_path)
    is_diseased_cv = infection_pct >= 12.0

    # Default OpenCV-only result (ensures zero crash if internet/API is offline)
    cv_disease = "Healthy Foliage (Chlorophyll Optimal)" if not is_diseased_cv else "Leaf Chlorosis / Fungal Lesion Detected"
    cv_conf = int(max(75, min(96, round(100 - abs(infection_pct - 12.0) * 0.4))))
    cv_treatment = (
        f"Chlorophyll index is {healthy_pct}%. Maintain balanced irrigation (Current Soil Moisture: {soil}%)."
        if not is_diseased_cv
        else f"Detected {infection_pct}% necrotic/yellowing tissue at {temp} C & {hum}% humidity. Apply organic neem/copper fungicide and inspect adjacent plants."
    )

    if client is None:
        return {
            "status": "Possible Disease Detected" if is_diseased_cv else "Healthy",
            "action": "Offline OpenCV Screening Complete",
            "plant_name": "Field Specimen",
            "disease": cv_disease,
            "disease_name": cv_disease,
            "confidence": f"{cv_conf}%",
            "confidence_score": cv_conf,
            "healthy_area_pct": healthy_pct,
            "diseased_area_pct": infection_pct,
            "infected_area_percent": infection_pct,
            "severity": severity,
            "severity_level": severity,
            "heatmap_image": heatmap_filename,
            "is_diseased": is_diseased_cv,
            "symptoms": f"OpenCV HSV scan measured {healthy_pct}% healthy green tissue and {infection_pct}% chlorotic/lesion area.",
            "treatment": cv_treatment,
            "recommendation": cv_treatment
        }

    try:
        pil_img = Image.open(image_path)
        prompt = (
            "You are an expert agricultural plant pathologist for AGRIBOT AI. "
            "Examine this leaf image carefully alongside the rover's live sensor telemetry and OpenCV pre-scan:\n"
            f"- OpenCV Healthy Chlorophyll Area: {healthy_pct}%\n"
            f"- OpenCV Diseased/Yellow-Brown Area: {infection_pct}%\n"
            f"- Live Soil Moisture: {soil}%\n"
            f"- Live Ambient Temperature: {temp} C\n"
            f"- Live Relative Humidity: {hum}%\n"
            "Identify the plant species, determine if it is Healthy or Diseased, name the exact disease or nutrient/water stress, "
            "and provide practical treatment factoring in the live soil moisture, temperature, and humidity readings."
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[pil_img, prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=LeafAnalysisSchema,
                temperature=0.2,
            ),
        )

        result = json.loads(response.text)

        # Uncertainty Handling (Synopsis Section 5.7.E)
        if not result.get("is_leaf_clear", True) or result.get("confidence_score", 0) < CONFIDENCE_THRESHOLD:
            uncertain_msg = "Reposition camera closer to a single leaf with proper lighting and rescan."
            return {
                "status": "Uncertain Prediction",
                "action": "Capture another clear image with proper lighting",
                "plant_name": result.get("plant_name", "Unknown"),
                "disease": "Uncertain Prediction",
                "disease_name": "Uncertain Prediction",
                "confidence": f"{result.get('confidence_score', 0)}%",
                "confidence_score": result.get("confidence_score", 0),
                "healthy_area_pct": healthy_pct,
                "diseased_area_pct": infection_pct,
                "infected_area_percent": infection_pct,
                "severity": "Uncertain",
                "severity_level": "Uncertain",
                "heatmap_image": heatmap_filename,
                "is_diseased": False,
                "symptoms": "Image unclear or below confidence threshold.",
                "treatment": uncertain_msg,
                "recommendation": uncertain_msg
            }

        is_healthy = result["health_status"].lower() == "healthy"
        if is_healthy:
            infection_pct = 0.0
            severity = "Healthy (0%)"

        full_disease_title = (
            f"{result['plant_name']} — Healthy"
            if is_healthy
            else f"{result['plant_name']} — {result['disease_name']}"
        )

        return {
            "status": "Healthy" if is_healthy else "Possible Disease Detected",
            "action": "Sensor-Fused AI Screening Complete",
            "plant_name": result["plant_name"],
            "disease": full_disease_title,
            "disease_name": result["disease_name"],
            "confidence": f"{result['confidence_score']}%",
            "confidence_score": result["confidence_score"],
            "healthy_area_pct": healthy_pct,
            "diseased_area_pct": infection_pct,
            "infected_area_percent": infection_pct,
            "severity": severity,
            "severity_level": severity,
            "heatmap_image": heatmap_filename,
            "is_diseased": not is_healthy,
            "symptoms": result["symptoms"],
            "treatment": result["treatment"],
            "recommendation": result["treatment"]
        }

    except Exception:
        # Automatic fallback to OpenCV result if API/network is temporarily unavailable
        return {
            "status": "Possible Disease Detected" if is_diseased_cv else "Healthy",
            "action": "Offline OpenCV Screening Complete",
            "plant_name": "Field Specimen",
            "disease": cv_disease,
            "disease_name": cv_disease,
            "confidence": f"{cv_conf}%",
            "confidence_score": cv_conf,
            "healthy_area_pct": healthy_pct,
            "diseased_area_pct": infection_pct,
            "infected_area_percent": infection_pct,
            "severity": severity,
            "severity_level": severity,
            "heatmap_image": heatmap_filename,
            "is_diseased": is_diseased_cv,
            "symptoms": f"OpenCV HSV scan measured {healthy_pct}% healthy green tissue and {infection_pct}% chlorotic/lesion area.",
            "treatment": cv_treatment,
            "recommendation": cv_treatment
        }