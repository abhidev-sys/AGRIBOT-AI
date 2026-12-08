import os
import sys
import time
import requests
import pandas as pd
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import BACKEND_PORT

BACKEND_URL = f"http://127.0.0.1:{BACKEND_PORT}"

st.set_page_config(
    page_title="AGRIBOT AI — Smart Farming Dashboard",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================================
# MODERN ANIMATED BOTANICAL GLASSMORPHISM UI & MOTION SYSTEM
# =========================================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

:root {
    --bg-dark: #070d0b;
    --card-bg: rgba(15, 26, 22, 0.78);
    --card-border: rgba(52, 211, 153, 0.22);
    --emerald: #10b981;
    --emerald-bright: #34d399;
    --sky: #38bdf8;
    --amber: #f59e0b;
    --rose: #ef4444;
    --text-main: #f1f5f9;
    --text-muted: #94a3b8;
}

.stApp {
    background-color: var(--bg-dark);
    background-image:
        radial-gradient(circle at 15% 15%, rgba(16, 185, 129, 0.16) 0%, transparent 45%),
        radial-gradient(circle at 85% 20%, rgba(56, 189, 248, 0.12) 0%, transparent 42%),
        radial-gradient(circle at 50% 90%, rgba(16, 185, 129, 0.10) 0%, transparent 50%);
    color: var(--text-main);
    font-family: 'Plus Jakarta Sans', sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding-top: 1.2rem;
    padding-bottom: 2.5rem;
    max-width: 1440px;
}

/* Smooth Keyframe Animations */
@keyframes fadeSlideUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes liveDotPulse {
    0%, 100% { transform: scale(1); opacity: 1; box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.7); }
    50% { transform: scale(1.15); opacity: 0.85; box-shadow: 0 0 0 8px rgba(52, 211, 153, 0); }
}
@keyframes barShimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}
@keyframes radarRotate {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
@keyframes targetPing {
    0%, 100% { transform: scale(1); opacity: 1; }
    50% { transform: scale(1.65); opacity: 0.45; }
}
@keyframes alertGlow {
    0%, 100% { box-shadow: 0 0 12px rgba(239, 68, 68, 0.25); }
    50% { box-shadow: 0 0 24px rgba(239, 68, 68, 0.65); }
}

/* Top Hero Banner */
.hero-banner {
    background: linear-gradient(135deg, rgba(16, 32, 26, 0.92), rgba(11, 20, 26, 0.92));
    border: 1px solid rgba(52, 211, 153, 0.30);
    border-radius: 18px;
    padding: 18px 26px;
    margin-bottom: 18px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    animation: fadeSlideUp 0.45s ease-out;
}
.hero-title {
    font-size: 24px;
    font-weight: 800;
    letter-spacing: -0.3px;
    color: #ffffff;
    display: flex;
    align-items: center;
    gap: 10px;
}
.hero-title span {
    background: linear-gradient(90deg, #34d399, #38bdf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero-subtitle {
    color: var(--text-muted);
    font-size: 13.5px;
    margin-top: 3px;
    font-weight: 500;
}
.live-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(52, 211, 153, 0.4);
    color: #6ee7b7;
    padding: 7px 14px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 700;
}
.live-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #34d399;
    animation: liveDotPulse 2s infinite;
}

/* Status Pills */
.status-pill {
    border-radius: 14px;
    padding: 12px 16px;
    font-size: 13.5px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    height: 48px;
    transition: all 0.25s ease;
}
.pill-green {
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(16, 185, 129, 0.45);
    color: #6ee7b7;
}
.pill-amber {
    background: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(245, 158, 11, 0.45);
    color: #fcd34d;
}
.pill-blue {
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.45);
    color: #7dd3fc;
}
.pill-red {
    background: rgba(239, 68, 68, 0.20);
    border: 1px solid rgba(239, 68, 68, 0.65);
    color: #fca5a5;
    animation: alertGlow 1.3s infinite;
}

/* Section Headers */
.section-head {
    margin: 20px 0 12px 0;
    padding-bottom: 6px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.15);
    display: flex;
    justify-content: space-between;
    align-items: baseline;
}
.section-title {
    font-size: 17px;
    font-weight: 700;
    color: #f8fafc;
}
.section-desc {
    font-size: 12.5px;
    color: var(--text-muted);
}

