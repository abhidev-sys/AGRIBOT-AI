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
    page_title="TERRAGENESIS AI — Spatial Bio-Rover Studio",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================================
# LUMINOUS SPATIAL BIO-STUDIO — SMOOTH ANIMATED FRONTEND & TYPOGRAPHY
# Fonts: Plus Jakarta Sans (Ultra-clear UI) + JetBrains Mono (Tabular Telemetry)
# Palette: Midnight Slate (#080c14) + Teal (#14b8a6) + Azure (#38bdf8)
#          + Mint (#10b981) + Amber (#f59e0b) + Coral (#f43f5e)
# =========================================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap');

:root {
--bg-base: #080c14;
--glass-bg: rgba(15, 23, 42, 0.72);
--glass-elevated: rgba(20, 30, 52, 0.84);
--glass-border: rgba(255, 255, 255, 0.10);
--glass-highlight: rgba(56, 189, 248, 0.35);
--teal: #14b8a6;
--mint: #10b981;
--azure: #38bdf8;
--indigo: #818cf8;
--amber: #f59e0b;
--coral: #f43f5e;
--text-primary: #f8fafc;
--text-secondary: #cbd5e1;
--text-muted: #94a3b8;
}

.stApp {
background-color: var(--bg-base);
background-image:
radial-gradient(ellipse 65% 45% at 10% 8%, rgba(20, 184, 166, 0.16) 0%, transparent 60%),
radial-gradient(ellipse 55% 45% at 90% 12%, rgba(56, 189, 248, 0.15) 0%, transparent 60%),
radial-gradient(ellipse 60% 50% at 50% 95%, rgba(129, 140, 248, 0.12) 0%, transparent 60%);
color: var(--text-primary);
font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container {
padding-top: 0.8rem !important;
padding-bottom: 2rem !important;
max-width: 1560px;
}

@keyframes smoothRise {
0% { opacity: 0; transform: translateY(12px); }
100% { opacity: 1; transform: translateY(0); }
}
@keyframes softPulse {
0%, 100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.65); }
50% { transform: scale(1.15); box-shadow: 0 0 0 8px rgba(16, 185, 129, 0); }
}
@keyframes flowPacket {
0% { background-position: 0% 50%; }
100% { background-position: 200% 50%; }
}
@keyframes alertBreathe {
0%, 100% { box-shadow: 0 0 0 0 rgba(244, 63, 94, 0.25); }
50% { box-shadow: 0 0 22px 2px rgba(244, 63, 94, 0.45); }
}
@keyframes sonarPing {
0% { opacity: 0.7; transform: scale(0.85); }
100% { opacity: 0; transform: scale(1.4); }
}
@keyframes treadFwd {
0% { stroke-dashoffset: 16; }
100% { stroke-dashoffset: 0; }
}
@keyframes treadRev {
0% { stroke-dashoffset: 0; }
100% { stroke-dashoffset: 16; }
}

.wheel-fwd { stroke-dasharray: 4 4; animation: treadFwd 0.45s linear infinite; }
.wheel-rev { stroke-dasharray: 4 4; animation: treadRev 0.45s linear infinite; }
.sonar-ring { transform-origin: 160px 42px; animation: sonarPing 2s cubic-bezier(0.22, 1, 0.36, 1) infinite; }

