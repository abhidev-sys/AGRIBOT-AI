import os
import sys
import time
import html
from urllib.parse import quote
import requests
import pandas as pd
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from config.settings import BACKEND_PORT
except Exception:
    BACKEND_PORT = 5000

BACKEND_URL = f"http://127.0.0.1:{BACKEND_PORT}"

st.set_page_config(
    page_title="TERRAGENESIS AI — Solar Prism Bio-Kinetic Studio",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================================
# SESSION NAVIGATION & AUTH STATE
# =========================================================================
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "landing"
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "operator_name" not in st.session_state:
    st.session_state["operator_name"] = "Field Operator"
if "operator_role" not in st.session_state:
    st.session_state["operator_role"] = "Autonomous Rover Unit"

# =========================================================================
# SOLAR PRISM & ROYAL OBSIDIAN STUDIO — COMPLETE NEW COLOR & MOTION SYSTEM
# Palette: Deep Velvet Obsidian (#0b0914) + Molten Coral (#ff5a36)
#          + Solar Gold (#ffb703) + Electric Violet (#8b5cf6)
#          + Rose Magenta (#ec4899) + Mint Success (#10b981)
# =========================================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700;800&display=swap');

:root {
--bg-obsidian: #0b0914;
--glass-card: rgba(20, 16, 38, 0.84);
--glass-inner: rgba(13, 10, 26, 0.88);
--border-subtle: rgba(255, 255, 255, 0.10);
--coral: #ff5a36;
--coral-light: #ff8a65;
--gold: #ffb703;
--gold-light: #ffd166;
--violet: #8b5cf6;
--violet-light: #c4b5fd;
--magenta: #ec4899;
--mint: #10b981;
--text-primary: #ffffff;
--text-secondary: #e2e8f0;
--text-muted: #a5b4fc;
}

.stApp {
background-color: var(--bg-obsidian);
background-image:
radial-gradient(ellipse 65% 48% at 10% 8%, rgba(255, 90, 54, 0.18) 0%, transparent 58%),
radial-gradient(ellipse 58% 46% at 90% 10%, rgba(139, 92, 246, 0.22) 0%, transparent 58%),
radial-gradient(ellipse 62% 52% at 50% 96%, rgba(255, 183, 3, 0.13) 0%, transparent 60%),
radial-gradient(rgba(255, 183, 3, 0.07) 1px, transparent 1px);
background-size: 100% 100%, 100% 100%, 100% 100%, 28px 28px;
animation: auroraDrift 26s linear infinite;
color: var(--text-primary);
font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container {
padding-top: 0.75rem !important;
padding-bottom: 2.2rem !important;
max-width: 1600px;
}

@keyframes auroraDrift {
0% { background-position: 0 0, 0 0, 0 0, 0 0; }
100% { background-position: 0 0, 0 0, 0 0, 28px 28px; }
}
@keyframes panelRise {
0% { opacity: 0; transform: translateY(16px) scale(0.985); }
100% { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes levitate {
0%, 100% { transform: translateY(0px); }
50% { transform: translateY(-7px); }
}
@keyframes goldPulse {
0%, 100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 183, 3, 0.75); }
50% { transform: scale(1.18); box-shadow: 0 0 0 9px rgba(255, 183, 3, 0); }
}
@keyframes waveMotion {
0% { stroke-dashoffset: 120; }
100% { stroke-dashoffset: 0; }
}
@keyframes prismFlow {
0% { background-position: 0% 50%; }
100% { background-position: 200% 50%; }
}
@keyframes alertFlare {
0%, 100% { box-shadow: 0 0 0 0 rgba(236, 72, 153, 0.30); }
50% { box-shadow: 0 0 24px 3px rgba(255, 90, 54, 0.65); }
}
@keyframes radarRipple {
0% { opacity: 0.78; transform: scale(0.82); }
100% { opacity: 0; transform: scale(1.44); }
}
@keyframes treadForward {
0% { stroke-dashoffset: 16; }
100% { stroke-dashoffset: 0; }
}
@keyframes treadReverse {
0% { stroke-dashoffset: 0; }
100% { stroke-dashoffset: 16; }
}
@keyframes helixPulse {
0%, 100% { opacity: 0.55; r: 4.3; }
50% { opacity: 1; r: 6.4; }
}
@keyframes rungGlow {
0%, 100% { stroke-opacity: 0.28; }
50% { stroke-opacity: 0.95; }
}
@keyframes orbitSpin {
0% { transform: rotate(0deg); }
100% { transform: rotate(360deg); }
}
@keyframes orbitSpinReverse {
0% { transform: rotate(360deg); }
100% { transform: rotate(0deg); }
}

.wheel-fwd { stroke-dasharray: 4 4; animation: treadForward 0.42s linear infinite; }
.wheel-rev { stroke-dasharray: 4 4; animation: treadReverse 0.42s linear infinite; }
.sonar-ring { transform-origin: 160px 42px; animation: radarRipple 2s ease-out infinite; }
.wave-line { stroke-dasharray: 8 4; animation: waveMotion 2.8s linear infinite; }
.dna-node-a { animation: helixPulse 2.1s ease-in-out infinite; }
.dna-node-b { animation: helixPulse 2.1s ease-in-out 1.05s infinite; }
.dna-rung { animation: rungGlow 2.3s ease-in-out infinite; }
.arc-ring-cw { transform-origin: 110px 122px; animation: orbitSpin 18s linear infinite; }
.arc-ring-ccw { transform-origin: 110px 122px; animation: orbitSpinReverse 12s linear infinite; }

/* --- Landing Page Components --- */
.nav-bar {
background: rgba(18, 14, 34, 0.90);
border: 1px solid rgba(255, 183, 3, 0.22);
border-radius: 18px;
padding: 12px 22px;
margin-bottom: 16px;
backdrop-filter: blur(18px);
display: flex;
justify-content: space-between;
align-items: center;
flex-wrap: wrap;
gap: 12px;
box-shadow: 0 12px 34px rgba(0, 0, 0, 0.45);
animation: panelRise 0.4s ease-out;
}
.hero-stage {
background: linear-gradient(135deg, rgba(22, 16, 42, 0.95), rgba(33, 18, 48, 0.92));
border: 1px solid rgba(255, 90, 54, 0.32);
border-radius: 24px;
padding: 32px 34px;
margin-bottom: 16px;
box-shadow: 0 22px 54px rgba(0, 0, 0, 0.55), inset 0 0 40px rgba(255, 90, 54, 0.07);
animation: panelRise 0.55s cubic-bezier(0.16, 1, 0.3, 1);
}
.hero-badge {
display: inline-flex;
align-items: center;
gap: 8px;
font-family: 'JetBrains Mono', monospace;
font-size: 11px;
font-weight: 700;
color: #ffd166;
background: rgba(255, 183, 3, 0.14);
border: 1px solid rgba(255, 183, 3, 0.42);
padding: 5px 14px;
border-radius: 999px;
margin-bottom: 14px;
}
.hero-heading {
font-size: 36px;
font-weight: 800;
line-height: 1.15;
letter-spacing: -0.7px;
color: #ffffff;
margin-bottom: 12px;
}
.hero-heading span {
background: linear-gradient(90deg, #ff5a36, #ffb703, #ec4899, #8b5cf6);
background-size: 200% auto;
animation: prismFlow 5s linear infinite;
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
}
.hero-copy {
font-size: 15px;
line-height: 1.65;
color: var(--text-secondary);
margin-bottom: 18px;
}
.tag-row { display: flex; gap: 8px; flex-wrap: wrap; }
.prism-tag {
font-family: 'JetBrains Mono', monospace;
font-size: 11px;
font-weight: 600;
padding: 5px 11px;
border-radius: 9px;
background: rgba(139, 92, 246, 0.14);
border: 1px solid rgba(139, 92, 246, 0.35);
color: #ddd6fe;
}
.preview-holo {
background: linear-gradient(165deg, rgba(16, 12, 32, 0.94), rgba(28, 17, 46, 0.92));
border: 1px solid rgba(255, 183, 3, 0.34);
border-radius: 22px;
padding: 18px;
animation: levitate 5.2s ease-in-out infinite;
box-shadow: 0 20px 44px rgba(0, 0, 0, 0.55);
}
.phase-card {
background: var(--glass-card);
border: 1px solid var(--border-subtle);
border-top: 3px solid var(--accent-top, #ff5a36);
border-radius: 18px;
padding: 18px;
height: 100%;
backdrop-filter: blur(16px);
transition: transform 0.28s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.28s ease, box-shadow 0.28s ease;
animation: panelRise 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}
.phase-card:hover {
transform: translateY(-6px);
border-color: rgba(255, 183, 3, 0.45);
box-shadow: 0 18px 34px rgba(0, 0, 0, 0.45);
}
.phase-code {
font-family: 'JetBrains Mono', monospace;
font-size: 11px;
font-weight: 800;
color: #ffb703;
margin-bottom: 6px;
}
.phase-title { font-size: 16px; font-weight: 800; color: #ffffff; margin-bottom: 6px; }
.phase-body { font-size: 13px; line-height: 1.58; color: var(--text-secondary); }
.spec-box {
background: rgba(16, 12, 32, 0.90);
border: 1px solid rgba(255, 255, 255, 0.09);
border-radius: 16px;
padding: 15px 17px;
height: 100%;
transition: border-color 0.25s ease, transform 0.25s ease;
}
.spec-box:hover { border-color: rgba(255, 90, 54, 0.48); transform: translateY(-3px); }
.spec-title { font-size: 14px; font-weight: 800; margin-bottom: 7px; }
.spec-items { font-size: 12.5px; line-height: 1.68; color: #e2e8f0; }
.cta-strip {
background: linear-gradient(135deg, rgba(38, 18, 42, 0.94), rgba(22, 16, 44, 0.94));
border: 1px solid rgba(255, 90, 54, 0.38);
border-radius: 18px;
padding: 20px 26px;
margin-top: 14px;
display: flex;
justify-content: space-between;
align-items: center;
flex-wrap: wrap;
gap: 14px;
}

/* --- Login Gate Components --- */
.auth-card {
background: linear-gradient(160deg, rgba(22, 16, 42, 0.96), rgba(32, 18, 48, 0.94));
border: 1px solid rgba(255, 183, 3, 0.36);
border-top: 3px solid #ff5a36;
border-radius: 24px;
padding: 28px 30px 22px 30px;
margin-top: 14px;
box-shadow: 0 26px 60px rgba(0, 0, 0, 0.6);
animation: panelRise 0.45s cubic-bezier(0.16, 1, 0.3, 1);
}
.auth-title { font-size: 22px; font-weight: 800; color: #ffffff; text-align: center; margin-top: 8px; }
.auth-sub { font-size: 13px; color: var(--text-muted); text-align: center; margin-top: 4px; margin-bottom: 14px; }
.auth-hint {
background: rgba(255, 183, 3, 0.12);
border: 1px solid rgba(255, 183, 3, 0.32);
border-radius: 11px;
padding: 9px 12px;
font-family: 'JetBrains Mono', monospace;
font-size: 11px;
color: #ffd166;
margin-bottom: 12px;
text-align: center;
}

/* --- Dashboard Console Components --- */
.studio-header {
background: linear-gradient(135deg, rgba(22, 16, 42, 0.95), rgba(34, 18, 50, 0.92));
border: 1px solid rgba(255, 183, 3, 0.25);
border-left: 4px solid var(--coral);
border-radius: 18px;
padding: 13px 22px;
margin-bottom: 12px;
backdrop-filter: blur(18px);
display: flex;
justify-content: space-between;
align-items: center;
gap: 14px;
flex-wrap: wrap;
box-shadow: 0 14px 36px rgba(0, 0, 0, 0.48);
animation: panelRise 0.45s cubic-bezier(0.16, 1, 0.3, 1);
}
.hdr-left { display: flex; align-items: center; gap: 14px; }
.studio-title { font-size: 21px; font-weight: 800; letter-spacing: -0.3px; color: #ffffff; }
.studio-title span {
background: linear-gradient(90deg, #ff5a36, #ffb703, #ec4899);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
}
.studio-sub { font-size: 12.5px; color: var(--text-muted); font-weight: 500; margin-top: 2px; }
.hdr-right { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.badge-pill {
font-family: 'JetBrains Mono', monospace;
font-size: 11px;
font-weight: 700;
padding: 6px 12px;
border-radius: 10px;
display: inline-flex;
align-items: center;
gap: 7px;
}
.b-violet { background: rgba(139, 92, 246, 0.16); border: 1px solid rgba(139, 92, 246, 0.42); color: #ddd6fe; }
.b-gold { background: rgba(255, 183, 3, 0.14); border: 1px solid rgba(255, 183, 3, 0.42); color: #ffd166; }
.b-coral { background: rgba(255, 90, 54, 0.15); border: 1px solid rgba(255, 90, 54, 0.44); color: #ffab91; }
.gold-beacon {
width: 8px;
height: 8px;
border-radius: 50%;
background: #ffb703;
animation: goldPulse 1.9s infinite;
}

.sec-bar {
display: flex;
justify-content: space-between;
align-items: center;
background: rgba(22, 17, 42, 0.88);
border: 1px solid rgba(255, 255, 255, 0.09);
border-radius: 12px;
padding: 7px 13px;
margin: 4px 0 9px 0;
}
.sec-left { display: flex; align-items: center; gap: 8px; }
.sec-idx {
font-family: 'JetBrains Mono', monospace;
font-size: 10.5px;
font-weight: 800;
color: #0b0914;
background: linear-gradient(135deg, #ff5a36, #ffb703);
padding: 2px 8px;
border-radius: 6px;
}
.sec-name { font-size: 13.5px; font-weight: 800; color: #ffffff; letter-spacing: -0.1px; }
.sec-note { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: var(--text-muted); }

.status-banner {
border-radius: 12px;
padding: 8px 14px;
font-size: 12.5px;
font-weight: 700;
display: flex;
align-items: center;
justify-content: center;
gap: 8px;
height: 44px;
transition: all 0.25s ease;
}
.sb-mint { background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.45); color: #6ee7b7; }
.sb-gold { background: rgba(255, 183, 3, 0.14); border: 1px solid rgba(255, 183, 3, 0.45); color: #ffd166; }
.sb-violet { background: rgba(139, 92, 246, 0.15); border: 1px solid rgba(139, 92, 246, 0.45); color: #ddd6fe; }
.sb-flare { background: rgba(236, 72, 153, 0.20); border: 1px solid rgba(255, 90, 54, 0.70); color: #fbcfe8; animation: alertFlare 1.5s infinite; }

/* --- Animated Telemetry Channel Cards --- */
.sensor-tile {
background: var(--glass-card);
border: 1px solid var(--border-subtle);
border-top: 3px solid var(--tile-accent, #ff5a36);
border-radius: 18px;
padding: 12px 15px 8px 15px;
margin-top: 4px;
margin-bottom: 12px;
backdrop-filter: blur(16px);
transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.25s ease, box-shadow 0.25s ease;
animation: panelRise 0.55s cubic-bezier(0.16, 1, 0.3, 1);
}
.sensor-tile:hover {
transform: translateY(-4px);
border-color: rgba(255, 183, 3, 0.38);
box-shadow: 0 14px 30px rgba(0, 0, 0, 0.45);
}
.tile-row { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
.tile-info { flex: 1; min-width: 0; }
.tile-pin { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; color: var(--text-muted); letter-spacing: 0.4px; }
.tile-lbl { font-size: 13px; font-weight: 700; color: #f1f5f9; margin-top: 1px; }
.tile-num { font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; font-size: 25px; font-weight: 800; color: #ffffff; margin: 2px 0 4px 0; }
.tile-chip { display: inline-block; font-size: 10.5px; font-weight: 700; padding: 2px 9px; border-radius: 999px; }
.tile-hint { font-size: 11px; color: #cbd5e1; margin-top: 4px; opacity: 0.85; }

/* --- Bento Panels --- */
.bento-card {
background: var(--glass-card);
border: 1px solid var(--border-subtle);
border-radius: 18px;
padding: 13px 14px;
margin-bottom: 10px;
backdrop-filter: blur(16px);
}
.mini-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px; margin-top: 8px; }
.mini-stat {
background: var(--glass-inner);
border: 1px solid rgba(255, 255, 255, 0.08);
border-radius: 10px;
padding: 6px 9px;
display: flex;
justify-content: space-between;
align-items: center;
font-size: 11px;
}
.ms-k { color: var(--text-muted); font-weight: 600; }
.ms-v { font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #ffd166; }

.reactor-card {
background: linear-gradient(170deg, rgba(20, 15, 38, 0.94), rgba(30, 18, 46, 0.92));
border: 1px solid rgba(255, 90, 54, 0.34);
border-radius: 18px;
padding: 12px;
margin-bottom: 10px;
text-align: center;
box-shadow: inset 0 0 28px rgba(255, 90, 54, 0.08);
}
.reactor-legend {
display: flex;
justify-content: space-between;
font-family: 'JetBrains Mono', monospace;
font-size: 10px;
font-weight: 700;
padding: 5px 8px;
border-radius: 8px;
background: rgba(11, 9, 20, 0.78);
margin-top: 6px;
}

/* --- Pathology Report Cards --- */
.report-top {
background: linear-gradient(135deg, rgba(24, 17, 44, 0.94), rgba(36, 20, 52, 0.92));
border-radius: 18px;
padding: 14px 16px;
margin-bottom: 10px;
animation: panelRise 0.4s cubic-bezier(0.16, 1, 0.3, 1);
}
.report-disease { font-size: 19px; font-weight: 800; color: #ffffff; line-height: 1.25; }
.chip-list { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 7px; }
.meta-pill {
font-size: 11px;
font-weight: 600;
padding: 3px 9px;
border-radius: 8px;
background: rgba(255, 255, 255, 0.07);
border: 1px solid rgba(255, 255, 255, 0.11);
color: #f1f5f9;
}

.kpi-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 7px; margin-bottom: 9px; }
.kpi-item { background: var(--glass-inner); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 12px; padding: 9px 11px; }
.kpi-k { font-size: 11px; color: var(--text-muted); font-weight: 600; }
.kpi-v { font-family: 'JetBrains Mono', monospace; font-size: 15px; font-weight: 800; margin-top: 2px; }
.kpi-s { font-size: 10.5px; color: var(--text-secondary); margin-top: 2px; }

.meter-box { background: var(--glass-inner); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 12px; padding: 10px 12px; margin-bottom: 9px; }
.meter-title { font-size: 12px; font-weight: 700; color: #ffffff; margin-bottom: 5px; }
.meter-row { display: flex; justify-content: space-between; font-size: 11px; margin-bottom: 3px; color: #e2e8f0; }
.meter-track { width: 100%; height: 8px; background: rgba(255, 255, 255, 0.08); border-radius: 999px; overflow: hidden; }
.meter-bar { height: 100%; border-radius: 999px; background-size: 200% 100%; animation: prismFlow 2.8s linear infinite; transition: width 0.5s ease; }

.guide-card {
background: var(--glass-inner);
border: 1px solid rgba(255, 255, 255, 0.09);
border-radius: 14px;
padding: 12px 13px;
font-size: 12.6px;
line-height: 1.58;
color: #f1f5f9;
min-height: 168px;
}
.guide-head { font-size: 12px; font-weight: 800; margin-bottom: 6px; }

/* --- Coral-Gold Gradient Buttons --- */
div.stButton > button {
width: 100%;
height: 41px;
font-family: 'Plus Jakarta Sans', sans-serif !important;
font-size: 12.5px !important;
font-weight: 700 !important;
color: #ffffff !important;
background: linear-gradient(135deg, rgba(38, 24, 62, 0.95), rgba(24, 17, 44, 0.95)) !important;
border: 1px solid rgba(255, 183, 3, 0.36) !important;
border-radius: 11px !important;
transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
}
div.stButton > button:hover {
background: linear-gradient(135deg, #ff5a36, #ffb703) !important;
color: #0b0914 !important;
border-color: #ffffff !important;
transform: translateY(-2px);
box-shadow: 0 8px 20px rgba(255, 90, 54, 0.38) !important;
}
div.stButton > button:active { transform: scale(0.97); }

.empty-prism {
background: rgba(20, 16, 38, 0.72);
border: 1px dashed rgba(255, 183, 3, 0.38);
border-radius: 18px;
padding: 64px 24px;
text-align: center;
color: #e2e8f0;
}
</style>
""", unsafe_allow_html=True)

# =========================================================================
# BACKEND API & KINETIC SVG HELPERS
# =========================================================================
def fetch_system_status():
    try:
        r = requests.get(f"{BACKEND_URL}/api/status", timeout=2.0)
        if r.status_code == 200:
            return True, r.json()
    except Exception:
        pass
    return False, None

def link_rover_ip_manual(ip_str: str):
    try:
        r = requests.post(f"{BACKEND_URL}/api/set_rover_ip", json={"ip": ip_str}, timeout=2.5)
        return r.status_code == 200, r.json()
    except Exception as e:
        return False, {"message": str(e)}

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

def clear_scan_history():
    try:
        requests.post(f"{BACKEND_URL}/api/clear_history", timeout=1.5)
    except Exception:
        pass

def safe_upload_url(raw_name, cache_tag=""):
    if not raw_name:
        return None
    s = str(raw_name).strip()
    if s.startswith("http://") or s.startswith("https://"):
        base = s
    else:
        fname = os.path.basename(s.split("?")[0].replace("\\", "/"))
        base = f"{BACKEND_URL}/uploads/{quote(fname)}"
    if cache_tag:
        sep = "&" if "?" in base else "?"
        return f"{base}{sep}v={quote(str(cache_tag))}"
    return base

def sec_header(num: str, title: str, subtitle: str):
    st.markdown(
        f'<div class="sec-bar">'
        f'<div class="sec-left"><span class="sec-idx">{html.escape(num)}</span>'
        f'<span class="sec-name">{html.escape(title)}</span></div>'
        f'<span class="sec-note">{html.escape(subtitle)}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

def svg_arc_emblem(size: int = 38) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 40 40">'
        f'<circle cx="20" cy="20" r="18" fill="rgba(255,90,54,0.14)" stroke="#ff5a36" stroke-width="1.5" stroke-dasharray="6 3"/>'
        f'<circle cx="20" cy="20" r="12" fill="none" stroke="#ffb703" stroke-width="1.4" stroke-dasharray="4 3"/>'
        f'<path d="M13,10 C27,15 27,25 13,30" fill="none" stroke="#ff5a36" stroke-width="2" stroke-linecap="round"/>'
        f'<path d="M27,10 C13,15 13,25 27,30" fill="none" stroke="#ffb703" stroke-width="2" stroke-linecap="round"/>'
        f'<circle cx="20" cy="20" r="3" fill="#ffffff"/>'
        f'</svg>'
    )

def svg_gauge_and_wave(pct: float, color_hex: str, center_txt: str, wave_path: str) -> tuple[str, str]:
    clamped = min(100.0, max(0.0, float(pct)))
    circ = 188.5
    offset = round(circ * (1.0 - clamped / 100.0), 1)
    ring_svg = (
        f'<svg width="68" height="68" viewBox="0 0 76 76">'
        f'<circle cx="38" cy="38" r="30" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="6"/>'
        f'<circle cx="38" cy="38" r="30" fill="none" stroke="{color_hex}" stroke-width="6" '
        f'stroke-linecap="round" stroke-dasharray="{circ}" stroke-dashoffset="{offset}" '
        f'transform="rotate(-90 38 38)"/>'
        f'<text x="38" y="42" text-anchor="middle" fill="#ffffff" font-family="JetBrains Mono, monospace" '
        f'font-size="12" font-weight="800">{html.escape(center_txt)}</text>'
        f'</svg>'
    )
    wave_svg = (
        f'<svg width="100%" height="18" viewBox="0 0 220 18" preserveAspectRatio="none" style="margin-top:6px;">'
        f'<path d="{wave_path}" fill="none" stroke="{color_hex}" stroke-opacity="0.22" stroke-width="1.5"/>'
        f'<path class="wave-line" d="{wave_path}" fill="none" stroke="{color_hex}" stroke-width="1.8"/>'
        f'</svg>'
    )
    return ring_svg, wave_svg

def build_arc_helix_core_svg(has_scan: bool, is_sick: bool, soil: int, temp: float, hum: float) -> str:
    """Kinetic Arc-Reactor HUD Ring + Animated Double-Helix DNA Fusion Visualizer."""
    strand_a = "#ff5a36"   # Coral Vision Strand
    strand_b = "#ffb703"   # Solar Gold Telemetry Strand
    fusion_col = "#ec4899" if (has_scan and is_sick) else ("#10b981" if has_scan else "#8b5cf6")

    rungs, nodes_a, nodes_b = [], [], []
    coords = [
        (28, 62, 158), (49, 90, 130), (70, 142, 78), (91, 158, 62),
        (112, 130, 90), (133, 78, 142), (154, 62, 158), (175, 90, 130),
        (196, 142, 78), (217, 158, 62)
    ]
    for idx, (y, x1, x2) in enumerate(coords):
        delay = round(idx * 0.20, 2)
        mid_x = int((x1 + x2) / 2)
        rungs.append(
            f'<line class="dna-rung" x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" '
            f'stroke="{fusion_col}" stroke-width="2" style="animation-delay:{delay}s;"/>'
            f'<circle cx="{mid_x}" cy="{y}" r="2.3" fill="#ffffff" opacity="0.85"/>'
        )
        nodes_a.append(f'<circle class="dna-node-a" cx="{x1}" cy="{y}" r="4.5" fill="{strand_a}" style="animation-delay:{delay}s;"/>')
        nodes_b.append(f'<circle class="dna-node-b" cx="{x2}" cy="{y}" r="4.5" fill="{strand_b}" style="animation-delay:{delay}s;"/>')

    return (
        f'<svg width="100%" height="236" viewBox="0 0 220 245">'
        f'<defs>'
        f'<radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#ff5a36" stop-opacity="0.22"/>'
        f'<stop offset="65%" stop-color="#8b5cf6" stop-opacity="0.10"/>'
        f'<stop offset="100%" stop-color="#0b0914" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<circle cx="110" cy="122" r="96" fill="url(#coreGlow)"/>'
        # Rotating Arc-Reactor Orbital Rings
        f'<circle class="arc-ring-cw" cx="110" cy="122" r="92" fill="none" stroke="rgba(255,183,3,0.34)" stroke-width="2" stroke-dasharray="14 8 4 8"/>'
        f'<circle class="arc-ring-ccw" cx="110" cy="122" r="76" fill="none" stroke="rgba(255,90,54,0.38)" stroke-width="1.8" stroke-dasharray="10 6"/>'
        f'<circle cx="110" cy="122" r="58" fill="none" stroke="rgba(139,92,246,0.28)" stroke-width="1"/>'
        # DNA Double Helix Inside Reactor
        f'{"".join(rungs)}'
        f'<path d="M62,28 C90,49 142,70 158,91 C130,112 78,133 62,154 C90,175 142,196 158,217" '
        f'fill="none" stroke="{strand_a}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M158,28 C130,49 78,70 62,91 C90,112 142,133 158,154 C130,175 78,196 62,217" '
        f'fill="none" stroke="{strand_b}" stroke-width="2.6" stroke-linecap="round"/>'
        f'{"".join(nodes_a)}'
        f'{"".join(nodes_b)}'
        f'<text x="110" y="239" text-anchor="middle" fill="#ffd166" font-family="JetBrains Mono, monospace" '
        f'font-size="8.5" font-weight="700">CORE SYNC: S{soil}% · T{temp:.0f}° · H{hum:.0f}%</text>'
        f'</svg>'
    )

def build_rover_twin_svg(cmd: str, speed: int, radar_deg: int, soil_deg: int, obstacle: bool, auto_mode: bool) -> str:
    c = cmd.lower().strip()
    fl_cls = fr_cls = rl_cls = rr_cls = ""
    fl_col = fr_col = rl_col = rr_col = "#64748b"
    if c == "forward":
        fl_cls = fr_cls = rl_cls = rr_cls = "wheel-fwd"
        fl_col = fr_col = rl_col = rr_col = "#10b981"
    elif c == "backward":
        fl_cls = fr_cls = rl_cls = rr_cls = "wheel-rev"
        fl_col = fr_col = rl_col = rr_col = "#ffb703"
    elif c == "left":
        fl_cls = rl_cls = "wheel-rev"
        fr_cls = rr_cls = "wheel-fwd"
        fl_col = rl_col = "#ffb703"
        fr_col = rr_col = "#ff5a36"
    elif c == "right":
        fl_cls = rl_cls = "wheel-fwd"
        fr_cls = rr_cls = "wheel-rev"
        fl_col = rl_col = "#ff5a36"
        fr_col = rr_col = "#ffb703"

    turret_rot = max(-75, min(75, 90 - int(radar_deg)))
    arm_rot = max(0, min(90, int(soil_deg) - 10))
    beam_col = "#ec4899" if obstacle else ("#ffb703" if auto_mode else "#8b5cf6")
    probe_col = "#10b981" if soil_deg >= 60 else "#c4b5fd"
    pwm_w = int((min(255, max(0, speed)) / 255.0) * 82)

    return (
        f'<svg width="100%" height="172" viewBox="0 0 320 176">'
        f'<defs>'
        f'<linearGradient id="velvetBody" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#1e1638"/><stop offset="100%" stop-color="#311b4b"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<circle class="sonar-ring" cx="160" cy="42" r="25" fill="none" stroke="{beam_col}" stroke-width="1.5"/>'
        f'<g transform="rotate({turret_rot} 160 42)">'
        f'<polygon points="160,42 128,4 192,4" fill="{beam_col}" fill-opacity="0.22"/>'
        f'<rect x="146" y="34" width="28" height="12" rx="4" fill="#0b0914" stroke="{beam_col}" stroke-width="1.6"/>'
        f'<circle cx="153" cy="34" r="2.8" fill="{beam_col}"/>'
        f'<circle cx="167" cy="34" r="2.8" fill="{beam_col}"/>'
        f'</g>'
        f'<rect x="92" y="50" width="16" height="31" rx="5" fill="#0b0914" stroke="{fl_col}" stroke-width="2.4" class="{fl_cls}"/>'
        f'<rect x="92" y="109" width="16" height="31" rx="5" fill="#0b0914" stroke="{rl_col}" stroke-width="2.4" class="{rl_cls}"/>'
        f'<rect x="212" y="50" width="16" height="31" rx="5" fill="#0b0914" stroke="{fr_col}" stroke-width="2.4" class="{fr_cls}"/>'
        f'<rect x="212" y="109" width="16" height="31" rx="5" fill="#0b0914" stroke="{rr_col}" stroke-width="2.4" class="{rr_cls}"/>'
        f'<rect x="112" y="43" width="96" height="104" rx="15" fill="url(#velvetBody)" stroke="rgba(255,90,54,0.65)" stroke-width="1.6"/>'
        f'<rect x="121" y="54" width="78" height="82" rx="9" fill="rgba(11,9,20,0.74)" stroke="rgba(255,183,3,0.22)"/>'
        f'<text x="160" y="70" text-anchor="middle" fill="#ffffff" font-family="Plus Jakarta Sans, sans-serif" font-size="10.5" font-weight="800">AGRIBOT 4WD</text>'
        f'<text x="160" y="84" text-anchor="middle" fill="#ffb703" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700">DRIVE: {html.escape(c.upper())}</text>'
        f'<rect x="119" y="95" width="82" height="7" rx="3.5" fill="rgba(255,255,255,0.10)"/>'
        f'<rect x="119" y="95" width="{pwm_w}" height="7" rx="3.5" fill="#ff5a36"/>'
        f'<text x="160" y="115" text-anchor="middle" fill="#e2e8f0" font-family="JetBrains Mono, monospace" font-size="8">PWM: {speed}/255</text>'
        f'<text x="160" y="128" text-anchor="middle" fill="#ff8a65" font-family="JetBrains Mono, monospace" font-size="8">RADAR D25: {radar_deg}°</text>'
        f'<g transform="rotate({arm_rot} 208 95)">'
        f'<rect x="208" y="91" width="42" height="8" rx="4" fill="#1e1638" stroke="{probe_col}" stroke-width="1.5"/>'
        f'<circle cx="250" cy="95" r="4.5" fill="{probe_col}"/>'
        f'</g>'
        f'<text x="272" y="163" text-anchor="middle" fill="{probe_col}" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700">ARM D13: {soil_deg}°</text>'
        f'<text x="48" y="163" text-anchor="middle" fill="#c4b5fd" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700">L298N DUAL-H</text>'
        f'</svg>'
    )

def build_preventive_plan(is_sick: bool, severity: str, soil: int, temp: float, humid: float, auto_mode: bool) -> str:
    sev_l = severity.lower()
    patrol_state = "currently patrolling" if auto_mode else "ready for patrol"
    steps = []
    if is_sick and any(k in sev_l for k in ("severe", "high", "critical")):
        steps.append("1. <b>Rover Action:</b> Hold rover at this plant marker until infected leaves are pruned.")
    elif is_sick:
        steps.append(f"1. <b>Rover Action:</b> Log zone marker and continue scanning remaining rows ({patrol_state}).")
    else:
        steps.append(f"1. <b>Rover Action:</b> Healthy foliage—rover ({patrol_state}) can proceed safely.")

    if soil < 32:
        steps.append(f"2. <b>Soil & Water:</b> Dry root zone ({soil}%). Irrigate gently at base without wetting leaves.")
    elif soil > 75:
        steps.append(f"2. <b>Soil & Water:</b> Saturated soil ({soil}%). Pause irrigation to prevent root & fungal rot.")
    else:
        steps.append(f"2. <b>Soil & Water:</b> Moisture ({soil}%) is optimal inside the 35%–70% crop range.")

    if humid > 75:
        steps.append(f"3. <b>Climate Watch:</b> High humidity ({humid:.0f}%) favors spores—improve canopy airflow.")
    elif temp > 35:
        steps.append(f"3. <b>Climate Watch:</b> High heat ({temp:.1f}°C)—water early morning or evening.")
    else:
        steps.append("3. <b>Re-Scan Schedule:</b> Capture a follow-up leaf scan in 24–48 hours.")
    return "<br>".join(steps)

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
        return "Obstacle-Avoiding Auto-Patrol engaged."
    elif any(k in p for k in ["scan", "photo", "camera", "leaf"]):
        trigger_esp32_cam()
        return "ESP32-CAM capture triggered."
    return "Commands: 'forward', 'left', 'right', 'back', 'auto', 'scan leaf', 'stop'."


# =========================================================================
# VIEW 1: FULL ANIMATED PROJECT LANDING PAGE
# =========================================================================
def render_landing_page():
    backend_up, live_preview = fetch_system_status()
    rover_up = bool(live_preview.get("robot_connected", live_preview.get("rover_connected", False))) if isinstance(live_preview, dict) else False
    srv_badge = "FLASK AI CORE: ONLINE" if backend_up else "FLASK AI CORE: STANDBY"

    nav_l, nav_b1, nav_b2 = st.columns([3.6, 1.1, 1.2])
    with nav_l:
        st.markdown(
            f'<div class="nav-bar" style="margin-bottom:0;">'
            f'<div class="hdr-left">{svg_arc_emblem(36)}'
            f'<div><div class="studio-title" style="font-size:18px;">TERRAGENESIS // <span>SOLAR PRISM AI</span></div>'
            f'<div class="studio-sub">Autonomous Edge AgTech Rover & Multi-Modal Plant Pathology Studio</div></div></div>'
            f'<div class="badge-pill b-gold"><div class="gold-beacon"></div>{srv_badge}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with nav_b1:
        st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
        if st.button("🔐 Operator Login", key="nav_login_btn"):
            st.session_state["active_page"] = "login"
            st.rerun()
    with nav_b2:
        st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
        if st.button("🚀 Launch Studio", key="nav_console_btn"):
            st.session_state["authenticated"] = True
            st.session_state["operator_name"] = "Guest Evaluator"
            st.session_state["operator_role"] = "Live Demo Session"
            st.session_state["active_page"] = "dashboard"
            st.rerun()

    st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)

    h_left, h_right = st.columns([1.45, 1.05], gap="large")
    with h_left:
        st.markdown(
            '<div class="hero-stage">'
            '<div class="hero-badge">🔥 100% EDGE-LOCAL • ZERO CLOUD API • DUAL-ESP32 ARCHITECTURE</div>'
            '<div class="hero-heading">Autonomous Crop Intelligence, From <span>Root Soil to Cellular Lesion</span></div>'
            '<div class="hero-copy">'
            '<b>TERRAGENESIS AI (AGRIBOT)</b> combines an autonomous 4WD obstacle-avoiding rover, a servo-actuated soil moisture dipper, '
            'micro-climate telemetry, and wireless ESP32-CAM vision with a 3-Stage Local AI Brain—diagnosing plant disease and '
            'prescribing agronomist treatments completely offline.'
            '</div>'
            '<div class="tag-row">'
            '<span class="prism-tag">ESP32 DevKit + ESP32-CAM</span>'
            '<span class="prism-tag">OpenCV Grad-CAM Attention</span>'
            '<span class="prism-tag">Random Forest Sensor Fusion</span>'
            '<span class="prism-tag">Local Ollama qwen2.5:1.5b</span>'
            '<span class="prism-tag">Closed-Loop Rover Alerting</span>'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        cta1, cta2, cta3 = st.columns([1.2, 1.3, 1.2])
        with cta1:
            if st.button("🔐 Sign In to Studio", key="hero_login"):
                st.session_state["active_page"] = "login"
                st.rerun()
        with cta2:
            if st.button("⚡ Instant Demo / Viva Mode", key="hero_demo"):
                st.session_state["authenticated"] = True
                st.session_state["operator_name"] = "Viva Evaluator"
                st.session_state["operator_role"] = "Full Command Access"
                st.session_state["active_page"] = "dashboard"
                st.rerun()
        with cta3:
            st.markdown(
                f'<div class="status-banner {"sb-mint" if rover_up else "sb-violet"}" style="height:41px;">'
                f'{"🟢 Rover Linked Live" if rover_up else "📡 Ready for Rover & Uploads"}'
                f'</div>',
                unsafe_allow_html=True,
            )

    with h_right:
        arc_preview = build_arc_helix_core_svg(True, False, 48, 26.5, 64.0)
        st.markdown(
            f'<div class="preview-holo">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">'
            f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:11px;font-weight:800;color:#ff8a65;">KINETIC ARC-HELIX ENGINE</span>'
            f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:10.5px;color:#ffd166;">VISION + TELEMETRY</span>'
            f'</div>'
            f'{arc_preview}'
            f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:8px;text-align:center;">'
            f'<div class="mini-stat" style="justify-content:center;"><span class="ms-v" style="color:#ff8a65;">CV + ML + LLM</span></div>'
            f'<div class="mini-stat" style="justify-content:center;"><span class="ms-v">25cm FAILSAFE</span></div>'
            f'<div class="mini-stat" style="justify-content:center;"><span class="ms-v" style="color:#c4b5fd;">CSV AUDIT</span></div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    sec_header("ARCH-01", "END-TO-END AUTONOMOUS SYSTEM WORKFLOW", "HARDWARE • TELEMETRY • LOCAL AI PIPELINE")
    w1, w2, w3, w4 = st.columns(4, gap="medium")
    phases = [
        ("PHASE 01", "Autonomous Radar Patrol", "#ff5a36",
         "4WD L298N chassis navigates crop rows via a non-blocking millis() state machine. HC-SR04 sonar on a D25 servo scans 155° Left & 25° Right to steer clear of obstacles or execute dead-end U-turns."),
        ("PHASE 02", "Soil & Micro-Climate Probing", "#ffb703",
         "At crop stations, the D13 servo dips a capacitive probe (D34) into root soil while a custom WDT-safe DHT11 driver (D4) measures ambient temperature and relative humidity."),
        ("PHASE 03", "ESP32-CAM Leaf Acquisition", "#ec4899",
         "ESP32-CAM polls the local Flask server over Wi-Fi, captures high-clarity leaf macro images on station trigger or manual command, and streams frames directly to the local AI pipeline."),
        ("PHASE 04", "3-Stage Multi-Modal AI Brain", "#8b5cf6",
         "OpenCV segments healthy vs. lesion tissue & generates Grad-CAM maps, Random Forest fuses vision + sensor data, and local Ollama (qwen2.5:1.5b) writes treatment steps—pausing the rover on severe blight."),
    ]
    for col, (p_num, p_title, p_col, p_desc) in zip((w1, w2, w3, w4), phases):
        with col:
            st.markdown(
                f'<div class="phase-card" style="--accent-top:{p_col};">'
                f'<div class="phase-code">{p_num}</div>'
                f'<div class="phase-title">{p_title}</div>'
                f'<div class="phase-body">{p_desc}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)

    sec_header("ARCH-02", "COMPLETE HARDWARE PINOUT & LOCAL AI STACK", "VERIFIED ENGINEERING SPECIFICATIONS")
    hw1, hw2, hw3 = st.columns(3, gap="medium")
    with hw1:
        st.markdown(
            '<div class="spec-box">'
            '<div class="spec-title" style="color:#ff8a65;">🤖 Edge Rover Controller (ESP32 DevKit)</div>'
            '<div class="spec-items">'
            '• <b>4WD Motor Drive:</b> L298N Dual H-Bridge (ENA D32, ENB D33, IN1–IN4 D26/D27/D14/D16)<br>'
            '• <b>Ultrasonic Radar:</b> HC-SR04 (Trig D18, Echo D19) + D25 Turret Servo<br>'
            '• <b>Soil & Climate:</b> Capacitive Soil ADC (D34), D13 Dipper Servo, DHT11 (D4)<br>'
            '• <b>Alerts & Network:</b> Smart 3-Beep Buzzer (D5), Wi-Fi STA + AGRIBOT_ROVER AP fallback'
            '</div></div>',
            unsafe_allow_html=True,
        )
    with hw2:
        st.markdown(
            '<div class="spec-box">'
            '<div class="spec-title" style="color:#ffd166;">📸 Vision & Local Inference Backend</div>'
            '<div class="spec-items">'
            '• <b>Camera Node:</b> ESP32-CAM (AI-Thinker) wireless trigger & JPEG upload<br>'
            '• <b>API & Discovery:</b> Multi-threaded Flask Server (Port 5000) with auto + direct IP lock<br>'
            '• <b>Computer Vision:</b> OpenCV HSV leaf tissue segmentation + Grad-CAM attention heatmap<br>'
            '• <b>Sensor-Fusion ML:</b> Scikit-Learn Random Forest classifier + Local Ollama LLM'
            '</div></div>',
            unsafe_allow_html=True,
        )
    with hw3:
        st.markdown(
            '<div class="spec-box">'
            '<div class="spec-title" style="color:#c4b5fd;">📊 Operator Studio & Safety Loops</div>'
            '<div class="spec-items">'
            '• <b>Live Digital Twin:</b> Real-time SVG 4WD wheel rotation, radar angle & soil arm telemetry<br>'
            '• <b>Closed-Loop Protection:</b> Automatic rover halt & buzzer alert on severe fungal detection<br>'
            '• <b>Offline Resilience:</b> Demo sensor override sliders for laboratory & viva testing<br>'
            '• <b>Field Reporting:</b> Timestamped session pathology log with 1-click CSV export'
            '</div></div>',
            unsafe_allow_html=True,
        )

    cta_l, cta_r = st.columns([3.3, 1.3])
    with cta_l:
        st.markdown(
            '<div class="cta-strip" style="margin-top:14px;">'
            '<div><div style="font-size:17px;font-weight:800;color:#ffffff;">Ready to Control the Rover or Scan Leaf Samples?</div>'
            '<div style="font-size:13px;color:#cbd5e1;margin-top:2px;">Sign in via the Operator Gate or launch directly into the Solar Prism Command Studio.</div></div>'
            '<div style="font-family:\'JetBrains Mono\',monospace;font-size:11.5px;color:#ffd166;">PORT 5000 API • PORT 8501 STUDIO</div>'
            '</div>',
            unsafe_allow_html=True,
        )
    with cta_r:
        st.markdown('<div style="height:22px;"></div>', unsafe_allow_html=True)
        if st.button("🔐 Proceed to Operator Login →", key="footer_login"):
            st.session_state["active_page"] = "login"
            st.rerun()


# =========================================================================
# VIEW 2: ANIMATED OPERATOR LOGIN PAGE
# =========================================================================
def render_login_page():
    backend_up, _ = fetch_system_status()

    _, center_col, _ = st.columns([1.05, 1.15, 1.05])
    with center_col:
        st.markdown(
            f'<div class="auth-card">'
            f'<div style="text-align:center;">{svg_arc_emblem(56)}</div>'
            f'<div class="auth-title">TERRAGENESIS // Operator Access Gate</div>'
            f'<div class="auth-sub">Authenticate to unlock live ESP32 rover actuation & 3-Stage Local AI diagnostics</div>'
            f'<div class="auth-hint">'
            f'Demo Operator ID: <b>operator@terragenesis.ai</b> &nbsp;|&nbsp; Access Key: <b>agribot2026</b>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        with st.form("operator_login_form", clear_on_submit=False):
            op_id = st.text_input("Operator ID or Email", value="operator@terragenesis.ai", placeholder="Enter your name or email")
            op_pass = st.text_input("Access Passkey", value="agribot2026", type="password", placeholder="Enter passkey (min 4 chars)")
            op_role = st.selectbox(
                "Console Session Role",
                ["Field Rover Operator", "Lead Plant Pathologist", "Viva / Project Evaluator"],
            )
            sub_col1, sub_col2 = st.columns(2)
            with sub_col1:
                submitted = st.form_submit_button("🔓 Authenticate & Enter")
            with sub_col2:
                instant_demo = st.form_submit_button("⚡ 1-Click Demo Bypass")

            if submitted:
                clean_id = op_id.strip()
                if len(clean_id) >= 2 and len(op_pass.strip()) >= 4:
                    display_name = clean_id.split("@")[0].replace(".", " ").title()
                    st.session_state["authenticated"] = True
                    st.session_state["operator_name"] = display_name
                    st.session_state["operator_role"] = op_role
                    st.session_state["active_page"] = "dashboard"
                    st.session_state["scan_notice"] = f"Welcome, {display_name}! Solar Prism Studio unlocked."
                    st.rerun()
                else:
                    st.error("Please enter a valid Operator ID and at least a 4-character passkey.")

            if instant_demo:
                st.session_state["authenticated"] = True
                st.session_state["operator_name"] = "Demo Operator"
                st.session_state["operator_role"] = op_role
                st.session_state["active_page"] = "dashboard"
                st.session_state["scan_notice"] = "Instant Demo Session Active!"
                st.rerun()

        b_back, b_stat = st.columns([1, 1.35])
        with b_back:
            if st.button("← Back to Overview", key="login_back_btn"):
                st.session_state["active_page"] = "landing"
                st.rerun()
        with b_stat:
            st.markdown(
                f'<div class="status-banner {"sb-mint" if backend_up else "sb-gold"}" style="height:41px;font-size:11.5px;">'
                f'{"🟢 Flask Backend Connected" if backend_up else "🟡 Start backend/app.py for Live AI"}'
                f'</div>',
                unsafe_allow_html=True,
            )


# =========================================================================
# VIEW 3: FULL SOLAR PRISM & ROYAL OBSIDIAN COMMAND STUDIO
# =========================================================================
def render_dashboard_page():
    if st.session_state.get("scan_notice"):
        st.toast(st.session_state.pop("scan_notice"), icon="🔥")

    backend_online, state = fetch_system_status()
    if not backend_online or not isinstance(state, dict):
        st.markdown(
            '<div class="status-banner sb-flare" style="height:auto;padding:18px;">'
            '⚠️ Backend Offline — Run <code>python backend/app.py</code> in your VS Code terminal.'
            '</div>',
            unsafe_allow_html=True,
        )
        nav_fix1, nav_fix2, _ = st.columns([1, 1, 3])
        with nav_fix1:
            if st.button("🏠 Overview Page", key="offline_home"):
                st.session_state["active_page"] = "landing"
                st.rerun()
        with nav_fix2:
            if st.button("🔄 Retry Connection", key="offline_retry"):
                st.rerun()
        time.sleep(2)
        st.rerun()
        st.stop()

    robot_connected = bool(state.get("robot_connected", state.get("rover_connected", False)))
    active_endpoint = str(state.get("active_endpoint") or state.get("rover_ip") or "Scanning subnet...")
    rover_mode = str(state.get("mode", "OFFLINE"))
    auto_stage = str(state.get("auto_stage", "MANUAL READY"))
    autonomous_mode = bool(state.get("autonomous_mode", False))
    auto_station_ready = bool(state.get("auto_station_ready", False))
    disease_alert = bool(state.get("disease_alert", False))
    sensors = state.get("sensors") or {}
    movement = state.get("movement") or {}
    camera_state = state.get("camera") or {}
    prediction = state.get("prediction") or state.get("latest_diagnosis")
    scan_history = state.get("scan_history") or []

    soil = int(sensors.get("soil_moisture", state.get("soil_moisture", 42)))
    temp = float(sensors.get("temperature", state.get("temperature", 26.5)))
    hum = float(sensors.get("humidity", state.get("humidity", 64.0)))
    dist = float(sensors.get("distance_cm", state.get("distance_cm", 999.0)))
    obstacle = bool(sensors.get("obstacle", state.get("obstacle", False)))
    updated_at = str(sensors.get("updated_at", state.get("last_sensor_time") or "Standby"))
    active_cmd = str(movement.get("command", state.get("command", "stop"))).lower()
    active_speed = int(movement.get("speed", state.get("speed", 235)))
    soil_servo_deg = int(state.get("soil_servo_deg", 10))
    radar_servo_deg = int(state.get("radar_servo_deg", 90))
    cam_trigger_pending = bool(camera_state.get("trigger_pending", state.get("camera_trigger", False)))

    op_name = html.escape(str(st.session_state.get("operator_name", "Operator")))
    link_label = f"ROVER ONLINE • {html.escape(active_endpoint)}" if robot_connected else "DEMO STANDBY • SEARCHING ROVER"

    top_banner, top_home, top_logout = st.columns([4.4, 0.8, 0.8])
    with top_banner:
        st.markdown(
            f'<div class="studio-header" style="margin-bottom:0;">'
            f'<div class="hdr-left">{svg_arc_emblem(36)}'
            f'<div>'
            f'<div class="studio-title">TERRAGENESIS // <span>SOLAR PRISM COMMAND STUDIO</span></div>'
            f'<div class="studio-sub">Edge Telemetry • Grad-CAM Vision • Random Forest Fusion • Local Agronomist AI</div>'
            f'</div></div>'
            f'<div class="hdr-right">'
            f'<div class="badge-pill b-coral">👤 {op_name}</div>'
            f'<div class="badge-pill b-violet">NET: {html.escape(rover_mode)} · {html.escape(updated_at)}</div>'
            f'<div class="badge-pill b-gold"><div class="gold-beacon"></div>{link_label}</div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with top_home:
        st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)
        if st.button("🏠 Overview", key="dash_home_btn"):
            st.session_state["active_page"] = "landing"
            st.rerun()
    with top_logout:
        st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)
        if st.button("🚪 Logout", key="dash_logout_btn"):
            st.session_state["authenticated"] = False
            st.session_state["active_page"] = "login"
            st.rerun()

    st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)

    # =========================================================================
    # [ 00 ] MISSION CONTROL, DIRECT ROVER IP LINK & SAFETY BAR
    # =========================================================================
    sec_header("00", "MISSION CONTROL & DIRECT ROVER LINK BAR", "AUTO-DISCOVERY • MANUAL IP LOCK • AUTO-PATROL • E-STOP")
    m1, m2, m3, m4, m5, m6 = st.columns([1.45, 1.65, 1.05, 0.70, 1.05, 0.90])
    with m1:
        if robot_connected:
            st.markdown(f'<div class="status-banner sb-mint">🟢 Linked ({html.escape(active_endpoint)})</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="status-banner sb-gold">🟡 Standby (Same Hotspot?)</div>', unsafe_allow_html=True)
    with m2:
        if disease_alert:
            st.markdown('<div class="status-banner sb-flare">🚨 Severe Leaf Infection!</div>', unsafe_allow_html=True)
        elif obstacle:
            st.markdown(f'<div class="status-banner sb-flare">🛑 Obstacle ({dist:.0f} cm)</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="status-banner sb-violet">🧭 {html.escape(auto_stage)} · {html.escape(active_cmd.upper())}</div>', unsafe_allow_html=True)
    with m3:
        manual_ip = st.text_input("Rover IP", placeholder="Rover IP (10.38.191.x)", label_visibility="collapsed")
    with m4:
        if st.button("🔗 Link", key="btn_link_ip"):
            if manual_ip.strip():
                ok, info = link_rover_ip_manual(manual_ip.strip())
                if ok:
                    st.toast(f"Connected to Rover at {manual_ip.strip()}!", icon="🟢")
                    st.rerun()
                else:
                    st.toast(f"Unreachable: {info.get('message', 'Check hotspot')}", icon="⚠️")
    with m5:
        if autonomous_mode:
            if st.button("⏸️ Pause Auto", key="btn_auto_off"):
                set_autonomous_mode(False)
                st.rerun()
        else:
            if st.button("🤖 Auto-Patrol", key="btn_auto_on"):
                set_autonomous_mode(True)
                st.rerun()
    with m6:
        if st.button("🛑 E-STOP", key="estop_top"):
            set_autonomous_mode(False)
            send_move_command("stop", 0)
            st.rerun()

    # =========================================================================
    # [ 01 ] 4-CHANNEL EDGE TELEMETRY MATRIX
    # =========================================================================
    sec_header("01", "LIVE EDGE TELEMETRY MATRIX", "ESP32 DEVKIT SENSOR BUS • REAL-TIME SIGNALS")
    c1, c2, c3, c4 = st.columns(4)

    if soil < 30:
        soil_badge, soil_bg, soil_fg, soil_hint = "Dry · Needs Water", "rgba(255,183,3,0.20)", "#ffd166", "Below 35% root target"
    elif soil <= 75:
        soil_badge, soil_bg, soil_fg, soil_hint = "Optimal Moisture", "rgba(16,185,129,0.20)", "#6ee7b7", "Ideal 35%–70% crop zone"
    else:
        soil_badge, soil_bg, soil_fg, soil_hint = "Very Wet", "rgba(139,92,246,0.22)", "#ddd6fe", "Above 75% — pause water"
    ring1, wave1 = svg_gauge_and_wave(soil, "#ff5a36", f"{soil}%", "M0,12 Q25,4 55,11 T110,9 T165,12 T220,8")
    with c1:
        st.markdown(
            f'<div class="sensor-tile" style="--tile-accent:#ff5a36;">'
            f'<div class="tile-row"><div class="tile-info">'
            f'<div class="tile-pin">CH-01 • PIN D34 ADC</div>'
            f'<div class="tile-lbl">💧 Soil Moisture</div>'
            f'<div class="tile-num">{soil}%</div>'
            f'<span class="tile-chip" style="background:{soil_bg};color:{soil_fg};">{soil_badge}</span>'
            f'<div class="tile-hint">{soil_hint}</div>'
            f'</div>{ring1}</div>{wave1}</div>',
            unsafe_allow_html=True,
        )

    if temp > 36:
        temp_badge, temp_bg, temp_fg, temp_hint = "High Heat Stress", "rgba(236,72,153,0.22)", "#fbcfe8", "Above 36°C leaf wilt risk"
    elif temp >= 15:
        temp_badge, temp_bg, temp_fg, temp_hint = "Ideal Temperature", "rgba(16,185,129,0.20)", "#6ee7b7", "Optimal 15°C–35°C climate"
    else:
        temp_badge, temp_bg, temp_fg, temp_hint = "Cool Weather", "rgba(139,92,246,0.22)", "#ddd6fe", "Below 15°C slow growth"
    temp_pct = min(100.0, max(4.0, (temp / 50.0) * 100.0))
    ring2, wave2 = svg_gauge_and_wave(temp_pct, "#ffb703", f"{temp:.0f}°", "M0,10 Q30,15 60,8 T120,12 T180,6 T220,11")
    with c2:
        st.markdown(
            f'<div class="sensor-tile" style="--tile-accent:#ffb703;">'
            f'<div class="tile-row"><div class="tile-info">'
            f'<div class="tile-pin">CH-02 • PIN D4 DHT11</div>'
            f'<div class="tile-lbl">🌡️ Air Temperature</div>'
            f'<div class="tile-num">{temp:.1f}°C</div>'
            f'<span class="tile-chip" style="background:{temp_bg};color:{temp_fg};">{temp_badge}</span>'
            f'<div class="tile-hint">{temp_hint}</div>'
            f'</div>{ring2}</div>{wave2}</div>',
            unsafe_allow_html=True,
        )

    if hum > 78:
        hum_badge, hum_bg, hum_fg, hum_hint = "High Fungal Risk", "rgba(236,72,153,0.22)", "#fbcfe8", "Above 78% RH spore risk"
    elif hum < 35:
        hum_badge, hum_bg, hum_fg, hum_hint = "Dry Air Stress", "rgba(255,183,3,0.20)", "#ffd166", "Below 35% RH dry air"
    else:
        hum_badge, hum_bg, hum_fg, hum_hint = "Balanced Humidity", "rgba(139,92,246,0.22)", "#ddd6fe", "Healthy 35%–78% RH"
    ring3, wave3 = svg_gauge_and_wave(hum, "#8b5cf6", f"{hum:.0f}%", "M0,9 Q28,3 56,13 T112,7 T168,13 T220,8")
    with c3:
        st.markdown(
            f'<div class="sensor-tile" style="--tile-accent:#8b5cf6;">'
            f'<div class="tile-row"><div class="tile-info">'
            f'<div class="tile-pin">CH-03 • PIN D4 DHT11</div>'
            f'<div class="tile-lbl">🌫️ Air Humidity</div>'
            f'<div class="tile-num">{hum:.1f}%</div>'
            f'<span class="tile-chip" style="background:{hum_bg};color:{hum_fg};">{hum_badge}</span>'
            f'<div class="tile-hint">{hum_hint}</div>'
            f'</div>{ring3}</div>{wave3}</div>',
            unsafe_allow_html=True,
        )

    dist_disp = "Clear (>2m)" if dist >= 900 else f"{dist:.1f} cm"
    obs_badge = "Obstacle Near!" if obstacle else "Path Clear"
    obs_bg = "rgba(236,72,153,0.24)" if obstacle else "rgba(16,185,129,0.20)"
    obs_fg = "#fbcfe8" if obstacle else "#6ee7b7"
    obs_hint = "Edge stop & 3-beep alert" if obstacle else "Failsafe active at 25 cm"
    dist_pct = 100.0 if dist >= 900 else min(100.0, max(6.0, (min(dist, 200.0) / 200.0) * 100.0))
    dist_col = "#ec4899" if obstacle else "#10b981"
    dist_short = ">2m" if dist >= 900 else f"{dist:.0f}cm"
    ring4, wave4 = svg_gauge_and_wave(dist_pct, dist_col, dist_short, "M0,13 L35,13 L45,4 L55,15 L65,9 L115,9 L125,4 L135,14 L145,10 L220,10")
    with c4:
        st.markdown(
            f'<div class="sensor-tile" style="--tile-accent:{dist_col};">'
            f'<div class="tile-row"><div class="tile-info">'
            f'<div class="tile-pin">CH-04 • PINS D18/D19</div>'
            f'<div class="tile-lbl">📡 Front Sonar</div>'
            f'<div class="tile-num">{dist_disp}</div>'
            f'<span class="tile-chip" style="background:{obs_bg};color:{obs_fg};">{obs_badge}</span>'
            f'<div class="tile-hint">{obs_hint}</div>'
            f'</div>{ring4}</div>{wave4}</div>',
            unsafe_allow_html=True,
        )

    # =========================================================================
    # SYSTEMATIC 3-COLUMN WORKSPACE:
    # [02] ROVER DRIVE (LEFT) | [03] ARC-HELIX FUSION (CENTER) | [04] DIAGNOSIS REPORT (RIGHT)
    # =========================================================================
    col_drive, col_dna, col_report = st.columns([0.92, 0.78, 1.55], gap="medium")

    with col_drive:
        sec_header("02", "ROVER KINEMATICS & DRIVE", "ACTUATORS + D-PAD")

        arm_txt = f"Dipped ({soil_servo_deg}°)" if soil_servo_deg >= 60 else f"Raised ({soil_servo_deg}°)"
        radar_txt = "Left" if radar_servo_deg > 110 else ("Right" if radar_servo_deg < 70 else "Center")
        cam_txt = "Capturing..." if cam_trigger_pending else ("Station Ready" if auto_station_ready else "Armed")
        buzz_txt = "Alerting" if (obstacle or disease_alert) else "Silent"

        twin_svg = build_rover_twin_svg(active_cmd, active_speed, radar_servo_deg, soil_servo_deg, obstacle, autonomous_mode)
        st.markdown(
            f'<div class="bento-card">'
            f'{twin_svg}'
            f'<div class="mini-grid">'
            f'<div class="mini-stat"><span class="ms-k">Radar (D25)</span><span class="ms-v">{radar_servo_deg}° · {radar_txt}</span></div>'
            f'<div class="mini-stat"><span class="ms-k">Probe (D13)</span><span class="ms-v">{arm_txt}</span></div>'
            f'<div class="mini-stat"><span class="ms-k">ESP32-CAM</span><span class="ms-v">{cam_txt}</span></div>'
            f'<div class="mini-stat"><span class="ms-k">Buzzer (D5)</span><span class="ms-v">{buzz_txt}</span></div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        safe_speed = min(255, max(150, active_speed))
        speed_val = st.slider("Motor Torque (PWM 150–255)", 150, 255, safe_speed, 5)

        r1a, r1b, r1c = st.columns(3)
        with r1b:
            if st.button("▲ FWD", key="btn_fwd"):
                send_move_command("forward", speed_val)
                st.rerun()
        r2a, r2b, r2c = st.columns(3)
        with r2a:
            if st.button("◀ LEFT", key="btn_left"):
                send_move_command("left", speed_val)
                st.rerun()
        with r2b:
            if st.button("■ STOP", key="btn_stop"):
                send_move_command("stop", speed_val)
                st.rerun()
        with r2c:
            if st.button("▶ RIGHT", key="btn_right"):
                send_move_command("right", speed_val)
                st.rerun()
        r3a, r3b, r3c = st.columns(3)
        with r3b:
            if st.button("▼ BACK", key="btn_back"):
                send_move_command("backward", speed_val)
                st.rerun()

        vc1, vc2 = st.columns([2.7, 1.2])
        with vc1:
            voice_cmd = st.text_input("Voice / Text Command", placeholder="forward, left, auto, scan, stop", label_visibility="collapsed")
        with vc2:
            if st.button("▶ Run", key="btn_voice"):
                if voice_cmd:
                    st.toast(parse_voice_or_text_command(voice_cmd, speed_val), icon="🔥")
                    time.sleep(0.2)
                    st.rerun()

    with col_dna:
        sec_header("03", "ARC-HELIX FUSION CORE", "VISION + SENSOR SYNTHESIS")

        has_pred = isinstance(prediction, dict) and bool(prediction)
        pred_sick = bool(prediction.get("is_diseased")) if has_pred else False
        dna_svg = build_arc_helix_core_svg(has_pred, pred_sick, soil, temp, hum)

        st.markdown(
            f'<div class="reactor-card">'
            f'{dna_svg}'
            f'<div class="reactor-legend">'
            f'<span style="color:#ff8a65;">● STRAND A: CV VISION</span>'
            f'<span style="color:#ffd166;">● STRAND B: SENSORS</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        cb1, cb2 = st.columns([1.25, 1])
        with cb1:
            if st.button("📸 Capture Cam", key="btn_cam"):
                trigger_esp32_cam()
                st.toast("ESP32-CAM triggered! Turn Live Sync ON to auto-refresh.", icon="📸")
        with cb2:
            auto_refresh = st.toggle("🔄 Live Sync", value=False)

        safe_demo_soil = min(95, max(5, soil))
        safe_demo_temp = min(42.0, max(12.0, float(temp)))
        safe_demo_hum = min(98.0, max(25.0, float(hum)))

        with st.expander("🎛️ Demo Sensor Overrides", expanded=not robot_connected):
            demo_soil = st.slider("Soil Moisture %", 5, 95, safe_demo_soil)
            demo_temp = st.slider("Air Temp (°C)", 12.0, 42.0, safe_demo_temp, 0.5)
            demo_hum = st.slider("Air Humidity %", 25.0, 98.0, safe_demo_hum, 1.0)

        uploaded_leaf = st.file_uploader("Upload Leaf Photo (JPG / PNG)", type=["jpg", "jpeg", "png"], label_visibility="collapsed")
        if uploaded_leaf is not None:
            if st.button("🔥 Run 3-Stage AI Diagnosis", key="btn_scan"):
                with st.spinner("Fusing Vision Strand + Telemetry Strand..."):
                    try:
                        mime = uploaded_leaf.type or "image/jpeg"
                        files = {"file": (uploaded_leaf.name, uploaded_leaf.getvalue(), mime)}
                        form_data = {
                            "soil": str(demo_soil),
                            "temp": str(demo_temp),
                            "humidity": str(demo_hum),
                            "source": "Manual Upload",
                        }
                        res = requests.post(f"{BACKEND_URL}/api/predict", files=files, data=form_data, timeout=120)
                        if res.status_code == 200:
                            st.session_state["scan_notice"] = "Complete Solar Prism Diagnosis Ready!"
                            st.rerun()
                        else:
                            st.error(f"Backend error ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Inference error: {e}")

    with col_report:
        sec_header("04", "PLANT PATHOLOGY & TREATMENT INTELLIGENCE", "COMPLETE END-TO-END DIAGNOSTIC REPORT")

        if has_pred:
            disease = html.escape(str(prediction.get("disease", "Analysis Complete")))
            status_txt = html.escape(str(prediction.get("status", "Screened")))
            conf = html.escape(str(prediction.get("confidence", "N/A")))
            conf_num = float(prediction.get("confidence_num", 0.0))
            sev = html.escape(str(prediction.get("severity", "Moderate")))
            action_note = html.escape(str(prediction.get("action", "CONTINUE_AUTO_PATROL")))
            arch_txt = html.escape(str(prediction.get("architecture", "3-Stage Local AI Brain")))
            llm_eng = html.escape(str(prediction.get("llm_engine", "Local AI")))
            src_lbl = html.escape(str(prediction.get("source", "Image Scan")))
            scan_ts = str(prediction.get("timestamp", updated_at))
            cache_tag = str(prediction.get("scan_id") or scan_ts)

            soil_used = prediction.get("soil_used", soil)
            temp_used = prediction.get("temp_used", temp)
            humid_used = prediction.get("humid_used", hum)

            h_pct = float(prediction.get("healthy_area_pct", 0.0))
            c_pct = float(prediction.get("chlorotic_area_pct", 0.0))
            d_pct = float(prediction.get("diseased_area_pct", 0.0))
            raw_surface_method = str(prediction.get("surface_method", "CV Analysis"))
            surf_method = html.escape(raw_surface_method)

            symptoms_html = html.escape(str(prediction.get("symptoms", ""))).replace("\n", "<br>")
            remedy_html = html.escape(str(prediction.get("treatment", ""))).replace("\n", "<br>")
            probs = prediction.get("class_probabilities") or {}
            env_risk = prediction.get("env_risk") or {}

            is_sick = bool(prediction.get("is_diseased"))
            card_border = "rgba(236, 72, 153, 0.62)" if is_sick else "rgba(16, 185, 129, 0.58)"
            badge_bg = "rgba(236, 72, 153, 0.22)" if is_sick else "rgba(16, 185, 129, 0.20)"
            badge_fg = "#fbcfe8" if is_sick else "#6ee7b7"

            orig_url = safe_upload_url(camera_state.get("latest_image") or prediction.get("latest_image"), cache_tag)
            heat_url = safe_upload_url(prediction.get("heatmap_image") or camera_state.get("latest_heatmap"), cache_tag)

            st.markdown(
                f'<div class="report-top" style="border:1px solid {card_border};">'
                f'<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">'
                f'<div>'
                f'<div class="report-disease">🌿 {disease}</div>'
                f'<div class="chip-list">'
                f'<span class="meta-pill">⚡ {arch_txt}</span>'
                f'<span class="meta-pill">📷 {src_lbl}</span>'
                f'<span class="meta-pill">🧠 {llm_eng}</span>'
                f'<span class="meta-pill">🕒 {html.escape(scan_ts)}</span>'
                f'</div>'
                f'</div>'
                f'<span style="background:{badge_bg};border:1px solid {card_border};color:{badge_fg};'
                f'padding:5px 13px;border-radius:999px;font-size:11.5px;font-weight:800;">{status_txt}</span>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            img_col, kpi_col = st.columns([1.06, 1.0], gap="small")
            with img_col:
                ic1, ic2 = st.columns(2, gap="small")
                with ic1:
                    if orig_url:
                        st.image(orig_url, caption="1. Captured / Uploaded Leaf", use_container_width=True)
                with ic2:
                    if heat_url:
                        st.image(heat_url, caption="2. Grad-CAM Lesion Attention", use_container_width=True)

                tissue_note = (
                    "High lesion area — prune affected foliage promptly."
                    if d_pct >= 25
                    else ("Moderate yellowing stress — verify water & nutrients." if c_pct >= 25 else "Healthy green chlorophyll dominates leaf surface.")
                )
                st.markdown(
                    f'<div class="meter-box">'
                    f'<div class="meter-title">Leaf Surface Tissue Breakdown <span style="color:#a5b4fc;font-weight:500;">({surf_method})</span></div>'
                    f'<div class="meter-row">'
                    f'<span style="color:#6ee7b7;font-weight:700;">● Healthy {h_pct:.1f}%</span>'
                    f'<span style="color:#ffd166;font-weight:700;">● Stress {c_pct:.1f}%</span>'
                    f'<span style="color:#fbcfe8;font-weight:700;">● Lesion {d_pct:.1f}%</span>'
                    f'</div>'
                    f'<div class="meter-track" style="height:9px;display:flex;">'
                    f'<div style="width:{min(100,max(0,h_pct))}%;background:#10b981;height:100%;"></div>'
                    f'<div style="width:{min(100,max(0,c_pct))}%;background:#ffb703;height:100%;"></div>'
                    f'<div style="width:{min(100,max(0,d_pct))}%;background:#ec4899;height:100%;"></div>'
                    f'</div>'
                    f'<div style="font-size:11px;color:#cbd5e1;margin-top:5px;">{tissue_note}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            with kpi_col:
                conf_note = "High model certainty" if conf_num >= 85 else ("Moderate certainty" if conf_num >= 60 else "Capture closer image")
                sev_color = "#fbcfe8" if any(k in sev.lower() for k in ("severe", "high", "critical")) else ("#ffd166" if "mod" in sev.lower() else "#6ee7b7")
                sev_note = "Immediate isolation advised" if any(k in sev.lower() for k in ("severe", "high", "critical")) else ("Inspect within 24–48h" if "mod" in sev.lower() else "Routine patrol")
                act_note = "Rover paused + buzzer alert" if ("PAUSE" in action_note or "ALERT" in action_note) else "Continue row patrol"

                st.markdown(
                    f'<div class="kpi-grid">'
                    f'<div class="kpi-item"><div class="kpi-k">RF Confidence</div><div class="kpi-v" style="color:#ff8a65;">{conf}</div><div class="kpi-s">{conf_note}</div></div>'
                    f'<div class="kpi-item"><div class="kpi-k">Pathology Severity</div><div class="kpi-v" style="color:{sev_color};">{sev}</div><div class="kpi-s">{sev_note}</div></div>'
                    f'<div class="kpi-item"><div class="kpi-k">Rover Response</div><div class="kpi-v" style="color:#ffd166;font-size:12px;">{action_note}</div><div class="kpi-s">{act_note}</div></div>'
                    f'<div class="kpi-item"><div class="kpi-k">Fused Micro-Climate</div><div class="kpi-v" style="font-size:13px;color:#c4b5fd;">{soil_used}% · {temp_used}°C · {humid_used}%</div><div class="kpi-s">Soil · Temp · Humidity</div></div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                if isinstance(probs, dict) and probs:
                    bars_html = ""
                    for pk, pv in probs.items():
                        pv_f = min(100.0, max(0.0, float(pv)))
                        plbl = html.escape(pk.replace("_", " ").title())
                        bcol = "linear-gradient(90deg,#ec4899,#ff5a36,#ec4899)" if ("fung" in pk.lower() or "blight" in pk.lower()) else ("linear-gradient(90deg,#ffb703,#ff8a65,#ffb703)" if "stress" in pk.lower() else "linear-gradient(90deg,#10b981,#34d399,#10b981)")
                        bars_html += (
                            f'<div style="margin-bottom:6px;">'
                            f'<div class="meter-row"><span>{plbl}</span><b>{pv_f:.1f}%</b></div>'
                            f'<div class="meter-track"><div class="meter-bar" style="width:{pv_f}%;background:{bcol};"></div></div>'
                            f'</div>'
                        )
                    st.markdown(f'<div class="meter-box"><div class="meter-title">Random Forest Class Probabilities</div>{bars_html}</div>', unsafe_allow_html=True)
                elif isinstance(env_risk, dict) and env_risk:
                    bars_html = ""
                    for key, title, grad_mid in (
                        ("soil", "Root Moisture Stress", "linear-gradient(90deg,#ff5a36,#ff8a65,#ff5a36)"),
                        ("humidity", "Fungal Spore Humidity Risk", "linear-gradient(90deg,#8b5cf6,#ec4899,#8b5cf6)"),
                        ("temperature", "Thermal Canopy Stress", "linear-gradient(90deg,#ffb703,#ffd166,#ffb703)"),
                    ):
                        info = env_risk.get(key, {})
                        pct = min(100, max(0, int(info.get("pct", 0))))
                        lbl = html.escape(str(info.get("label", "")))
                        bcol = "linear-gradient(90deg,#ec4899,#ff5a36,#ec4899)" if pct >= 75 else (grad_mid if pct >= 45 else "linear-gradient(90deg,#10b981,#34d399,#10b981)")
                        bars_html += (
                            f'<div style="margin-bottom:6px;">'
                            f'<div class="meter-row"><span>{title} · {lbl}</span><b>{pct}%</b></div>'
                            f'<div class="meter-track"><div class="meter-bar" style="width:{pct}%;background:{bcol};"></div></div>'
                            f'</div>'
                        )
                    st.markdown(f'<div class="meter-box"><div class="meter-title">Sensor-Fusion Environmental Risk Drivers</div>{bars_html}</div>', unsafe_allow_html=True)

            preventive_html = build_preventive_plan(is_sick, sev, int(soil_used), float(temp_used), float(humid_used), autonomous_mode)
            p1, p2, p3 = st.columns(3, gap="small")
            with p1:
                st.markdown(
                    f'<div class="guide-card" style="border-top:3px solid #ff5a36;">'
                    f'<div class="guide-head" style="color:#ff8a65;">🔬 Visual & Sensor Findings</div>'
                    f'{symptoms_html}'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            with p2:
                st.markdown(
                    f'<div class="guide-card" style="border-top:3px solid #10b981;">'
                    f'<div class="guide-head" style="color:#6ee7b7;">💊 Step-by-Step Treatment</div>'
                    f'{remedy_html}'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            with p3:
                st.markdown(
                    f'<div class="guide-card" style="border-top:3px solid #ffb703;">'
                    f'<div class="guide-head" style="color:#ffd166;">🛡️ Irrigation & Patrol Plan</div>'
                    f'{preventive_html}'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            with st.expander("🔍 Technical Metadata & Raw Fusion Inspector", expanded=False):
                st.json({
                    "rover_ip": active_endpoint,
                    "rover_network_mode": rover_mode,
                    "rover_firmware_stage": auto_stage,
                    "radar_servo_deg": radar_servo_deg,
                    "soil_servo_deg": soil_servo_deg,
                    "image_source": prediction.get("source"),
                    "fused_soil_pct": soil_used,
                    "fused_temp_c": temp_used,
                    "fused_humidity_pct": humid_used,
                    "surface_segmentation": raw_surface_method,
                    "llm_engine": prediction.get("llm_engine"),
                    "extra_fields_from_ai_brain": prediction.get("extra_fields") or {},
                })
        else:
            st.markdown(
                '<div class="empty-prism">'
                '<div style="font-size:44px;margin-bottom:10px;">🔥</div>'
                '<div style="font-size:17.5px;font-weight:800;color:#ffffff;margin-bottom:6px;">Solar Prism Pathology Center Ready</div>'
                '<div style="font-size:13px;color:#cbd5e1;max-width:500px;margin:0 auto;line-height:1.55;">'
                'Upload a leaf image or click <b>Capture Cam</b> in Module 03.<br>'
                'Side-by-side Grad-CAM lesion attention, leaf tissue ratios, risk drivers, and a 3-column agronomist protocol will appear right here.'
                '</div>'
                '</div>',
                unsafe_allow_html=True,
            )

    # =========================================================================
    # [ 05 ] SESSION SCAN LOG & CSV REPORT
    # =========================================================================
    sec_header("05", "SESSION SCAN LOG & EXPORTABLE FARM REPORT", "AUDIT HISTORY • CSV DOWNLOAD")

    if scan_history:
        df = pd.DataFrame(scan_history)
        preferred_cols = [
            "Timestamp", "Source", "Disease", "Severity", "Confidence",
            "Healthy %", "Stress %", "Diseased %", "Soil %", "Temp (°C)",
            "Humidity %", "Status", "Action",
        ]
        ordered = [c for c in preferred_cols if c in df.columns] + [c for c in df.columns if c not in preferred_cols]
        df = df[ordered]
        st.dataframe(df, use_container_width=True, hide_index=True)

        dl1, dl2, dl3 = st.columns([1.25, 1.0, 2.75])
        with dl1:
            st.download_button(
                label="📥 Download Farm Report (CSV)",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="TERRAGENESIS_SolarPrism_Report.csv",
                mime="text/csv",
            )
        with dl2:
            if st.button("🗑️ Clear Log", key="btn_clear_hist"):
                clear_scan_history()
                st.rerun()
        with dl3:
            st.markdown(
                f'<div style="color:#cbd5e1;font-size:13px;padding-top:9px;">Total plants analyzed in session: <b style="color:#ffd166;">{len(scan_history)}</b></div>',
                unsafe_allow_html=True,
            )
    else:
        st.markdown('<div style="color:#cbd5e1;font-size:13px;">No scans recorded yet. Upload a leaf photo or capture from ESP32-CAM above to build your farm report.</div>', unsafe_allow_html=True)

    if auto_refresh:
        time.sleep(1.5)
        st.rerun()


# =========================================================================
# PAGE ROUTER
# =========================================================================
page = st.session_state.get("active_page", "landing")
if page == "dashboard" and st.session_state.get("authenticated", False):
    render_dashboard_page()
elif page == "login":
    render_login_page()
else:
    render_landing_page()