/* Animated Sensor Cards */
.sensor-card {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 16px;
    padding: 18px;
    backdrop-filter: blur(12px);
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
    animation: fadeSlideUp 0.5s ease-out;
}
.sensor-card:hover {
    transform: translateY(-4px);
    border-color: rgba(52, 211, 153, 0.55);
    box-shadow: 0 12px 26px rgba(0, 0, 0, 0.35);
}
.sensor-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}
.sensor-name {
    font-size: 13.5px;
    font-weight: 600;
    color: #cbd5e1;
}
.sensor-tag {
    font-size: 11px;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 999px;
}
.sensor-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 28px;
    font-weight: 700;
    color: #ffffff;
    margin: 4px 0 12px 0;
}
.progress-track {
    width: 100%;
    height: 8px;
    background: rgba(15, 23, 42, 0.9);
    border-radius: 999px;
    overflow: hidden;
}
.progress-bar {
    height: 100%;
    border-radius: 999px;
    background-size: 200% 100%;
    animation: barShimmer 3s linear infinite;
    transition: width 0.5s ease;
}
.sensor-foot {
    font-size: 11.5px;
    color: var(--text-muted);
    margin-top: 8px;
}

/* Styled Buttons */
div.stButton > button {
    width: 100%;
    height: 48px;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    color: #f8fafc !important;
    background: linear-gradient(135deg, rgba(20, 42, 35, 0.95), rgba(15, 32, 39, 0.95)) !important;
    border: 1px solid rgba(52, 211, 153, 0.45) !important;
    border-radius: 12px !important;
    transition: all 0.2s ease !important;
}
div.stButton > button:hover {
    background: linear-gradient(135deg, #10b981, #059669) !important;
    color: #03150e !important;
    border-color: #6ee7b7 !important;
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(16, 185, 129, 0.35) !important;
}
div.stButton > button:active {
    transform: scale(0.97);
}

/* Sonar Radar Box */
.radar-card {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 16px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
}
.radar-disc {
    width: 136px;
    height: 136px;
    border-radius: 50%;
    border: 2px solid rgba(52, 211, 153, 0.5);
    position: relative;
    background:
        radial-gradient(circle, rgba(16, 185, 129, 0.16) 0%, rgba(7, 13, 11, 0.95) 74%),
        repeating-radial-gradient(circle, transparent 0, transparent 22px, rgba(52, 211, 153, 0.15) 23px);
    overflow: hidden;
}
.radar-beam {
    position: absolute;
    width: 50%;
    height: 50%;
    top: 0;
    left: 50%;
    transform-origin: bottom left;
    background: linear-gradient(90deg, rgba(52, 211, 153, 0.65), transparent);
    animation: radarRotate 2.6s linear infinite;
}
.radar-dot {
    position: absolute;
    width: 11px;
    height: 11px;
    border-radius: 50%;
    left: 47%;
    animation: targetPing 1.4s infinite;
}

/* Disease Diagnosis Card */
.report-card {
    background: var(--card-bg);
    border-radius: 16px;
    padding: 20px;
    margin-top: 12px;
    backdrop-filter: blur(12px);
    animation: fadeSlideUp 0.4s ease-out;
}
.info-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
    margin: 14px 0;
}
.info-tile {
    background: rgba(10, 19, 16, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 12px;
    padding: 10px 14px;
}
.info-tile-lbl {
    font-size: 11.5px;
    color: var(--text-muted);
    font-weight: 600;
}
.info-tile-val {
    font-size: 15px;
    font-weight: 700;
    color: #f8fafc;
    margin-top: 2px;
}
.detail-block {
    border-radius: 12px;
    padding: 12px 14px;
    font-size: 14px;
    line-height: 1.55;
    margin-top: 8px;
}
</style>
""", unsafe_allow_html=True)

# =========================================================================
# BACKEND API HELPERS (100% COMPATIBLE WITH EXISTING FLASK SERVER)
# =========================================================================
def fetch_system_status():
    try:
        r = requests.get(f"{BACKEND_URL}/api/status", timeout=2.5)
        if r.status_code == 200:
            return True, r.json()
    except Exception:
        pass
    return False, None

def send_move_command(cmd: str, speed: int):
    try:
        requests.post(f"{BACKEND_URL}/api/move", json={"command": cmd, "speed": speed}, timeout=1.5)
    except Exception:
        pass

def set_autonomous_mode(enabled: bool):
    try:
        requests.post(f"{BACKEND_URL}/api/autonomous", json={"enabled": enabled}, timeout=1.5)
    except Exception:
        pass

def trigger_esp32_cam():
    try:
        requests.post(f"{BACKEND_URL}/api/camera", json={"capture": True}, timeout=1.5)
    except Exception:
        pass

def parse_voice_or_text_command(phrase: str, speed: int):
    p = phrase.lower().strip()
    if any(k in p for k in ["forward", "ahead", "aage", "go"]):
        send_move_command("forward", speed)
        return "Moving rover forward."
    elif any(k in p for k in ["back", "reverse", "peeche"]):
        send_move_command("backward", speed)
        return "Reversing rover backward."
    elif any(k in p for k in ["left", "baaye"]):
        send_move_command("left", speed)
        return "Turning rover left."
    elif any(k in p for k in ["right", "daaye"]):
        send_move_command("right", speed)
        return "Turning rover right."
    elif any(k in p for k in ["stop", "halt", "ruk", "emergency"]):
        set_autonomous_mode(False)
        send_move_command("stop", 0)
        return "Emergency Stop: All motors halted."
    elif any(k in p for k in ["auto", "patrol", "start"]):
        set_autonomous_mode(True)
        return "Auto-Drive mode started."
    elif any(k in p for k in ["scan", "photo", "camera", "leaf"]):
        trigger_esp32_cam()
        return "Capturing leaf photo from rover camera..."
    return "Try: 'move forward', 'turn left', 'start auto', 'scan leaf', or 'stop'."

# =========================================================================
# TOP HEADER BANNER
# =========================================================================
st.markdown("""
<div class="hero-banner">
  <div>
    <div class="hero-title">🌱 <span>AGRIBOT AI</span> — Smart Farming Rover Dashboard</div>
    <div class="hero-subtitle">Real-Time Soil & Climate Monitoring • Wireless Rover Control • AI Plant Disease Scanner</div>
  </div>
  <div class="live-badge">
    <div class="live-dot"></div>
    SYSTEM ACTIVE • HYBRID MODE
  </div>
</div>
""", unsafe_allow_html=True)

backend_online, state = fetch_system_status()

if not backend_online or not state:
    st.markdown(
        '<div class="status-pill pill-red" style="height:auto; padding:18px;">'
        '⚠️ Backend Server Not Running — Please run <code>python backend/app.py</code> in your terminal.'
        '</div>',
        unsafe_allow_html=True
    )
    time.sleep(2)
    st.rerun()

# Extract State Safely
robot_connected = state.get("robot_connected", False)
active_endpoint = state.get("active_endpoint", "Searching...")
autonomous_mode = bool(state.get("autonomous_mode", False))
disease_alert = bool(state.get("disease_alert", False))
sensors = state.get("sensors", {})
movement = state.get("movement", {})
camera_state = state.get("camera", {})
prediction = state.get("prediction")
scan_history = state.get("scan_history", [])

soil = int(sensors.get("soil_moisture", 0))
temp = float(sensors.get("temperature", 0.0))
hum = float(sensors.get("humidity", 0.0))
dist = float(sensors.get("distance_cm", 999.0))
obstacle = bool(sensors.get("obstacle", False))
updated_at = sensors.get("updated_at", "Just now")
active_cmd = movement.get("command", "stop").capitalize()

# =========================================================================
# QUICK STATUS & MAIN ACTION BAR
# =========================================================================
s1, s2, s3, s4 = st.columns([1.7, 1.9, 1.3, 1.1])

with s1:
    if robot_connected:
        st.markdown(f'<div class="status-pill pill-green">🟢 Rover Connected ({active_endpoint})</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-pill pill-amber">🟡 Searching for Rover Wi-Fi...</div>', unsafe_allow_html=True)

with s2:
    if disease_alert:
        st.markdown('<div class="status-pill pill-red">🚨 Plant Disease Detected — Rover Paused</div>', unsafe_allow_html=True)
    elif obstacle:
        st.markdown(f'<div class="status-pill pill-red">🛑 Obstacle Ahead ({dist:.0f} cm) — Auto-Stopped</div>', unsafe_allow_html=True)
    else:
        mode_lbl = "Auto-Drive Active" if autonomous_mode else "Manual Control"
        st.markdown(f'<div class="status-pill pill-blue">🧭 {mode_lbl} • Status: {active_cmd}</div>', unsafe_allow_html=True)

with s3:
    if autonomous_mode:
        if st.button("⏸️ Pause Auto-Drive", key="btn_auto_off"):
            set_autonomous_mode(False)
            st.rerun()
    else:
        if st.button("🤖 Start Auto-Drive", key="btn_auto_on"):
            set_autonomous_mode(True)
            st.rerun()

with s4:
    if st.button("🛑 STOP ROVER", key="estop_top"):
        set_autonomous_mode(False)
        send_move_command("stop", 0)
        st.rerun()

# =========================================================================
# SECTION 1: LIVE FARM SENSORS (CLEAR & HUMAN-FRIENDLY)
# =========================================================================
st.markdown("""
<div class="section-head">
  <div class="section-title">1. Live Farm & Rover Sensors</div>
  <div class="section-desc">Updated automatically from rover hardware</div>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)