/* --- Top Spatial Hero Bar --- */
.hero-shell {
background: linear-gradient(135deg, rgba(15, 23, 42, 0.88), rgba(17, 28, 48, 0.85));
border: 1px solid rgba(255, 255, 255, 0.12);
border-top: 1px solid rgba(255, 255, 255, 0.22);
border-radius: 20px;
padding: 14px 24px;
margin-bottom: 12px;
backdrop-filter: blur(20px);
display: flex;
justify-content: space-between;
align-items: center;
gap: 14px;
flex-wrap: wrap;
box-shadow: 0 14px 36px rgba(0, 0, 0, 0.38);
animation: smoothRise 0.5s cubic-bezier(0.22, 1, 0.36, 1);
}
.brand-title {
font-size: 22px;
font-weight: 800;
letter-spacing: -0.4px;
color: #ffffff;
display: flex;
align-items: center;
gap: 10px;
}
.brand-accent {
background: linear-gradient(120deg, #2dd4bf, #38bdf8, #818cf8);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
}
.brand-sub {
font-size: 13px;
color: var(--text-muted);
font-weight: 500;
margin-top: 2px;
}
.pill-cluster { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.status-chip {
display: inline-flex;
align-items: center;
gap: 8px;
padding: 6px 14px;
border-radius: 999px;
font-size: 12px;
font-weight: 600;
}
.chip-live {
background: rgba(16, 185, 129, 0.14);
border: 1px solid rgba(52, 211, 153, 0.38);
color: #6ee7b7;
}
.chip-net {
background: rgba(56, 189, 248, 0.12);
border: 1px solid rgba(56, 189, 248, 0.32);
color: #bae6fd;
font-family: 'JetBrains Mono', monospace;
font-size: 11.5px;
}
.pulse-dot {
width: 8px;
height: 8px;
border-radius: 50%;
background: #10b981;
animation: softPulse 2s infinite;
}

/* --- End-to-End 4-Stage Pipeline Flow Strip --- */
.pipeline-strip {
background: var(--glass-bg);
border: 1px solid var(--glass-border);
border-radius: 16px;
padding: 10px 16px;
margin-bottom: 12px;
display: grid;
grid-template-columns: repeat(4, 1fr);
gap: 10px;
backdrop-filter: blur(16px);
animation: smoothRise 0.55s cubic-bezier(0.22, 1, 0.36, 1);
}
.pipe-node {
background: rgba(9, 14, 26, 0.72);
border: 1px solid rgba(255, 255, 255, 0.08);
border-radius: 12px;
padding: 8px 12px;
position: relative;
overflow: hidden;
}
.pipe-node::after {
content: "";
position: absolute;
bottom: 0;
left: 0;
right: 0;
height: 2px;
background: linear-gradient(90deg, transparent, #2dd4bf, #38bdf8, transparent);
background-size: 200% 100%;
animation: flowPacket 3.2s linear infinite;
}
.pipe-step {
font-size: 10.5px;
font-weight: 700;
text-transform: uppercase;
letter-spacing: 0.5px;
color: #38bdf8;
}
.pipe-name {
font-size: 13px;
font-weight: 700;
color: #f8fafc;
margin-top: 1px;
}
.pipe-detail {
font-size: 11.5px;
color: var(--text-muted);
margin-top: 1px;
}

/* --- Action Status Pills --- */
.banner-pill {
border-radius: 14px;
padding: 9px 14px;
font-size: 13px;
font-weight: 700;
display: flex;
align-items: center;
justify-content: center;
gap: 8px;
height: 44px;
transition: all 0.25s cubic-bezier(0.22, 1, 0.36, 1);
}
.b-ok { background: rgba(16, 185, 129, 0.14); border: 1px solid rgba(52, 211, 153, 0.4); color: #6ee7b7; }
.b-warn { background: rgba(245, 158, 11, 0.14); border: 1px solid rgba(251, 191, 36, 0.4); color: #fde68a; }
.b-info { background: rgba(56, 189, 248, 0.14); border: 1px solid rgba(56, 189, 248, 0.38); color: #bae6fd; }
.b-alert { background: rgba(244, 63, 94, 0.18); border: 1px solid rgba(251, 113, 133, 0.65); color: #fecdd3; animation: alertBreathe 1.6s infinite; }

/* --- Informative Telemetry Cards --- */
.tel-card {
background: var(--glass-bg);
border: 1px solid var(--glass-border);
border-top: 1px solid rgba(255, 255, 255, 0.16);
border-radius: 18px;
padding: 13px 16px;
margin-top: 6px;
margin-bottom: 12px;
backdrop-filter: blur(18px);
display: flex;
align-items: center;
justify-content: space-between;
gap: 12px;
transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.28s ease, box-shadow 0.28s ease;
animation: smoothRise 0.6s cubic-bezier(0.22, 1, 0.36, 1);
}
.tel-card:hover {
transform: translateY(-4px);
border-color: var(--glass-highlight);
box-shadow: 0 14px 30px rgba(0, 0, 0, 0.35);
}
.tel-left { flex: 1; min-width: 0; }
.tel-top-row { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.tel-label { font-size: 13px; font-weight: 700; color: #e2e8f0; }
.tel-pin {
font-family: 'JetBrains Mono', monospace;
font-size: 10px;
color: var(--text-muted);
background: rgba(255, 255, 255, 0.06);
padding: 1px 6px;
border-radius: 6px;
}
.tel-number {
font-family: 'JetBrains Mono', monospace;
font-variant-numeric: tabular-nums;
font-size: 25px;
font-weight: 700;
color: #ffffff;
margin: 3px 0;
letter-spacing: -0.5px;
}
.tel-badge {
display: inline-block;
font-size: 11px;
font-weight: 700;
padding: 2px 9px;
border-radius: 999px;
}
.tel-hint {
font-size: 11.5px;
color: var(--text-muted);
margin-top: 5px;
line-height: 1.3;
}

/* --- Section Headers --- */
.sec-header {
display: flex;
justify-content: space-between;
align-items: baseline;
margin: 6px 0 10px 0;
padding-bottom: 6px;
border-bottom: 1px solid rgba(255, 255, 255, 0.10);
}
.sec-title {
font-size: 15.5px;
font-weight: 800;
color: #f8fafc;
letter-spacing: -0.2px;
}
.sec-hint {
font-size: 12px;
color: var(--text-muted);
font-weight: 500;
}

/* --- Rover Hardware Twin Card --- */
.rover-studio-card {
background: linear-gradient(160deg, rgba(15, 23, 42, 0.85), rgba(18, 28, 48, 0.82));
border: 1px solid var(--glass-border);
border-top: 1px solid rgba(255, 255, 255, 0.16);
border-radius: 18px;
padding: 14px;
margin-bottom: 12px;
backdrop-filter: blur(18px);
}
.hw-grid {
display: grid;
grid-template-columns: repeat(2, 1fr);
gap: 7px;
margin-top: 8px;
}
.hw-pill {
background: rgba(8, 12, 20, 0.72);
border: 1px solid rgba(255, 255, 255, 0.08);
border-radius: 10px;
padding: 7px 10px;
display: flex;
justify-content: space-between;
align-items: center;
font-size: 11.5px;
}
.hw-k { color: var(--text-muted); font-weight: 600; }
.hw-v { font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #38bdf8; }

/* --- Diagnosis Report Cards --- */
.report-hero {
background: linear-gradient(135deg, rgba(15, 23, 42, 0.88), rgba(20, 31, 54, 0.86));
border-radius: 18px;
padding: 16px 18px;
margin-bottom: 10px;
backdrop-filter: blur(18px);
animation: smoothRise 0.4s cubic-bezier(0.22, 1, 0.36, 1);
}
.report-title {
font-size: 20px;
font-weight: 800;
color: #ffffff;
letter-spacing: -0.3px;
line-height: 1.25;
}
.meta-chips { display: flex; gap: 7px; flex-wrap: wrap; margin-top: 8px; }
.meta-chip {
font-size: 11.5px;
font-weight: 600;
padding: 3px 10px;
border-radius: 999px;
background: rgba(255, 255, 255, 0.07);
border: 1px solid rgba(255, 255, 255, 0.12);
color: #e2e8f0;
}

.metric-grid {
display: grid;
grid-template-columns: repeat(2, 1fr);
gap: 8px;
margin-bottom: 10px;
}
.metric-box {
background: rgba(9, 14, 26, 0.78);
border: 1px solid rgba(255, 255, 255, 0.09);
border-radius: 13px;
padding: 10px 12px;
}
.metric-lbl { font-size: 11.5px; color: var(--text-muted); font-weight: 600; }
.metric-main {
font-family: 'JetBrains Mono', monospace;
font-size: 16px;
font-weight: 700;
color: #ffffff;
margin-top: 2px;
}
.metric-sub { font-size: 11px; color: var(--text-secondary); margin-top: 2px; }

.surface-card {
background: rgba(9, 14, 26, 0.78);
border: 1px solid rgba(255, 255, 255, 0.09);
border-radius: 13px;
padding: 11px 13px;
margin-bottom: 10px;
}
.surface-head { font-size: 12.5px; font-weight: 700; color: #f1f5f9; margin-bottom: 6px; }
.bar-labels { display: flex; justify-content: space-between; font-size: 11.5px; margin-bottom: 4px; color: #cbd5e1; }
.bar-track {
width: 100%;
height: 9px;
background: rgba(255, 255, 255, 0.08);
border-radius: 999px;
overflow: hidden;
}
.bar-anim {
height: 100%;
border-radius: 999px;
background-size: 200% 100%;
animation: flowPacket 3s linear infinite;
transition: width 0.5s cubic-bezier(0.22, 1, 0.36, 1);
}

/* --- 3-Column Agronomist Information Center --- */
.advice-card {
background: rgba(12, 19, 34, 0.85);
border: 1px solid rgba(255, 255, 255, 0.10);
border-radius: 14px;
padding: 13px 14px;
font-size: 13px;
line-height: 1.58;
color: #e2e8f0;
min-height: 175px;
transition: border-color 0.25s ease;
}
.advice-card:hover { border-color: rgba(56, 189, 248, 0.35); }
.advice-head {
font-size: 12.5px;
font-weight: 800;
margin-bottom: 7px;
display: flex;
align-items: center;
gap: 6px;
}

/* --- Clean Pill Buttons --- */
div.stButton > button {
width: 100%;
height: 42px;
font-family: 'Plus Jakarta Sans', sans-serif !important;
font-size: 13px !important;
font-weight: 700 !important;
color: #f8fafc !important;
background: rgba(20, 31, 54, 0.9) !important;
border: 1px solid rgba(56, 189, 248, 0.32) !important;
border-radius: 12px !important;
transition: all 0.22s cubic-bezier(0.22, 1, 0.36, 1) !important;
}
div.stButton > button:hover {
background: linear-gradient(135deg, #14b8a6, #0ea5e9) !important;
color: #041019 !important;
border-color: rgba(255, 255, 255, 0.6) !important;
transform: translateY(-2px);
box-shadow: 0 8px 20px rgba(20, 184, 166, 0.30) !important;
}
div.stButton > button:active { transform: scale(0.98); }

.empty-studio {
background: rgba(15, 23, 42, 0.62);
border: 1px dashed rgba(56, 189, 248, 0.35);
border-radius: 18px;
padding: 68px 28px;
text-align: center;
color: #cbd5e1;
margin-top: 6px;
}
</style>
""", unsafe_allow_html=True)

# =========================================================================
# BACKEND API HELPERS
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

def svg_radial_ring(pct: float, color_hex: str, center_txt: str) -> str:
    clamped = min(100.0, max(0.0, float(pct)))
    circ = 201.06
    offset = round(circ * (1.0 - clamped / 100.0), 1)
    return (
        f'<svg width="74" height="74" viewBox="0 0 80 80">'
        f'<circle cx="40" cy="40" r="32" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="6.5"/>'
        f'<circle cx="40" cy="40" r="32" fill="none" stroke="{color_hex}" stroke-width="6.5" '
        f'stroke-linecap="round" stroke-dasharray="{circ}" stroke-dashoffset="{offset}" '
        f'transform="rotate(-90 40 40)"/>'
        f'<text x="40" y="44" text-anchor="middle" fill="#f8fafc" font-family="JetBrains Mono, monospace" '
        f'font-size="12.5" font-weight="700">{html.escape(center_txt)}</text>'
        f'</svg>'
    )

def build_rover_twin_svg(cmd: str, speed: int, radar_deg: int, soil_deg: int, obstacle: bool, auto_mode: bool) -> str:
    c = cmd.lower().strip()
    fl_cls = fr_cls = rl_cls = rr_cls = ""
    fl_col = fr_col = rl_col = rr_col = "#475569"
    if c == "forward":
        fl_cls = fr_cls = rl_cls = rr_cls = "wheel-fwd"
        fl_col = fr_col = rl_col = rr_col = "#10b981"
    elif c == "backward":
        fl_cls = fr_cls = rl_cls = rr_cls = "wheel-rev"
        fl_col = fr_col = rl_col = rr_col = "#f59e0b"
    elif c == "left":
        fl_cls = rl_cls = "wheel-rev"
        fr_cls = rr_cls = "wheel-fwd"
        fl_col = rl_col = "#f59e0b"
        fr_col = rr_col = "#38bdf8"
    elif c == "right":
        fl_cls = rl_cls = "wheel-fwd"
        fr_cls = rr_cls = "wheel-rev"
        fl_col = rl_col = "#38bdf8"
        fr_col = rr_col = "#f59e0b"

    turret_rot = max(-75, min(75, 90 - int(radar_deg)))
    arm_rot = max(0, min(90, int(soil_deg) - 10))
    beam_col = "#f43f5e" if obstacle else ("#818cf8" if auto_mode else "#2dd4bf")
    probe_col = "#10b981" if soil_deg >= 60 else "#94a3b8"
    pwm_w = int((min(255, max(0, speed)) / 255.0) * 82)

    return (
        f'<svg width="100%" height="178" viewBox="0 0 320 180">'
        f'<defs>'
        f'<linearGradient id="bodyGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#132238"/><stop offset="100%" stop-color="#1b2a4a"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<circle class="sonar-ring" cx="160" cy="42" r="26" fill="none" stroke="{beam_col}" stroke-width="1.5"/>'
        f'<g transform="rotate({turret_rot} 160 42)">'
        f'<polygon points="160,42 128,4 192,4" fill="{beam_col}" fill-opacity="0.16"/>'
        f'<rect x="146" y="34" width="28" height="12" rx="4" fill="#0b1324" stroke="{beam_col}" stroke-width="1.6"/>'
        f'<circle cx="153" cy="34" r="2.8" fill="{beam_col}"/>'
        f'<circle cx="167" cy="34" r="2.8" fill="{beam_col}"/>'
        f'</g>'
        f'<rect x="92" y="52" width="16" height="32" rx="5" fill="#0f172a" stroke="{fl_col}" stroke-width="2.4" class="{fl_cls}"/>'
        f'<rect x="92" y="112" width="16" height="32" rx="5" fill="#0f172a" stroke="{rl_col}" stroke-width="2.4" class="{rl_cls}"/>'
        f'<rect x="212" y="52" width="16" height="32" rx="5" fill="#0f172a" stroke="{fr_col}" stroke-width="2.4" class="{fr_cls}"/>'
        f'<rect x="212" y="112" width="16" height="32" rx="5" fill="#0f172a" stroke="{rr_col}" stroke-width="2.4" class="{rr_cls}"/>'
        f'<rect x="112" y="44" width="96" height="106" rx="16" fill="url(#bodyGrad)" stroke="rgba(56,189,248,0.55)" stroke-width="1.6"/>'
        f'<rect x="121" y="55" width="78" height="84" rx="10" fill="rgba(8,12,20,0.65)" stroke="rgba(255,255,255,0.08)" stroke-width="1"/>'
        f'<text x="160" y="72" text-anchor="middle" fill="#f8fafc" font-family="Plus Jakarta Sans, sans-serif" font-size="10.5" font-weight="800">AGRIBOT ROVER</text>'
        f'<text x="160" y="86" text-anchor="middle" fill="#38bdf8" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700">STATE: {html.escape(c.upper())}</text>'
        f'<rect x="119" y="98" width="82" height="7" rx="3.5" fill="rgba(255,255,255,0.08)"/>'
        f'<rect x="119" y="98" width="{pwm_w}" height="7" rx="3.5" fill="#14b8a6"/>'
        f'<text x="160" y="118" text-anchor="middle" fill="#cbd5e1" font-family="JetBrains Mono, monospace" font-size="8">PWM: {speed} / 255</text>'
        f'<text x="160" y="131" text-anchor="middle" fill="#94a3b8" font-family="JetBrains Mono, monospace" font-size="8">RADAR D25: {radar_deg}°</text>'
        f'<g transform="rotate({arm_rot} 208 98)">'
        f'<rect x="208" y="94" width="42" height="8" rx="4" fill="#1e293b" stroke="{probe_col}" stroke-width="1.5"/>'
        f'<circle cx="250" cy="98" r="4.5" fill="{probe_col}"/>'
        f'</g>'
        f'<text x="272" y="166" text-anchor="middle" fill="{probe_col}" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700">ARM D13: {soil_deg}°</text>'
        f'<text x="48" y="166" text-anchor="middle" fill="#94a3b8" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700">4WD L298N</text>'
        f'</svg>'
    )

def build_preventive_plan(is_sick: bool, severity: str, soil: int, temp: float, humid: float, auto_mode: bool) -> str:
    sev_l = severity.lower()
    steps = []
    if is_sick and any(k in sev_l for k in ("severe", "high", "critical")):
        steps.append("1. <b>Rover Patrol:</b> Keep rover paused at this plant marker until infected leaves are pruned.")
    elif is_sick:
        steps.append("1. <b>Rover Patrol:</b> Flag this zone and continue patrolling remaining rows at steady speed.")
    else:
        steps.append("1. <b>Rover Patrol:</b> Crop looks healthy—safe to continue automated row patrol.")

    if soil < 32:
        steps.append(f"2. <b>Irrigation Advice:</b> Soil is dry ({soil}%). Irrigate gently at root level without wetting leaves.")
    elif soil > 75:
        steps.append(f"2. <b>Irrigation Advice:</b> Soil is very wet ({soil}%). Pause watering to prevent root & fungal rot.")
    else:
        steps.append(f"2. <b>Irrigation Advice:</b> Soil moisture ({soil}%) is in the healthy 35%–70% crop zone.")

    if humid > 75:
        steps.append(f"3. <b>Micro-Climate Watch:</b> High humidity ({humid:.0f}%) favors fungal spores—increase plant airflow.")
    elif temp > 35:
        steps.append(f"3. <b>Micro-Climate Watch:</b> High heat ({temp:.1f}°C)—schedule watering for early morning or dusk.")
    else:
        steps.append(f"3. <b>Follow-Up Scan:</b> Re-scan this leaf in 24–48 hours to verify stability.")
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
        return "Obstacle-Avoiding Auto-Patrol started."
    elif any(k in p for k in ["scan", "photo", "camera", "leaf"]):
        trigger_esp32_cam()
        return "ESP32-CAM leaf capture triggered."
    return "Try: 'forward', 'left', 'auto', 'scan leaf', or 'stop'."

# =========================================================================
# FETCH LIVE ROVER & AI STATE
# =========================================================================
if st.session_state.get("scan_notice"):
    st.toast(st.session_state.pop("scan_notice"), icon="✅")

backend_online, state = fetch_system_status()
if not backend_online or not state:
    st.markdown(
        '<div class="banner-pill b-alert" style="height:auto;padding:18px;">'
        '⚠️ Backend Offline — Start <code>python backend/app.py</code> in your VS Code terminal.'
        '</div>',
        unsafe_allow_html=True,
    )
    time.sleep(2)
    st.rerun()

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

# =========================================================================
# TOP SPATIAL HERO HEADER
# =========================================================================
conn_badge = f"Rover Connected • {html.escape(active_endpoint)}" if robot_connected else "Demo Standby • Searching Rover"
st.markdown(
    f'<div class="hero-shell">'
    f'<div>'
    f'<div class="brand-title">🌱 <span class="brand-accent">TERRAGENESIS AI</span> · Bio-Rover Command Studio</div>'
    f'<div class="brand-sub">Live ESP32 Rover Telemetry · Grad-CAM Lesion Vision · Random Forest Fusion · Local Agronomist AI</div>'
    f'</div>'
    f'<div class="pill-cluster">'
    f'<div class="status-chip chip-net">Network: {html.escape(rover_mode)} · Sync: {html.escape(updated_at)}</div>'
    f'<div class="status-chip chip-live"><div class="pulse-dot"></div>{conn_badge}</div>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True,
)

# =========================================================================
# END-TO-END 4-STAGE LIVE SYSTEM PIPELINE
# =========================================================================
stage1_info = f"Soil {soil}% · {temp:.1f}°C · {hum:.0f}% RH" if robot_connected else "Demo telemetry sliders active"
stage2_info = "ESP32-CAM capture queued..." if cam_trigger_pending else ("Image analyzed & mapped" if prediction else "Ready for leaf image")
stage3_info = f"{prediction.get('disease')} ({prediction.get('confidence')})" if prediction else "Awaiting vision + sensor vector"
stage4_info = prediction.get("action") if prediction else f"Rover: {auto_stage}"

st.markdown(
    f'<div class="pipeline-strip">'
    f'<div class="pipe-node"><div class="pipe-step">Stage 1 · Edge Telemetry</div><div class="pipe-name">ESP32 DevKit Sensors</div><div class="pipe-detail">{html.escape(stage1_info)}</div></div>'
    f'<div class="pipe-node"><div class="pipe-step">Stage 2 · Computer Vision</div><div class="pipe-name">Grad-CAM Lesion Map</div><div class="pipe-detail">{html.escape(stage2_info)}</div></div>'
    f'<div class="pipe-node"><div class="pipe-step">Stage 3 · Sensor Fusion</div><div class="pipe-name">Random Forest Classifier</div><div class="pipe-detail">{html.escape(str(stage3_info))}</div></div>'
    f'<div class="pipe-node"><div class="pipe-step">Stage 4 · Closed-Loop</div><div class="pipe-name">Agronomist & Rover Actuation</div><div class="pipe-detail">{html.escape(str(stage4_info))}</div></div>'
    f'</div>',
    unsafe_allow_html=True,
)

# =========================================================================
# QUICK ROVER CONTROL & ALERT BAR
# =========================================================================
s1, s2, s3, s4 = st.columns([1.75, 1.95, 1.25, 1.05])
with s1:
    if robot_connected:
        st.markdown(f'<div class="banner-pill b-ok">🟢 ESP32 DevKit Online ({html.escape(active_endpoint)})</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="banner-pill b-warn">🟡 Rover Offline — Using Demo Overrides</div>', unsafe_allow_html=True)
with s2:
    if disease_alert:
        st.markdown('<div class="banner-pill b-alert">🚨 Severe Leaf Infection Detected — Inspect Plant</div>', unsafe_allow_html=True)
    elif obstacle:
        st.markdown(f'<div class="banner-pill b-alert">🛑 Obstacle Ahead ({dist:.0f} cm) — Auto-Stopped</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="banner-pill b-info">🧭 {html.escape(auto_stage)} · Motor: {html.escape(active_cmd.upper())}</div>', unsafe_allow_html=True)
with s3:
    if autonomous_mode:
        if st.button("⏸️ Pause Auto-Patrol", key="btn_auto_off"):
            set_autonomous_mode(False)
            st.rerun()
    else:
        if st.button("🤖 Start Auto-Patrol", key="btn_auto_on"):
            set_autonomous_mode(True)
            st.rerun()
with s4:
    if st.button("🛑 STOP ROVER", key="estop_top"):
        set_autonomous_mode(False)
        send_move_command("stop", 0)
        st.rerun()

# =========================================================================
# 4 INFORMATIVE LIVE TELEMETRY GAUGE CARDS
# =========================================================================
g1, g2, g3, g4 = st.columns(4)

if soil < 30:
    soil_badge, soil_bg, soil_fg, soil_hint = "Dry · Needs Water", "rgba(245,158,11,0.18)", "#fde68a", "Below 35% ideal root moisture"
elif soil <= 75:
    soil_badge, soil_bg, soil_fg, soil_hint = "Optimal Moisture", "rgba(16,185,129,0.18)", "#6ee7b7", "Healthy 35%–70% crop range"
else:
    soil_badge, soil_bg, soil_fg, soil_hint = "Very Wet", "rgba(56,189,248,0.18)", "#bae6fd", "Above 75% — pause irrigation"

with g1:
    st.markdown(
        f'<div class="tel-card">'
        f'<div class="tel-left">'
        f'<div class="tel-top-row"><span class="tel-label">💧 Soil Moisture</span><span class="tel-pin">D34</span></div>'
        f'<div class="tel-number">{soil}%</div>'
        f'<span class="tel-badge" style="background:{soil_bg};color:{soil_fg};">{soil_badge}</span>'
        f'<div class="tel-hint">{soil_hint}</div>'
        f'</div>'
        f'{svg_radial_ring(soil, "#14b8a6", f"{soil}%")}'
        f'</div>',
        unsafe_allow_html=True,
    )

if temp > 36:
    temp_badge, temp_bg, temp_fg, temp_hint = "High Heat Stress", "rgba(244,63,94,0.20)", "#fecdd3", "Above 36°C increases leaf wilt"
elif temp >= 15:
    temp_badge, temp_bg, temp_fg, temp_hint = "Ideal Temperature", "rgba(16,185,129,0.18)", "#6ee7b7", "Comfortable 15°C–35°C growth zone"
else:
    temp_badge, temp_bg, temp_fg, temp_hint = "Cool Weather", "rgba(56,189,248,0.18)", "#bae6fd", "Below 15°C slows transpiration"

temp_pct = min(100.0, max(4.0, (temp / 50.0) * 100.0))
with g2:
    st.markdown(
        f'<div class="tel-card">'
        f'<div class="tel-left">'
        f'<div class="tel-top-row"><span class="tel-label">🌡️ Air Temperature</span><span class="tel-pin">D4 · DHT11</span></div>'
        f'<div class="tel-number">{temp:.1f}°C</div>'
        f'<span class="tel-badge" style="background:{temp_bg};color:{temp_fg};">{temp_badge}</span>'
        f'<div class="tel-hint">{temp_hint}</div>'
        f'</div>'
        f'{svg_radial_ring(temp_pct, "#f59e0b", f"{temp:.0f}°")}'
        f'</div>',
        unsafe_allow_html=True,
    )

if hum > 78:
    hum_badge, hum_bg, hum_fg, hum_hint = "High Fungal Risk", "rgba(244,63,94,0.20)", "#fecdd3", "Above 78% RH favors blight spores"
elif hum < 35:
    hum_badge, hum_bg, hum_fg, hum_hint = "Dry Air Stress", "rgba(245,158,11,0.18)", "#fde68a", "Below 35% RH dries leaf margins"
else:
    hum_badge, hum_bg, hum_fg, hum_hint = "Balanced Humidity", "rgba(129,140,248,0.20)", "#c7d2fe", "Healthy 35%–78% micro-climate"

with g3:
    st.markdown(
        f'<div class="tel-card">'
        f'<div class="tel-left">'
        f'<div class="tel-top-row"><span class="tel-label">🌫️ Air Humidity</span><span class="tel-pin">D4 · DHT11</span></div>'
        f'<div class="tel-number">{hum:.1f}%</div>'
        f'<span class="tel-badge" style="background:{hum_bg};color:{hum_fg};">{hum_badge}</span>'
        f'<div class="tel-hint">{hum_hint}</div>'
        f'</div>'
        f'{svg_radial_ring(hum, "#818cf8", f"{hum:.0f}%")}'
        f'</div>',
        unsafe_allow_html=True,
    )

dist_disp = "Clear (>2m)" if dist >= 900 else f"{dist:.1f} cm"
obs_badge = "Obstacle Detected!" if obstacle else "Path Clear"
obs_bg = "rgba(244,63,94,0.22)" if obstacle else "rgba(16,185,129,0.18)"
obs_fg = "#fecdd3" if obstacle else "#6ee7b7"
obs_hint = "Auto-stop & 3-beep alert active" if obstacle else "Edge failsafe active at 25 cm"
dist_pct = 100.0 if dist >= 900 else min(100.0, max(6.0, (min(dist, 200.0) / 200.0) * 100.0))
dist_col = "#f43f5e" if obstacle else "#10b981"
dist_short = ">2m" if dist >= 900 else f"{dist:.0f}cm"

with g4:
    st.markdown(
        f'<div class="tel-card">'
        f'<div class="tel-left">'
        f'<div class="tel-top-row"><span class="tel-label">📡 Front Sonar</span><span class="tel-pin">D18/D19</span></div>'
        f'<div class="tel-number">{dist_disp}</div>'
        f'<span class="tel-badge" style="background:{obs_bg};color:{obs_fg};">{obs_badge}</span>'
        f'<div class="tel-hint">{obs_hint}</div>'
        f'</div>'
        f'{svg_radial_ring(dist_pct, dist_col, dist_short)}'
        f'</div>',
        unsafe_allow_html=True,
    )

# =========================================================================
# MAIN WORKSPACE: ROVER DIGITAL TWIN & CONTROLS (LEFT) | INFORMATION CENTER (RIGHT)
# =========================================================================
left_col, right_col = st.columns([0.90, 1.60], gap="medium")

with left_col:
    st.markdown('<div class="sec-header"><span class="sec-title">1. Live Rover Hardware Twin</span><span class="sec-hint">Real-time actuators</span></div>', unsafe_allow_html=True)

    arm_txt = f"Dipped ({soil_servo_deg}°)" if soil_servo_deg >= 60 else f"Raised ({soil_servo_deg}°)"
    radar_txt = "Left" if radar_servo_deg > 110 else ("Right" if radar_servo_deg < 70 else "Center")
    cam_txt = "Capturing..." if cam_trigger_pending else ("Station Ready" if auto_station_ready else "Standby")
    buzz_txt = "Beeping Alert" if (obstacle or disease_alert) else "Silent"

    twin_svg = build_rover_twin_svg(active_cmd, active_speed, radar_servo_deg, soil_servo_deg, obstacle, autonomous_mode)
    st.markdown(
        f'<div class="rover-studio-card">'
        f'{twin_svg}'
        f'<div class="hw-grid">'
        f'<div class="hw-pill"><span class="hw-k">Radar Servo (D25)</span><span class="hw-v">{radar_servo_deg}° · {radar_txt}</span></div>'
        f'<div class="hw-pill"><span class="hw-k">Soil Probe (D13)</span><span class="hw-v">{arm_txt}</span></div>'
        f'<div class="hw-pill"><span class="hw-k">ESP32-CAM</span><span class="hw-v">{cam_txt}</span></div>'
        f'<div class="hw-pill"><span class="hw-k">Buzzer (D5)</span><span class="hw-v">{buzz_txt}</span></div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sec-header"><span class="sec-title">2. Camera Scan & Manual Drive</span><span class="sec-hint">Capture or upload</span></div>', unsafe_allow_html=True)

    cb1, cb2 = st.columns([1.25, 1])
    with cb1:
        if st.button("📸 Capture Rover Cam", key="btn_cam"):
            trigger_esp32_cam()
            st.toast("ESP32-CAM triggered! Turn Live Sync ON to auto-update.", icon="📸")
    with cb2:
        auto_refresh = st.toggle("🔄 Live Sync", value=False)

    safe_demo_soil = min(95, max(5, soil))
    safe_demo_temp = min(42.0, max(12.0, float(temp)))
    safe_demo_hum = min(98.0, max(25.0, float(hum)))

    with st.expander("🎛️ Demo Sensor Overrides (Viva / Offline Testing)", expanded=not robot_connected):
        d1, d2, d3 = st.columns(3)
        with d1:
            demo_soil = st.slider("Soil %", 5, 95, safe_demo_soil)
        with d2:
            demo_temp = st.slider("Temp °C", 12.0, 42.0, safe_demo_temp, 0.5)
        with d3:
            demo_hum = st.slider("Humid %", 25.0, 98.0, safe_demo_hum, 1.0)

    uploaded_leaf = st.file_uploader("Upload Leaf Photo (JPG / PNG)", type=["jpg", "jpeg", "png"], label_visibility="collapsed")
    if uploaded_leaf is not None:
        if st.button("🧠 Run 3-Stage Local AI Diagnosis", key="btn_scan"):
            with st.spinner("Running Grad-CAM Vision -> Random Forest ML -> Agronomist Protocol..."):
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
                        st.session_state["scan_notice"] = "Complete Plant Diagnosis Ready!"
                        st.rerun()
                    else:
                        st.error(f"Backend error ({res.status_code}): {res.text}")
                except Exception as e:
                    st.error(f"Inference error: {e}")

    safe_speed = min(255, max(150, active_speed))
    speed_val = st.slider("Motor Speed (PWM)", 150, 255, safe_speed, 5)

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

    vc1, vc2 = st.columns([3, 1.15])
    with vc1:
        voice_cmd = st.text_input("Voice / Text Command", placeholder="forward, left, auto, scan leaf, stop...", label_visibility="collapsed")
    with vc2:
        if st.button("▶️ Run", key="btn_voice"):
            if voice_cmd:
                st.toast(parse_voice_or_text_command(voice_cmd, speed_val), icon="🌱")
                time.sleep(0.2)
                st.rerun()

with right_col:
    st.markdown('<div class="sec-header"><span class="sec-title">3. Plant Pathology & Sensor-Fusion Information Center</span><span class="sec-hint">Complete diagnostic breakdown</span></div>', unsafe_allow_html=True)

    if prediction:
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
        surf_method = html.escape(str(prediction.get("surface_method", "CV Analysis")))

        symptoms_html = html.escape(str(prediction.get("symptoms", ""))).replace("\n", "<br>")
        remedy_html = html.escape(str(prediction.get("treatment", ""))).replace("\n", "<br>")
        probs = prediction.get("class_probabilities") or {}
        env_risk = prediction.get("env_risk") or {}

        is_sick = bool(prediction.get("is_diseased"))
        card_border = "rgba(244, 63, 94, 0.55)" if is_sick else "rgba(16, 185, 129, 0.55)"
        badge_bg = "rgba(244, 63, 94, 0.20)" if is_sick else "rgba(16, 185, 129, 0.18)"
        badge_fg = "#fecdd3" if is_sick else "#6ee7b7"

        orig_url = safe_upload_url(camera_state.get("latest_image") or prediction.get("latest_image"), cache_tag)
        heat_url = safe_upload_url(prediction.get("heatmap_image") or camera_state.get("latest_heatmap"), cache_tag)

        # Executive Diagnosis Banner
        st.markdown(
            f'<div class="report-hero" style="border:1px solid {card_border};">'
            f'<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;">'
            f'<div>'
            f'<div class="report-title">🌿 {disease}</div>'
            f'<div class="meta-chips">'
            f'<span class="meta-chip">⚡ {arch_txt}</span>'
            f'<span class="meta-chip">📷 Source: {src_lbl}</span>'
            f'<span class="meta-chip">🧠 {llm_eng}</span>'
            f'<span class="meta-chip">🕒 {html.escape(scan_ts)}</span>'
            f'</div>'
            f'</div>'
            f'<span style="background:{badge_bg};border:1px solid {card_border};color:{badge_fg};'
            f'padding:6px 14px;border-radius:999px;font-size:12px;font-weight:800;">{status_txt}</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # Side-by-side Images & Rich Diagnostic Metrics
        img_panel, kpi_panel = st.columns([1.06, 1.0], gap="small")
        with img_panel:
            ic1, ic2 = st.columns(2, gap="small")
            with ic1:
                if orig_url:
                    st.image(orig_url, caption="1. Captured / Uploaded Leaf", use_container_width=True)
            with ic2:
                if heat_url:
                    st.image(heat_url, caption="2. Grad-CAM Lesion Attention", use_container_width=True)

            tissue_summary = (
                "High lesion coverage detected—prune affected leaves promptly."
                if d_pct >= 25
                else ("Early chlorotic stress visible—monitor moisture & nutrients." if c_pct >= 25 else "Majority of leaf lamina shows healthy green chlorophyll.")
            )
            st.markdown(
                f'<div class="surface-card">'
                f'<div class="surface-head">Leaf Surface Tissue Composition <span style="color:#94a3b8;font-weight:500;">({surf_method})</span></div>'
                f'<div class="bar-labels">'
                f'<span style="color:#34d399;font-weight:700;">● Healthy {h_pct:.1f}%</span>'
                f'<span style="color:#fbbf24;font-weight:700;">● Yellow Stress {c_pct:.1f}%</span>'
                f'<span style="color:#fb7185;font-weight:700;">● Infected Lesion {d_pct:.1f}%</span>'
                f'</div>'
                f'<div class="bar-track" style="height:10px;display:flex;">'
                f'<div style="width:{min(100,max(0,h_pct))}%;background:#10b981;height:100%;"></div>'
                f'<div style="width:{min(100,max(0,c_pct))}%;background:#f59e0b;height:100%;"></div>'
                f'<div style="width:{min(100,max(0,d_pct))}%;background:#f43f5e;height:100%;"></div>'
                f'</div>'
                f'<div style="font-size:11.5px;color:#94a3b8;margin-top:6px;">{tissue_summary}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        with kpi_panel:
            conf_note = "Very high model certainty" if conf_num >= 85 else ("Moderate certainty — verify visually" if conf_num >= 60 else "Low certainty — capture clearer close-up")
            sev_color = "#fb7185" if any(k in sev.lower() for k in ("severe", "high", "critical")) else ("#fbbf24" if "mod" in sev.lower() else "#34d399")
            sev_note = "Immediate isolation & care advised" if any(k in sev.lower() for k in ("severe", "high", "critical")) else ("Monitor closely over 24–48 hrs" if "mod" in sev.lower() else "Routine field observation")
            act_plain = "Rover paused + buzzer alert triggered" if "PAUSE" in action_note or "ALERT" in action_note else "Safe to continue autonomous patrol"

            st.markdown(
                f'<div class="metric-grid">'
                f'<div class="metric-box"><div class="metric-lbl">ML Classification Confidence</div><div class="metric-main" style="color:#38bdf8;">{conf}</div><div class="metric-sub">{conf_note}</div></div>'
                f'<div class="metric-box"><div class="metric-lbl">Pathology Severity</div><div class="metric-main" style="color:{sev_color};">{sev}</div><div class="metric-sub">{sev_note}</div></div>'
                f'<div class="metric-box"><div class="metric-lbl">Closed-Loop Rover Response</div><div class="metric-main" style="color:#c7d2fe;font-size:12.5px;">{action_note}</div><div class="metric-sub">{act_plain}</div></div>'
                f'<div class="metric-box"><div class="metric-lbl">Micro-Climate Fused</div><div class="metric-main" style="font-size:13.5px;color:#2dd4bf;">{soil_used}% · {temp_used}°C · {humid_used}%</div><div class="metric-sub">Soil · Temp · Relative Humidity</div></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            if isinstance(probs, dict) and probs:
                bars_html = ""
                for pk, pv in probs.items():
                    pv_f = min(100.0, max(0.0, float(pv)))
                    plbl = html.escape(pk.replace("_", " ").title())
                    bcol = "linear-gradient(90deg,#f43f5e,#fb7185,#f43f5e)" if ("fung" in pk.lower() or "blight" in pk.lower()) else ("linear-gradient(90deg,#f59e0b,#fbbf24,#f59e0b)" if "stress" in pk.lower() else "linear-gradient(90deg,#10b981,#34d399,#10b981)")
                    bars_html += (
                        f'<div style="margin-bottom:7px;">'
                        f'<div class="bar-labels"><span>{plbl}</span><b>{pv_f:.1f}%</b></div>'
                        f'<div class="bar-track"><div class="bar-anim" style="width:{pv_f}%;background:{bcol};"></div></div>'
                        f'</div>'
                    )
                st.markdown(f'<div class="surface-card"><div class="surface-head">Random Forest Class Probability Distribution</div>{bars_html}</div>', unsafe_allow_html=True)
            elif isinstance(env_risk, dict) and env_risk:
                bars_html = ""
                for key, title, grad_mid in (
                    ("soil", "Root Moisture Stress", "linear-gradient(90deg,#0ea5e9,#38bdf8,#0ea5e9)"),
                    ("humidity", "Fungal Spore Humidity Risk", "linear-gradient(90deg,#818cf8,#a78bfa,#818cf8)"),
                    ("temperature", "Thermal Canopy Stress", "linear-gradient(90deg,#f59e0b,#fbbf24,#f59e0b)"),
                ):
                    info = env_risk.get(key, {})
                    pct = min(100, max(0, int(info.get("pct", 0))))
                    lbl = html.escape(str(info.get("label", "")))
                    bcol = "linear-gradient(90deg,#f43f5e,#fb7185,#f43f5e)" if pct >= 75 else (grad_mid if pct >= 45 else "linear-gradient(90deg,#10b981,#34d399,#10b981)")
                    bars_html += (
                        f'<div style="margin-bottom:7px;">'
                        f'<div class="bar-labels"><span>{title} · {lbl}</span><b>{pct}%</b></div>'
                        f'<div class="bar-track"><div class="bar-anim" style="width:{pct}%;background:{bcol};"></div></div>'
                        f'</div>'
                    )
                st.markdown(f'<div class="surface-card"><div class="surface-head">Sensor-Fusion Environmental Risk Drivers</div>{bars_html}</div>', unsafe_allow_html=True)

        # 3-Column Informative Agronomist Center
        preventive_html = build_preventive_plan(is_sick, sev, int(soil_used), float(temp_used), float(humid_used), autonomous_mode)
        a1, a2, a3 = st.columns(3, gap="small")
        with a1:
            st.markdown(
                f'<div class="advice-card" style="border-top:3px solid #38bdf8;">'
                f'<div class="advice-head" style="color:#7dd3fc;">🔬 Visual & Sensor Findings</div>'
                f'{symptoms_html}'
                f'</div>',
                unsafe_allow_html=True,
            )
        with a2:
            st.markdown(
                f'<div class="advice-card" style="border-top:3px solid #10b981;">'
                f'<div class="advice-head" style="color:#6ee7b7;">💊 Step-by-Step Treatment Protocol</div>'
                f'{remedy_html}'
                f'</div>',
                unsafe_allow_html=True,
            )
        with a3:
            st.markdown(
                f'<div class="advice-card" style="border-top:3px solid #818cf8;">'
                f'<div class="advice-head" style="color:#c7d2fe;">🛡️ Irrigation & Patrol Guidance</div>'
                f'{preventive_html}'
                f'</div>',
                unsafe_allow_html=True,
            )

        with st.expander("🔍 Complete Technical Metadata & Raw Fusion Payload", expanded=False):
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
                "surface_segmentation": surface_method,
                "llm_engine": prediction.get("llm_engine"),
                "extra_fields_from_ai_brain": prediction.get("extra_fields") or {},
            })
    else:
        st.markdown(
            '<div class="empty-studio">'
            '<div style="font-size:42px;margin-bottom:10px;">🌿</div>'
            '<div style="font-size:18px;font-weight:800;color:#ffffff;margin-bottom:6px;">Plant Pathology Information Center Ready</div>'
            '<div style="font-size:13.5px;color:#94a3b8;max-width:540px;margin:0 auto;line-height:1.55;">'
            'Upload a leaf image on the left or trigger the <b>ESP32-CAM</b>.<br>'
            'You will get side-by-side Grad-CAM lesion vision, tissue health ratios, environmental stress drivers, '
            'and a 3-column agronomist treatment & irrigation guide right here.'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )

# =========================================================================
# SECTION 4: SESSION SCAN LOG & CSV EXPORT
# =========================================================================
st.markdown('<div class="sec-header" style="margin-top:16px;"><span class="sec-title">4. Session Scan History & Exportable Farm Report</span><span class="sec-hint">All scanned plants in this session</span></div>', unsafe_allow_html=True)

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
            file_name="TERRAGENESIS_Farm_Report.csv",
            mime="text/csv",
        )
    with dl2:
        if st.button("🗑️ Clear History", key="btn_clear_hist"):
            clear_scan_history()
            st.rerun()
    with dl3:
        st.markdown(
            f'<div style="color:#94a3b8;font-size:13px;padding-top:9px;">Total plants screened in session: <b style="color:#34d399;">{len(scan_history)}</b></div>',
            unsafe_allow_html=True,
        )
else:
    st.markdown('<div style="color:#94a3b8;font-size:13px;">No scans recorded yet. Upload a leaf photo or trigger ESP32-CAM above to populate your farm health log.</div>', unsafe_allow_html=True)

if auto_refresh:
    time.sleep(1.5)
    st.rerun()