# Card 1: Soil Moisture
if soil < 30:
    soil_status, soil_bg, soil_fg = "Needs Water", "rgba(245,158,11,0.18)", "#fcd34d"
elif soil <= 75:
    soil_status, soil_bg, soil_fg = "Healthy Moisture", "rgba(16,185,129,0.18)", "#6ee7b7"
else:
    soil_status, soil_bg, soil_fg = "Very Wet", "rgba(56,189,248,0.18)", "#7dd3fc"

with c1:
    st.markdown(f"""
    <div class="sensor-card">
      <div class="sensor-top">
        <span class="sensor-name">💧 Soil Moisture</span>
        <span class="sensor-tag" style="background:{soil_bg}; color:{soil_fg};">{soil_status}</span>
      </div>
      <div class="sensor-value">{soil}%</div>
      <div class="progress-track">
        <div class="progress-bar" style="width:{min(100, max(0, soil))}%; background:linear-gradient(90deg, #0284c7, #38bdf8, #0284c7);"></div>
      </div>
      <div class="sensor-foot">Ideal crop range: 35% – 70%</div>
    </div>""", unsafe_allow_html=True)

# Card 2: Air Temperature
if temp > 36:
    temp_status, temp_bg, temp_fg = "High Heat", "rgba(239,68,68,0.18)", "#fca5a5"
elif temp >= 15:
    temp_status, temp_bg, temp_fg = "Ideal Temp", "rgba(16,185,129,0.18)", "#6ee7b7"
else:
    temp_status, temp_bg, temp_fg = "Cool Weather", "rgba(56,189,248,0.18)", "#7dd3fc"

with c2:
    temp_pct = min(100, max(5, int((temp / 50.0) * 100)))
    st.markdown(f"""
    <div class="sensor-card">
      <div class="sensor-top">
        <span class="sensor-name">🌡️ Air Temperature</span>
        <span class="sensor-tag" style="background:{temp_bg}; color:{temp_fg};">{temp_status}</span>
      </div>
      <div class="sensor-value">{temp:.1f} °C</div>
      <div class="progress-track">
        <div class="progress-bar" style="width:{temp_pct}%; background:linear-gradient(90deg, #f59e0b, #fb7185, #f59e0b);"></div>
      </div>
      <div class="sensor-foot">Live field temperature (DHT22)</div>
    </div>""", unsafe_allow_html=True)

# Card 3: Air Humidity
hum_status = "High Humidity" if hum > 80 else ("Dry Air" if hum < 35 else "Balanced Air")
hum_bg = "rgba(245,158,11,0.18)" if (hum > 80 or hum < 35) else "rgba(16,185,129,0.18)"
hum_fg = "#fcd34d" if (hum > 80 or hum < 35) else "#6ee7b7"

with c3:
    st.markdown(f"""
    <div class="sensor-card">
      <div class="sensor-top">
        <span class="sensor-name">🌫️ Air Humidity</span>
        <span class="sensor-tag" style="background:{hum_bg}; color:{hum_fg};">{hum_status}</span>
      </div>
      <div class="sensor-value">{hum:.1f}%</div>
      <div class="progress-track">
        <div class="progress-bar" style="width:{min(100, max(0, int(hum)))}%; background:linear-gradient(90deg, #059669, #34d399, #059669);"></div>
      </div>
      <div class="sensor-foot">Helps predict fungal leaf risk</div>
    </div>""", unsafe_allow_html=True)

# Card 4: Front Obstacle Distance
dist_display = "Clear (>2m)" if dist >= 900 else f"{dist:.1f} cm"
obs_status = "Obstacle Near!" if obstacle else "Path Clear"
obs_bg = "rgba(239,68,68,0.22)" if obstacle else "rgba(16,185,129,0.18)"
obs_fg = "#fca5a5" if obstacle else "#6ee7b7"
dist_pct = 100 if dist >= 900 else min(100, max(8, int((min(dist, 200.0) / 200.0) * 100)))
dist_grad = "linear-gradient(90deg, #ef4444, #f87171, #ef4444)" if obstacle else "linear-gradient(90deg, #10b981, #38bdf8, #10b981)"

with c4:
    st.markdown(f"""
    <div class="sensor-card">
      <div class="sensor-top">
        <span class="sensor-name">📡 Front Obstacle Sensor</span>
        <span class="sensor-tag" style="background:{obs_bg}; color:{obs_fg};">{obs_status}</span>
      </div>
      <div class="sensor-value">{dist_display}</div>
      <div class="progress-track">
        <div class="progress-bar" style="width:{dist_pct}%; background:{dist_grad};"></div>
      </div>
      <div class="sensor-foot">Auto-stops if object within 20 cm</div>
    </div>""", unsafe_allow_html=True)

# =========================================================================
# SECTION 2 & 3: ROVER REMOTE CONTROL + AI PLANT DISEASE SCANNER
# =========================================================================
left_col, right_col = st.columns([0.92, 1.38], gap="large")

with left_col:
    st.markdown("""
    <div class="section-head">
      <div class="section-title">2. Rover Driving Controls</div>
      <div class="section-desc">Manual & voice movement</div>
    </div>
    """, unsafe_allow_html=True)

    speed_val = st.slider("Driving Speed (Slow → Fast)", 80, 255, int(movement.get("speed", 200)), 5)

    pad_col, radar_col = st.columns([1.45, 1])
    with pad_col:
        r1a, r1b, r1c = st.columns(3)
        with r1b:
            if st.button("⬆️ Forward", key="btn_fwd"):
                send_move_command("forward", speed_val)
                st.rerun()
        r2a, r2b, r2c = st.columns(3)
        with r2a:
            if st.button("⬅️ Left", key="btn_left"):
                send_move_command("left", speed_val)
                st.rerun()
        with r2b:
            if st.button("⏹️ Stop", key="btn_stop"):
                send_move_command("stop", speed_val)
                st.rerun()
        with r2c:
            if st.button("➡️ Right", key="btn_right"):
                send_move_command("right", speed_val)
                st.rerun()
        r3a, r3b, r3c = st.columns(3)
        with r3b:
            if st.button("⬇️ Back", key="btn_back"):
                send_move_command("backward", speed_val)
                st.rerun()

    with radar_col:
        dot_color = "#ef4444" if obstacle else "#34d399"
        dot_top = "24%" if obstacle else "62%"
        radar_txt = f"{dist:.0f} cm" if dist < 900 else "CLEAR"
        st.markdown(f"""
        <div class="radar-card">
          <div class="radar-disc">
            <div class="radar-beam"></div>
            <div class="radar-dot" style="background:{dot_color}; top:{dot_top}; box-shadow:0 0 12px {dot_color};"></div>
          </div>
          <div style="font-family:'JetBrains Mono'; font-size:12px; font-weight:700; color:{dot_color}; margin-top:10px;">
            RADAR: {radar_txt}
          </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div class="section-head" style="margin-top:22px;">
      <div class="section-title">Quick Voice / Text Commands</div>
      <div class="section-desc">Press Win+H to speak</div>
    </div>
    """, unsafe_allow_html=True)

    vc1, vc2 = st.columns([3, 1.1])
    with vc1:
        voice_cmd = st.text_input(
            "Type or speak command",
            placeholder="e.g., move forward, turn left, scan leaf, stop...",
            label_visibility="collapsed"
        )
    with vc2:
        if st.button("▶️ Run", key="btn_voice"):
            if voice_cmd:
                msg = parse_voice_or_text_command(voice_cmd, speed_val)
                st.toast(msg, icon="🌱")
                time.sleep(0.25)
                st.rerun()

with right_col:
    st.markdown("""
    <div class="section-head">
      <div class="section-title">3. AI Plant Leaf Health Scanner</div>
      <div class="section-desc">Live camera capture or photo upload</div>
    </div>
    """, unsafe_allow_html=True)

    cam_b1, cam_b2 = st.columns([1.3, 1])
    with cam_b1:
        if st.button("📸 Capture Leaf Photo (Rover Camera)", key="btn_cam"):
            trigger_esp32_cam()
            st.toast("Camera triggered! Waiting for leaf photo...", icon="📸")
    with cam_b2:
        auto_refresh = st.toggle("🔄 Auto-Refresh Live Data", value=True)

    uploaded_leaf = st.file_uploader(
        "Or upload a leaf photo from your device (JPG / PNG)",
        type=["jpg", "jpeg", "png"]
    )
    if uploaded_leaf is not None:
        if st.button("🔬 Check Leaf Health Now", key="btn_scan"):
            with st.spinner("Analyzing leaf color, spots, and plant health with AI..."):
                try:
                    files = {"file": (uploaded_leaf.name, uploaded_leaf.getvalue(), uploaded_leaf.type)}
                    res = requests.post(f"{BACKEND_URL}/api/predict", files=files, timeout=18)
                    if res.status_code == 200:
                        st.success("Leaf analysis complete!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Could not complete scan: {e}")

    if prediction:
        plant_name = prediction.get("plant_name", "Plant Leaf")
        disease = prediction.get("disease", prediction.get("disease_name", "Analysis Complete"))
        status_txt = prediction.get("status", "Screened")
        conf = prediction.get("confidence", f"{prediction.get('confidence_score', 'N/A')}%")
        sev = prediction.get("severity", prediction.get("severity_level", "Low"))
        h_pct = float(prediction.get("healthy_area_pct", 0.0))
        d_pct = float(prediction.get("diseased_area_pct", prediction.get("infected_area_percent", 0.0)))
        symptoms = prediction.get("symptoms", "Leaf surface texture and color pattern analyzed.")
        remedy = prediction.get("treatment", prediction.get("recommendation", "Keep soil moisture balanced and inspect regularly."))
        action_note = prediction.get("action", "Continue field monitoring")
        scan_ts = prediction.get("timestamp", updated_at)

        orig_file = camera_state.get("latest_image")
        heatmap_file = prediction.get("heatmap_image")

        img_c1, img_c2 = st.columns(2)
        with img_c1:
            if orig_file:
                st.image(f"{BACKEND_URL}/uploads/{orig_file}", caption="Captured Leaf Photo", use_container_width=True)
        with img_c2:
            if heatmap_file:
                st.image(f"{BACKEND_URL}/uploads/{heatmap_file}", caption="AI Health Map (Green = Healthy, Red = Affected)", use_container_width=True)

        is_sick = bool(prediction.get("is_diseased"))
        card_border = "rgba(239, 68, 68, 0.55)" if is_sick else "rgba(16, 185, 129, 0.55)"
        badge_bg = "rgba(239, 68, 68, 0.20)" if is_sick else "rgba(16, 185, 129, 0.20)"
        badge_col = "#fca5a5" if is_sick else "#6ee7b7"

        st.markdown(f"""
        <div class="report-card" style="border: 1px solid {card_border};">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
            <div style="font-size:19px; font-weight:800; color:#ffffff;">🌿 {disease}</div>
            <span style="background:{badge_bg}; border:1px solid {card_border}; color:{badge_col}; padding:4px 12px; border-radius:999px; font-size:12px; font-weight:700;">
              {status_txt}
            </span>
          </div>

          <div class="info-grid">
            <div class="info-tile">
              <div class="info-tile-lbl">Plant Type</div>
              <div class="info-tile-val">{plant_name}</div>
            </div>
            <div class="info-tile">
              <div class="info-tile-lbl">AI Confidence</div>
              <div class="info-tile-val" style="color:#38bdf8;">{conf}</div>
            </div>
            <div class="info-tile">
              <div class="info-tile-lbl">Severity Level</div>
              <div class="info-tile-val" style="color:#fcd34d;">{sev}</div>
            </div>
            <div class="info-tile">
              <div class="info-tile-lbl">Scanned At</div>
              <div class="info-tile-val" style="font-size:13.5px; color:#cbd5e1;">{scan_ts}</div>
            </div>
          </div>

          <div style="font-size:13px; font-weight:700; color:#e2e8f0; margin-top:10px; margin-bottom:6px;">
            Leaf Surface Health Ratio
          </div>
          <div style="display:flex; justify-content:space-between; font-size:12.5px; margin-bottom:5px;">
            <span style="color:#34d399; font-weight:700;">🟢 Healthy Area: {h_pct}%</span>
            <span style="color:#f87171; font-weight:700;">🔴 Affected Area: {d_pct}%</span>
          </div>
          <div class="progress-track" style="height:10px; display:flex;">
            <div style="width:{min(100, max(0, h_pct))}%; background:#10b981; height:100%; transition:width 0.5s ease;"></div>
            <div style="width:{min(100, max(0, d_pct))}%; background:#ef4444; height:100%; transition:width 0.5s ease;"></div>
          </div>

          <div style="font-size:13px; font-weight:700; color:#7dd3fc; margin-top:14px;">What We Observed</div>
          <div class="detail-block" style="background:rgba(10,19,16,0.85); border-left:3px solid #38bdf8; color:#e2e8f0;">
            {symptoms}
          </div>

          <div style="font-size:13px; font-weight:700; color:#6ee7b7; margin-top:12px;">Recommended Treatment & Care</div>
          <div class="detail-block" style="background:rgba(16,185,129,0.12); border-left:3px solid #10b981; color:#f8fafc;">
            {remedy}
          </div>

          <div style="font-size:12px; color:#94a3b8; margin-top:10px;">
            <b>Next Step:</b> {action_note} &nbsp;•&nbsp; <b>Field Readings:</b> Soil {soil}%, Temp {temp:.1f}°C, Humidity {hum:.1f}%
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center; padding:28px 16px; border:1px dashed rgba(148,163,184,0.3); border-radius:16px; color:#94a3b8; font-size:14px; margin-top:10px;">
          🌱 <b>No leaf scanned yet.</b><br>
          Click <b>Capture Leaf Photo</b> above or upload an image to see the full AI plant health report.
        </div>
        """, unsafe_allow_html=True)

# =========================================================================
# SECTION 4: SCAN HISTORY & CSV REPORT DOWNLOAD
# =========================================================================
st.markdown("""
<div class="section-head">
  <div class="section-title">4. Past Leaf Scans & Farm Report</div>
  <div class="section-desc">History of all scanned plants in this session</div>
</div>
""", unsafe_allow_html=True)

if scan_history:
    df = pd.DataFrame(scan_history)
    st.dataframe(df, use_container_width=True, hide_index=True)

    dl1, dl2 = st.columns([1.2, 2.5])
    with dl1:
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Farm Report (CSV)",
            data=csv_data,
            file_name="AGRIBOT_Farm_Health_Report.csv",
            mime="text/csv"
        )
    with dl2:
        st.markdown(
            f'<div style="color:#94a3b8; font-size:13.5px; padding-top:12px;">'
            f'Total plants checked: <b style="color:#34d399;">{len(scan_history)}</b>'
            f'</div>',
            unsafe_allow_html=True
        )
else:
    st.markdown(
        '<div style="color:#94a3b8; font-size:13.5px;">No scans recorded yet. Scan your first leaf above to build your downloadable farm report.</div>',
        unsafe_allow_html=True
    )

if auto_refresh:
    time.sleep(1.5)
    st.rerun()