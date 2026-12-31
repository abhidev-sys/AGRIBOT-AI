import os
import sys
import json
import time
import html
from urllib.parse import quote
import requests
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from config.settings import BACKEND_PORT
except Exception:
    BACKEND_PORT = 5000

BACKEND_URL = f"http://127.0.0.1:{BACKEND_PORT}"

st.set_page_config(
    page_title="TERRAGENESIS // VOLT-CARBON OS",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================================
# SESSION STATE (STRICT WORKSPACE ISOLATION)
# =========================================================================
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "landing"
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "operator_name" not in st.session_state:
    st.session_state["operator_name"] = "Commander"
if "operator_role" not in st.session_state:
    st.session_state["operator_role"] = "Field Unit"
if "workspace_id" not in st.session_state:
    st.session_state["workspace_id"] = "sensors"
if "robot_auto_speak" not in st.session_state:
    st.session_state["robot_auto_speak"] = False
if "cam_live_open" not in st.session_state:
    st.session_state["cam_live_open"] = False
if "captured_leaf_bytes" not in st.session_state:
    st.session_state["captured_leaf_bytes"] = None
if "stream_nonce" not in st.session_state:
    st.session_state["stream_nonce"] = 0

IS_DASHBOARD = (st.session_state["active_page"] == "dashboard" and st.session_state["authenticated"])

SIDEBAR_VISIBILITY_CSS = """
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"] {
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    z-index: 999999 !important;
    background: #141720 !important;
    border: 1px solid rgba(204, 255, 0, 0.55) !important;
    border-radius: 8px !important;
}
""" if IS_DASHBOARD else """
section[data-testid="stSidebar"], [data-testid="collapsedControl"], [data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}
"""

# =========================================================================
# VOLT-CARBON OS GLOBAL THEME (CLEAN, NON-LEAKING LAYOUT)
# =========================================================================
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@600;700;800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&display=swap');

:root {{
    --bg-carbon: #0a0b0e;
    --surface-panel: #12141b;
    --surface-inner: #0d0f14;
    --border-line: rgba(255, 255, 255, 0.09);
    --volt: #ccff00;
    --blaze: #ff4d00;
    --chrome: #e4e4e7;
    --ice: #f4f4f5;
    --muted: #8b8f9c;
    --crimson: #ff2e55;
    --mint: #22c55e;
}}

{SIDEBAR_VISIBILITY_CSS}

.stApp {{
    background-color: var(--bg-carbon);
    background-image:
        radial-gradient(ellipse 55% 40% at 12% 5%, rgba(204, 255, 0, 0.08) 0%, transparent 60%),
        radial-gradient(ellipse 50% 42% at 90% 10%, rgba(255, 77, 0, 0.09) 0%, transparent 60%),
        repeating-linear-gradient(
            -45deg,
            rgba(255, 255, 255, 0.015) 0px,
            rgba(255, 255, 255, 0.015) 1px,
            transparent 1px,
            transparent 22px
        );
    color: var(--ice);
    font-family: 'Inter', -apple-system, sans-serif;
}}

#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent !important; }}
.block-container {{
    padding-top: 1.0rem !important;
    padding-bottom: 2.4rem !important;
    max-width: 1480px;
}}

/* --- Left Sidebar OS Navigation Dock --- */
section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #0d0f15 0%, #090a0e 100%) !important;
    border-right: 1px solid rgba(204, 255, 0, 0.16) !important;
}}
section[data-testid="stSidebar"] > div {{
    padding-top: 1.1rem !important;
}}

/* --- Native Bordered Containers as Architectural Monolith Panels --- */
[data-testid="stVerticalBlockBorderWrapper"] {{
    background: var(--surface-panel) !important;
    border: 1px solid var(--border-line) !important;
    border-top: 1px solid rgba(255, 255, 255, 0.16) !important;
    border-radius: 20px !important;
    padding: 18px 20px !important;
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.45) !important;
    transition: border-color 0.25s ease !important;
}}
[data-testid="stVerticalBlockBorderWrapper"]:hover {{
    border-color: rgba(204, 255, 0, 0.26) !important;
}}

.stApp label, .stApp .stMarkdown p, .stApp [data-testid="stWidgetLabel"] p {{
    color: var(--ice) !important;
    font-family: 'Inter', sans-serif !important;
}}
div[data-testid="stTextInput"] input,
div[data-testid="stSelectbox"] > div > div {{
    background: #090a0f !important;
    color: #ffffff !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    border-radius: 10px !important;
}}
div[data-testid="stTextInput"] input:focus {{
    border-color: #ccff00 !important;
    box-shadow: 0 0 0 1px rgba(204, 255, 0, 0.5) !important;
}}
div[data-testid="stFileUploader"] section {{
    background: #0c0e14 !important;
    border: 1.5px dashed rgba(204, 255, 0, 0.35) !important;
    border-radius: 14px !important;
}}
div[data-testid="stMetric"] {{
    background: var(--surface-inner);
    border: 1px solid var(--border-line);
    border-radius: 14px;
    padding: 12px 14px;
}}
div[data-testid="stMetricLabel"] p {{
    color: var(--muted) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
}}
div[data-testid="stMetricValue"] {{
    font-family: 'Sora', sans-serif !important;
    color: #ffffff !important;
}}

/* --- Motion Keyframes --- */
@keyframes enterUp {{
    0% {{ opacity: 0; transform: translateY(14px); }}
    100% {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes voltPulse {{
    0%, 100% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(204, 255, 0, 0.75); }}
    50% {{ transform: scale(1.16); box-shadow: 0 0 0 8px rgba(204, 255, 0, 0); }}
}}
@keyframes tickerMove {{
    0% {{ transform: translateX(0%); }}
    100% {{ transform: translateX(-50%); }}
}}
@keyframes barSlide {{
    0% {{ background-position: 0% 50%; }}
    100% {{ background-position: 200% 50%; }}
}}
@keyframes sosGlow {{
    0%, 100% {{ box-shadow: 0 0 0 0 rgba(255, 46, 85, 0.25); }}
    50% {{ box-shadow: 0 0 22px 2px rgba(255, 46, 85, 0.65); }}
}}

/* --- Tactile Volt-Carbon Buttons --- */
div.stButton > button[kind="secondary"],
div.stDownloadButton > button {{
    width: 100%;
    height: 43px;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    color: #f4f4f5 !important;
    background: #171a23 !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 11px !important;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
}}
div.stButton > button[kind="secondary"]:hover,
div.stDownloadButton > button:hover {{
    background: #202431 !important;
    border-color: #ccff00 !important;
    color: #ccff00 !important;
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(204, 255, 0, 0.15) !important;
}}
div.stButton > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button {{
    width: 100%;
    height: 43px;
    font-family: 'Sora', sans-serif !important;
    font-size: 13px !important;
    font-weight: 700 !important;
    letter-spacing: 0.2px;
    color: #0a0b0e !important;
    background: linear-gradient(135deg, #ccff00 0%, #e5ff66 100%) !important;
    border: none !important;
    border-radius: 11px !important;
    box-shadow: 0 8px 24px rgba(204, 255, 0, 0.26) !important;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
}}
div.stButton > button[kind="primary"]:hover,
div[data-testid="stFormSubmitButton"] > button:hover {{
    background: linear-gradient(135deg, #ff4d00 0%, #ff7b00 100%) !important;
    color: #ffffff !important;
    transform: translateY(-2px);
    box-shadow: 0 10px 26px rgba(255, 77, 0, 0.36) !important;
}}
div.stButton > button:disabled {{
    opacity: 0.42 !important;
    cursor: not-allowed !important;
    transform: none !important;
}}

/* --- Sidebar Brand & Status --- */
.sb-brand {{
    background: #141720;
    border: 1px solid rgba(204, 255, 0, 0.24);
    border-radius: 14px;
    padding: 12px 14px;
    margin-bottom: 12px;
}}
.sb-title {{
    font-family: 'Sora', sans-serif;
    font-size: 18px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.3px;
}}
.sb-title span {{ color: #ccff00; }}
.sb-sub {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    color: var(--muted);
    margin-top: 2px;
}}
.sb-group-lbl {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    font-weight: 700;
    color: var(--muted);
    letter-spacing: 0.9px;
    text-transform: uppercase;
    margin: 12px 0 6px 2px;
}}
.sb-status {{
    border-radius: 10px;
    padding: 8px 11px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
}}
.sbs-ok {{ background: rgba(204, 255, 0, 0.11); border: 1px solid rgba(204, 255, 0, 0.42); color: #ccff00; }}
.sbs-warn {{ background: rgba(255, 77, 0, 0.12); border: 1px solid rgba(255, 77, 0, 0.42); color: #ff8552; }}
.sbs-alert {{ background: rgba(255, 46, 85, 0.18); border: 1px solid #ff2e55; color: #ff8fa3; animation: sosGlow 1.4s infinite; }}
.v-dot {{ width: 8px; height: 8px; border-radius: 50%; background: #ccff00; animation: voltPulse 1.8s infinite; flex-shrink: 0; }}

/* --- Dedicated Workspace Page Title Banner --- */
.ws-header {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    padding-bottom: 12px;
    margin-bottom: 16px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.10);
    animation: enterUp 0.35s ease-out;
}}
.ws-kicker {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    color: #ccff00;
    letter-spacing: 0.9px;
    text-transform: uppercase;
}}
.ws-title {{
    font-family: 'Sora', sans-serif;
    font-size: 27px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.6px;
    margin-top: 2px;
}}
.ws-meta {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: var(--muted);
    text-align: right;
}}

/* --- Marquee Ticker on Landing Page --- */
.ticker-shell {{
    overflow: hidden;
    background: #141720;
    border-top: 1px solid rgba(204, 255, 0, 0.22);
    border-bottom: 1px solid rgba(204, 255, 0, 0.22);
    border-radius: 12px;
    padding: 9px 0;
    margin: 12px 0 18px 0;
}}
.ticker-track {{
    display: flex;
    white-space: nowrap;
    width: max-content;
    animation: tickerMove 22s linear infinite;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: #ccff00;
    letter-spacing: 0.8px;
}}
.ticker-track span {{ margin: 0 22px; }}
.ticker-sep {{ color: #ff4d00; }}

/* --- Sensor & Agronomy Cards (ONLY USED IN MODULE 01) --- */
.volt-card {{
    background: var(--surface-inner);
    border: 1px solid var(--border-line);
    border-top: 3px solid var(--vc, #ccff00);
    border-radius: 16px;
    padding: 16px 18px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    transition: transform 0.22s ease, border-color 0.22s ease;
    animation: enterUp 0.45s ease-out;
}}
.volt-card:hover {{ transform: translateY(-4px); border-color: rgba(204, 255, 0, 0.45); }}
.vc-pin {{ font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--muted); }}
.vc-name {{ font-size: 14px; font-weight: 600; color: #e4e4e7; margin-top: 2px; }}
.vc-val {{ font-family: 'Sora', sans-serif; font-size: 29px; font-weight: 800; color: #ffffff; margin: 4px 0; }}
.vc-tag {{ display: inline-block; font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; padding: 3px 9px; border-radius: 999px; }}
.vc-note {{ font-size: 11.5px; color: var(--muted); margin-top: 6px; }}

.agro-tile {{
    background: var(--surface-inner);
    border: 1px solid var(--border-line);
    border-left: 4px solid var(--ac, #ccff00);
    border-radius: 15px;
    padding: 16px 18px;
    transition: transform 0.22s ease;
}}
.agro-tile:hover {{ transform: translateY(-3px); }}
.at-k {{ font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: var(--muted); text-transform: uppercase; }}
.at-v {{ font-family: 'Sora', sans-serif; font-size: 25px; font-weight: 800; color: #ffffff; margin: 4px 0; }}
.at-s {{ font-size: 12.5px; color: #d4d4d8; }}

/* --- Pathology Report Cards (ONLY USED IN MODULE 03) --- */
.diag-head-box {{
    background: var(--surface-inner);
    border: 1px solid var(--border-line);
    border-radius: 16px;
    padding: 15px 18px;
    margin-bottom: 12px;
}}
.diag-title {{ font-family: 'Sora', sans-serif; font-size: 22px; font-weight: 800; color: #ffffff; }}
.pill-row {{ display: flex; gap: 7px; flex-wrap: wrap; margin-top: 8px; }}
.meta-chip {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    padding: 3px 10px;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.11);
    color: #e4e4e7;
}}
.kpi-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; margin-bottom: 12px; }}
.kpi-box {{ background: var(--surface-inner); border: 1px solid var(--border-line); border-radius: 13px; padding: 11px 13px; }}
.kb-l {{ font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--muted); text-transform: uppercase; }}
.kb-v {{ font-family: 'Sora', sans-serif; font-size: 17px; font-weight: 700; color: #ffffff; margin-top: 3px; }}
.kb-s {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}

.meter-box {{ background: var(--surface-inner); border: 1px solid var(--border-line); border-radius: 13px; padding: 12px 14px; margin-bottom: 10px; }}
.mb-t {{ font-size: 12.5px; font-weight: 700; color: #ffffff; margin-bottom: 6px; }}
.mb-r {{ display: flex; justify-content: space-between; font-size: 11.5px; margin-bottom: 4px; color: #d4d4d8; }}
.mb-rail {{ width: 100%; height: 9px; background: rgba(255, 255, 255, 0.08); border-radius: 999px; overflow: hidden; }}
.mb-fill {{ height: 100%; border-radius: 999px; background-size: 200% 100%; animation: barSlide 2.6s linear infinite; }}

.advice-box {{
    background: var(--surface-inner);
    border: 1px solid var(--border-line);
    border-radius: 15px;
    padding: 14px 16px;
    font-size: 13px;
    line-height: 1.62;
    color: #d4d4d8;
    min-height: 175px;
}}
.ab-h {{ font-family: 'Sora', sans-serif; font-size: 14px; font-weight: 700; margin-bottom: 7px; }}

/* --- Talking Robot Chat Bubbles (ONLY USED IN MODULE 04) --- */
.robo-msg {{
    background: var(--surface-inner);
    border: 1px solid var(--border-line);
    border-left: 4px solid #ccff00;
    border-radius: 14px;
    padding: 13px 16px;
    margin-bottom: 10px;
    font-size: 13.5px;
    line-height: 1.62;
    animation: enterUp 0.35s ease-out;
}}
.rm-q {{ font-weight: 700; color: #ff8552; margin-bottom: 5px; }}
.rm-a {{ color: #f4f4f5; }}
.rm-m {{ font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--muted); margin-top: 6px; }}
</style>
""", unsafe_allow_html=True)

# =========================================================================
# BACKEND API HELPERS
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

def trigger_audio_signature(pattern: str):
    try:
        requests.post(f"{BACKEND_URL}/api/audio", json={"pattern": pattern}, timeout=1.5)
    except Exception:
        pass

def reset_field_map():
    try:
        requests.post(f"{BACKEND_URL}/api/reset_map", timeout=1.5)
    except Exception:
        pass

def ask_local_copilot(question: str, web_mode: str = "auto"):
    try:
        r = requests.post(
            f"{BACKEND_URL}/api/copilot",
            json={"question": question, "web_mode": web_mode},
            timeout=95,
        )
        if r.status_code == 200:
            return True, r.json()
    except Exception as e:
        return False, {"error": str(e)}
    return False, {"error": "Backend unavailable"}

def fetch_printable_certificate_html() -> str:
    try:
        r = requests.get(f"{BACKEND_URL}/api/report_html", timeout=4.0)
        if r.status_code == 200:
            return r.text
    except Exception:
        pass
    return "<html><body><h2>Run backend/app.py to generate certificate.</h2></body></html>"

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

def ws_banner(kicker: str, title: str, right_meta: str):
    st.markdown(
        f'<div class="ws-header">'
        f'<div><div class="ws-kicker">{html.escape(kicker)}</div>'
        f'<div class="ws-title">{html.escape(title)}</div></div>'
        f'<div class="ws-meta">{html.escape(right_meta)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

def svg_volt_ring(pct: float, color_hex: str, label: str) -> str:
    clamped = min(100.0, max(0.0, float(pct)))
    circ = 201.06
    offset = round(circ * (1.0 - clamped / 100.0), 1)
    return (
        f'<svg width="74" height="74" viewBox="0 0 80 80">'
        f'<circle cx="40" cy="40" r="32" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="6.5"/>'
        f'<circle cx="40" cy="40" r="32" fill="none" stroke="{color_hex}" stroke-width="6.5" '
        f'stroke-linecap="round" stroke-dasharray="{circ}" stroke-dashoffset="{offset}" '
        f'transform="rotate(-90 40 40)"/>'
        f'<text x="40" y="44" text-anchor="middle" fill="#ffffff" font-family="JetBrains Mono, monospace" '
        f'font-size="12" font-weight="700">{html.escape(label)}</text>'
        f'</svg>'
    )


# =========================================================================
# 60FPS HTML5 CANVAS #2: LIVE 2D TRAJECTORY & DISEASE PIN MAP
# =========================================================================
def render_2d_field_map_canvas(pose: dict, trajectory: list, field_pins: list, radar_deg: int, obstacle: bool, cmd: str):
    payload_json = json.dumps({
        "pose": pose,
        "trajectory": trajectory[-160:],
        "pins": field_pins[-45:],
        "radarDeg": int(radar_deg),
        "obs": bool(obstacle),
        "cmd": str(cmd),
    })

    html_doc = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@600;700&display=swap" rel="stylesheet">
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'JetBrains Mono', monospace; }}
      body {{ background: transparent; overflow: hidden; }}
      .map-wrap {{
        width: 100%; height: 390px; border-radius: 16px; overflow: hidden;
        background: radial-gradient(circle at 50% 50%, #151822 0%, #0b0d12 100%);
        border: 1px solid rgba(204, 255, 0, 0.25);
      }}
      canvas {{ width: 100%; height: 100%; display: block; }}
    </style>
    </head>
    <body>
      <div class="map-wrap"><canvas id="mCan"></canvas></div>
      <script>
        const DATA = {payload_json};
        const c = document.getElementById('mCan');
        const ctx = c.getContext('2d');
        function resize() {{
          c.width = c.offsetWidth * devicePixelRatio;
          c.height = c.offsetHeight * devicePixelRatio;
          ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
        }}
        window.addEventListener('resize', resize); resize();

        let t = 0;
        function draw() {{
          const W = c.offsetWidth, H = c.offsetHeight;
          ctx.clearRect(0, 0, W, H);
          t += 0.032;

          ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
          ctx.lineWidth = 1;
          for (let x = 0; x < W; x += 28) {{ ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }}
          for (let y = 0; y < H; y += 28) {{ ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }}

          const cx = W * 0.50, cy = H * 0.52;
          const rx = Number(DATA.pose.x_cm || 0);
          const ry = Number(DATA.pose.y_cm || 0);
          const hdg = Number(DATA.pose.heading_deg || 90);

          let maxExtent = 120;
          DATA.trajectory.forEach(p => {{ maxExtent = Math.max(maxExtent, Math.abs(p.x - rx) + 50, Math.abs(p.y - ry) + 50); }});
          DATA.pins.forEach(p => {{ maxExtent = Math.max(maxExtent, Math.abs(p.x - rx) + 50, Math.abs(p.y - ry) + 50); }});
          const scale = Math.min(1.5, (Math.min(W, H) * 0.42) / maxExtent);
          const toScr = (wx, wy) => ({{ sx: cx + (wx - rx) * scale, sy: cy - (wy - ry) * scale }});

          const home = toScr(0, 0);
          ctx.strokeStyle = 'rgba(255, 255, 255, 0.35)';
          ctx.strokeRect(home.sx - 7, home.sy - 7, 14, 14);
          ctx.fillStyle = '#8b8f9c';
          ctx.font = '700 10px "JetBrains Mono", monospace';
          ctx.textAlign = 'center';
          ctx.fillText('ORIGIN (0,0)', home.sx, home.sy + 18);

          if (DATA.trajectory.length > 1) {{
            ctx.beginPath();
            DATA.trajectory.forEach((pt, i) => {{
              const s = toScr(pt.x, pt.y);
              if (i === 0) ctx.moveTo(s.sx, s.sy);
              else ctx.lineTo(s.sx, s.sy);
            }});
            ctx.strokeStyle = '#ccff00';
            ctx.lineWidth = 2.6;
            ctx.stroke();
          }}

          DATA.pins.forEach((pin, i) => {{
            const s = toScr(pin.x, pin.y);
            const col = pin.is_diseased ? '#ff2e55' : '#ccff00';
            ctx.beginPath();
            ctx.arc(s.sx, s.sy, 7.5 + Math.sin(t * 3 + i) * 1.6, 0, Math.PI * 2);
            ctx.fillStyle = pin.is_diseased ? 'rgba(255,46,85,0.28)' : 'rgba(204,255,0,0.24)';
            ctx.fill();
            ctx.beginPath(); ctx.arc(s.sx, s.sy, 4.5, 0, Math.PI * 2);
            ctx.fillStyle = col; ctx.fill();
            ctx.fillStyle = '#ffffff';
            ctx.font = '700 10px "JetBrains Mono", monospace';
            ctx.fillText(`#${{i + 1}} ${{pin.is_diseased ? 'BLIGHT' : 'HEALTHY'}}`, s.sx, s.sy - 11);
          }});

          const rad = (hdg + (DATA.radarDeg - 90)) * Math.PI / 180;
          ctx.beginPath();
          ctx.moveTo(cx, cy);
          ctx.arc(cx, cy, 62, -rad - 0.28, -rad + 0.28);
          ctx.closePath();
          ctx.fillStyle = DATA.obs ? 'rgba(255, 46, 85, 0.34)' : 'rgba(204, 255, 0, 0.20)';
          ctx.fill();

          ctx.save();
          ctx.translate(cx, cy);
          ctx.rotate(-hdg * Math.PI / 180);
          ctx.beginPath();
          ctx.moveTo(14, 0); ctx.lineTo(-9, -8); ctx.lineTo(-5, 0); ctx.lineTo(-9, 8);
          ctx.closePath();
          ctx.fillStyle = '#ff4d00';
          ctx.fill();
          ctx.restore();

          ctx.fillStyle = '#ccff00';
          ctx.font = '700 11px "JetBrains Mono", monospace';
          ctx.textAlign = 'left';
          ctx.fillText(`POS (${{rx.toFixed(0)}}cm, ${{ry.toFixed(0)}}cm) • HDG ${{hdg.toFixed(0)}}° • CMD: ${{DATA.cmd.toUpperCase()}}`, 16, 22);
          ctx.fillStyle = '#8b8f9c';
          ctx.fillText(`PINS: ${{DATA.pins.length}} • DISTANCE: ${{(Number(DATA.pose.total_dist_cm || 0) / 100).toFixed(2)}} m`, 16, H - 14);

          requestAnimationFrame(draw);
        }}
        draw();
      </script>
    </body>
    </html>
    """
    components.html(html_doc, height=398)


# =========================================================================
# 60FPS HTML5 CANVAS #3: REAL TALKING AI ROBOT (NEURAL HINDI+ENGLISH VOICE)
# =========================================================================
def render_talking_robot_stage(latest_reply: str, auto_speak: bool, soil: int, temp: float, hum: float):
    default_msg = "नमस्ते Commander! मैं TERRA-BOT हूँ, आपका AI Agronomist. आप मुझसे मिट्टी, सिंचाई, मौसम या पत्ते की बीमारी के बारे में हिंदी या English में पूछ सकते हैं।"
    safe_reply = json.dumps(latest_reply or default_msg).replace("</", "<\\/")
    auto_flag = "true" if auto_speak else "false"
    tts_url = json.dumps(f"{BACKEND_URL}/api/tts")

    html_doc = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <link href="https://fonts.googleapis.com/css2?family=Sora:wght@700&family=Inter:wght@400;600;700&family=JetBrains+Mono:wght@600;700&display=swap" rel="stylesheet">
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Inter', system-ui, sans-serif; }}
      body {{ background: transparent; overflow: hidden; }}
      .robo-stage {{
        position: relative; width: 100%; height: 505px; border-radius: 18px; overflow: hidden;
        background: radial-gradient(circle at 50% 36%, #1a1d28 0%, #0d0f15 65%, #08090c 100%);
        border: 1px solid rgba(204, 255, 0, 0.28);
        display: flex; flex-direction: column; justify-content: space-between;
      }}
      canvas {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
      .top-hud {{
        position: relative; z-index: 3; display: flex; justify-content: space-between; align-items: center;
        padding: 14px 18px; pointer-events: none;
      }}
      .bot-badge {{
        font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #ccff00;
        background: rgba(204, 255, 0, 0.12); border: 1px solid rgba(204, 255, 0, 0.4);
        padding: 4px 11px; border-radius: 999px;
      }}
      .bot-state {{
        font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #ff8552;
        background: rgba(255, 77, 0, 0.14); border: 1px solid rgba(255, 77, 0, 0.42);
        padding: 4px 11px; border-radius: 999px;
      }}
      .bottom-bar {{
        position: relative; z-index: 3; padding: 12px 16px 14px 16px;
        background: linear-gradient(180deg, transparent, rgba(8, 9, 12, 0.96) 28%);
        display: flex; flex-direction: column; gap: 9px;
      }}
      .caption-box {{
        background: rgba(18, 20, 27, 0.90); border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: 12px; padding: 9px 12px; color: #e4e4e7; font-size: 12.4px;
        line-height: 1.5; max-height: 66px; overflow-y: auto;
      }}
      .voice-row {{ display: flex; gap: 8px; align-items: center; }}
      .vselect {{
        width: 100%; height: 34px; border-radius: 9px; padding: 0 10px;
        background: #141720; color: #e4e4e7; border: 1px solid rgba(204, 255, 0, 0.30);
        font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 600; outline: none;
      }}
      .controls {{ display: flex; gap: 8px; }}
      .rbtn {{
        flex: 1; height: 38px; border-radius: 10px; font-family: 'Sora', sans-serif;
        font-weight: 700; font-size: 12px; cursor: pointer; border: none; transition: all 0.18s ease;
      }}
      .btn-talk {{
        background: linear-gradient(135deg, #ccff00, #e5ff66); color: #0a0b0e;
        box-shadow: 0 6px 18px rgba(204, 255, 0, 0.28);
      }}
      .btn-talk:hover {{ filter: brightness(1.08); transform: translateY(-1px); }}
      .btn-mute {{
        background: #1b1e29; color: #f4f4f5; border: 1px solid rgba(255, 255, 255, 0.16);
      }}
      .btn-mute:hover {{ border-color: #ff4d00; color: #ff8552; }}
    </style>
    </head>
    <body>
      <div class="robo-stage" id="stage">
        <canvas id="rCan"></canvas>
        <div class="top-hud">
          <span class="bot-badge">🤖 TERRA-BOT • HD HINDI + EN VOICE</span>
          <span class="bot-state" id="statePill">IDLE • LISTENING</span>
        </div>
        <div class="bottom-bar">
          <div class="caption-box" id="capBox"></div>
          <div class="voice-row">
            <select class="vselect" id="voiceSelect">
              <option value="auto">🎙️ Auto (Hindi + English Smart)</option>
              <option value="hi-IN-MadhurNeural">🇮🇳 Hindi + EN — Madhur (Male)</option>
              <option value="hi-IN-SwaraNeural">🇮🇳 Hindi + EN — Swara (Female)</option>
              <option value="en-IN-PrabhatNeural">🇮🇳 Indian English — Prabhat (Male)</option>
              <option value="en-IN-NeerjaNeural">🇮🇳 Indian English — Neerja (Female)</option>
            </select>
          </div>
          <div class="controls">
            <button class="rbtn btn-talk" id="speakBtn">🔊 Speak Latest Reply</button>
            <button class="rbtn btn-mute" id="stopBtn">🔇 Stop Voice</button>
          </div>
        </div>
      </div>
      <script>
        const SPEECH_TEXT = {safe_reply};
        const AUTO_SPEAK = {auto_flag};
        const TTS_API_URL = {tts_url};
        const TELEMETRY = "SOIL {soil}% · TEMP {temp:.1f}C · RH {hum:.0f}%";

        const capBox = document.getElementById('capBox');
        const statePill = document.getElementById('statePill');
        const voiceSelect = document.getElementById('voiceSelect');
        capBox.textContent = SPEECH_TEXT;

        try {{
          const saved = localStorage.getItem('terrabot_voice');
          if (saved) voiceSelect.value = saved;
          voiceSelect.addEventListener('change', () => localStorage.setItem('terrabot_voice', voiceSelect.value));
        }} catch (e) {{}}

        const c = document.getElementById('rCan');
        const ctx = c.getContext('2d');
        let mouse = {{ x: 0, y: 0 }};
        let isSpeaking = false;
        let mouthEnergy = 0;
        let currentAudio = null;
        let currentBlobUrl = null;

        function resize() {{
          c.width = c.offsetWidth * devicePixelRatio;
          c.height = c.offsetHeight * devicePixelRatio;
          ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
        }}
        window.addEventListener('resize', resize); resize();

        document.getElementById('stage').addEventListener('mousemove', e => {{
          const r = c.getBoundingClientRect();
          mouse.x = ((e.clientX - r.left) / r.width) * 2 - 1;
          mouse.y = ((e.clientY - r.top) / r.height) * 2 - 1;
        }});

        function stopVoice() {{
          if (currentAudio) {{
            currentAudio.pause();
            currentAudio.currentTime = 0;
            currentAudio = null;
          }}
          if (currentBlobUrl) {{
            URL.revokeObjectURL(currentBlobUrl);
            currentBlobUrl = null;
          }}
          if ('speechSynthesis' in window) window.speechSynthesis.cancel();
          isSpeaking = false;
          statePill.textContent = "IDLE • READY";
        }}

        function speakOfflineBrowserFallback() {{
          if (!('speechSynthesis' in window)) {{
            statePill.textContent = "VOICE UNAVAILABLE";
            return;
          }}
          window.speechSynthesis.cancel();
          const clean = SPEECH_TEXT.replace(/[*#_`]/g, ' ');
          const hasHindi = /[\\u0900-\\u097F]/.test(clean);
          const u = new SpeechSynthesisUtterance(clean);
          u.lang = hasHindi ? 'hi-IN' : 'en-IN';
          u.rate = 1.14;
          const voices = window.speechSynthesis.getVoices() || [];
          const picked = voices.find(v => v.lang && v.lang.toLowerCase().startsWith(hasHindi ? 'hi' : 'en-in'))
                      || voices.find(v => v.lang && v.lang.toLowerCase().includes('in'));
          if (picked) u.voice = picked;
          u.onstart = () => {{ isSpeaking = true; statePill.textContent = "🔊 OFFLINE VOICE..."; }};
          u.onend = () => {{ isSpeaking = false; statePill.textContent = "IDLE • LISTENING"; }};
          u.onerror = () => {{ isSpeaking = false; statePill.textContent = "CLICK SPEAK TO PLAY"; }};
          window.speechSynthesis.speak(u);
        }}

        async function speakText() {{
          stopVoice();
          statePill.textContent = "⚡ SYNTHESIZING VOICE...";
          try {{
            const resp = await fetch(TTS_API_URL, {{
              method: 'POST',
              headers: {{ 'Content-Type': 'application/json' }},
              body: JSON.stringify({{ text: SPEECH_TEXT, voice: voiceSelect.value }})
            }});
            if (!resp.ok) throw new Error('TTS fallback');
            const blob = await resp.blob();
            currentBlobUrl = URL.createObjectURL(blob);
            currentAudio = new Audio(currentBlobUrl);
            currentAudio.onplay = () => {{
              isSpeaking = true;
              statePill.textContent = "🔊 SPEAKING HD NEURAL...";
            }};
            currentAudio.onended = () => {{
              isSpeaking = false;
              statePill.textContent = "IDLE • LISTENING";
            }};
            currentAudio.onerror = () => {{
              isSpeaking = false;
              speakOfflineBrowserFallback();
            }};
            await currentAudio.play();
          }} catch (err) {{
            if (err && err.name === 'NotAllowedError') {{
              isSpeaking = false;
              statePill.textContent = "CLICK 🔊 SPEAK TO PLAY";
            }} else {{
              speakOfflineBrowserFallback();
            }}
          }}
        }}

        document.getElementById('speakBtn').addEventListener('click', speakText);
        document.getElementById('stopBtn').addEventListener('click', stopVoice);
        if (AUTO_SPEAK) {{
          setTimeout(speakText, 50);
        }}

        let t = 0;
        let blinkTimer = 0;
        function drawRobot() {{
          const W = c.offsetWidth, H = c.offsetHeight;
          ctx.clearRect(0, 0, W, H);
          t += 0.04;
          blinkTimer += 1;

          const cx = W * 0.50;
          const hoverY = Math.sin(t * 0.9) * 8;
          const cy = H * 0.37 + hoverY;

          const targetEnergy = isSpeaking ? (0.45 + Math.abs(Math.sin(t * 5.2)) * 0.55) : 0.06;
          mouthEnergy += (targetEnergy - mouthEnergy) * 0.25;

          [116, 94].forEach((rad, i) => {{
            ctx.save();
            ctx.translate(cx, cy);
            ctx.rotate(t * (i === 0 ? 0.28 : -0.46) * (isSpeaking ? 2.2 : 1.0));
            ctx.beginPath();
            ctx.setLineDash(i === 0 ? [20, 12] : [10, 10]);
            ctx.arc(0, 0, rad, 0, Math.PI * 2);
            ctx.strokeStyle = isSpeaking
              ? (i === 0 ? 'rgba(204, 255, 0, 0.55)' : 'rgba(255, 77, 0, 0.65)')
              : (i === 0 ? 'rgba(204, 255, 0, 0.22)' : 'rgba(255, 255, 255, 0.14)');
            ctx.lineWidth = isSpeaking ? 2.4 : 1.5;
            ctx.stroke();
            ctx.restore();
          }});

          if (isSpeaking) {{
            for (let k = 0; k < 3; k++) {{
              const phase = ((t * 0.8 + k * 0.33) % 1);
              ctx.beginPath();
              ctx.arc(cx, cy, 78 + phase * 68, 0, Math.PI * 2);
              ctx.strokeStyle = `rgba(204, 255, 0, ${{(1 - phase) * 0.42}})`;
              ctx.lineWidth = 2;
              ctx.stroke();
            }}
          }}

          ctx.fillStyle = '#1f2330';
          ctx.fillRect(cx - 18, cy + 58, 36, 18);

          const bodyGrad = ctx.createLinearGradient(cx - 72, cy + 72, cx + 72, cy + 128);
          bodyGrad.addColorStop(0, '#232735');
          bodyGrad.addColorStop(1, '#12141c');
          ctx.fillStyle = bodyGrad;
          ctx.strokeStyle = 'rgba(255, 255, 255, 0.18)';
          ctx.lineWidth = 1.6;
          ctx.beginPath();
          ctx.roundRect(cx - 72, cy + 72, 144, 54, [24, 24, 10, 10]);
          ctx.fill(); ctx.stroke();

          ctx.beginPath();
          ctx.arc(cx, cy + 98, 12 + mouthEnergy * 4, 0, Math.PI * 2);
          ctx.fillStyle = isSpeaking ? '#ff4d00' : '#ccff00';
          ctx.shadowColor = isSpeaking ? '#ff4d00' : '#ccff00';
          ctx.shadowBlur = 16;
          ctx.fill();
          ctx.shadowBlur = 0;

          ctx.strokeStyle = '#9ca3af';
          ctx.lineWidth = 3;
          ctx.beginPath(); ctx.moveTo(cx, cy - 64); ctx.lineTo(cx, cy - 88); ctx.stroke();
          ctx.beginPath();
          ctx.arc(cx, cy - 92, 6 + (isSpeaking ? Math.sin(t * 7) * 2 : 0), 0, Math.PI * 2);
          ctx.fillStyle = isSpeaking ? '#ff4d00' : '#ccff00';
          ctx.shadowColor = isSpeaking ? '#ff4d00' : '#ccff00';
          ctx.shadowBlur = 14;
          ctx.fill();
          ctx.shadowBlur = 0;

          ctx.fillStyle = '#1d212e';
          ctx.strokeStyle = '#ccff00';
          ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.roundRect(cx - 94, cy - 18, 14, 38, 6); ctx.fill(); ctx.stroke();
          ctx.beginPath(); ctx.roundRect(cx + 80, cy - 18, 14, 38, 6); ctx.fill(); ctx.stroke();

          const headGrad = ctx.createLinearGradient(cx - 80, cy - 64, cx + 80, cy + 62);
          headGrad.addColorStop(0, '#2a2f40');
          headGrad.addColorStop(0.5, '#191c26');
          headGrad.addColorStop(1, '#11131a');
          ctx.fillStyle = headGrad;
          ctx.strokeStyle = isSpeaking ? '#ccff00' : 'rgba(255, 255, 255, 0.24)';
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.roundRect(cx - 82, cy - 64, 164, 126, 34);
          ctx.fill(); ctx.stroke();

          ctx.fillStyle = '#07080b';
          ctx.strokeStyle = 'rgba(204, 255, 0, 0.28)';
          ctx.lineWidth = 1.4;
          ctx.beginPath();
          ctx.roundRect(cx - 66, cy - 46, 132, 90, 22);
          ctx.fill(); ctx.stroke();

          const isBlinking = (blinkTimer % 220) > 212;
          const lookX = Math.max(-7, Math.min(7, mouse.x * 7));
          const lookY = Math.max(-5, Math.min(5, mouse.y * 5));
          const eyeCol = isSpeaking ? '#ccff00' : '#d4ff33';

          [-28, 28].forEach(ox => {{
            const ex = cx + ox + lookX;
            const ey = cy - 16 + lookY;
            ctx.fillStyle = eyeCol;
            ctx.shadowColor = eyeCol;
            ctx.shadowBlur = 14;
            if (isBlinking) {{
              ctx.fillRect(ex - 14, ey - 2, 28, 4);
            }} else {{
              ctx.beginPath();
              ctx.roundRect(ex - 14, ey - 13, 28, 26, 10);
              ctx.fill();
              ctx.shadowBlur = 0;
              ctx.fillStyle = '#07080b';
              ctx.beginPath();
              ctx.arc(ex + lookX * 0.4, ey + lookY * 0.4, 5, 0, Math.PI * 2);
              ctx.fill();
              ctx.fillStyle = '#ffffff';
              ctx.beginPath();
              ctx.arc(ex + lookX * 0.4 + 2, ey + lookY * 0.4 - 2, 2, 0, Math.PI * 2);
              ctx.fill();
            }}
            ctx.shadowBlur = 0;
          }});

          const bars = 9;
          const barW = 6, gap = 4;
          const totalW = bars * barW + (bars - 1) * gap;
          const startX = cx - totalW / 2;
          const mouthY = cy + 20;

          for (let i = 0; i < bars; i++) {{
            const centerDist = Math.abs(i - 4);
            const wave = isSpeaking
              ? (0.25 + Math.abs(Math.sin(t * 7.5 + i * 0.9)) * (1.0 - centerDist * 0.14))
              : (0.14 + Math.sin(t * 1.6 + i * 0.5) * 0.06);
            const bh = Math.max(4, wave * 24 * (0.6 + mouthEnergy));
            ctx.fillStyle = isSpeaking ? (centerDist < 2 ? '#ff4d00' : '#ccff00') : 'rgba(204, 255, 0, 0.55)';
            ctx.beginPath();
            ctx.roundRect(startX + i * (barW + gap), mouthY - bh / 2, barW, bh, 3);
            ctx.fill();
          }}

          ctx.fillStyle = '#8b8f9c';
          ctx.font = '700 10px "JetBrains Mono", monospace';
          ctx.textAlign = 'center';
          ctx.fillText(TELEMETRY, cx, cy + 144);

          requestAnimationFrame(drawRobot);
        }}
        drawRobot();
      </script>
    </body>
    </html>
    """
    components.html(html_doc, height=512)


def build_preventive_plan(is_sick: bool, severity: str, agro: dict) -> str:
    sev_l = severity.lower()
    steps = []
    if is_sick and any(k in sev_l for k in ("severe", "high", "critical")):
        steps.append("1. <b>Rover &amp; Alarm:</b> SOS buzzer triggered; hold rover at this field pin until blighted leaves are removed.")
    elif is_sick:
        steps.append("1. <b>Rover &amp; Alarm:</b> Disease pin logged on 2D field map; continue row inspection.")
    else:
        steps.append("1. <b>Rover &amp; Alarm:</b> Healthy pin logged on 2D map; safe to continue automated patrol.")

    steps.append(f"2. <b>Smart Irrigation ({agro.get('irrigation_ml', 0)} mL/plant):</b> {html.escape(str(agro.get('irrigation_note', '')))}.")
    steps.append(
        f"3. <b>VPD &amp; Canopy Watch ({agro.get('vpd_kpa', 0)} kPa):</b> Dew point is {agro.get('dew_point_c', 0)}°C "
        f"({html.escape(str(agro.get('wetness_label', '')))})."
    )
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
# VIEW 1: FULL-SCROLL AGENCY-GRADE LANDING PAGE (ONLY LANDING PAGE SCOPED)
# =========================================================================
def render_landing_page():
    backend_up, live_preview = fetch_system_status()
    rover_up = bool(live_preview.get("robot_connected", live_preview.get("rover_connected", False))) if isinstance(live_preview, dict) else False
    active_llm = str(live_preview.get("active_ollama_model", "qwen3.5:4b")) if isinstance(live_preview, dict) else "qwen3.5:4b"
    live_soil = int((live_preview.get("sensors") or {}).get("soil_moisture", 44)) if isinstance(live_preview, dict) else 44
    live_temp = float((live_preview.get("sensors") or {}).get("temperature", 26.8)) if isinstance(live_preview, dict) else 26.8

    st.markdown("""
<style>
.lp-nav {
    display: flex; align-items: center; justify-content: space-between;
    background: rgba(18, 20, 27, 0.88); backdrop-filter: blur(18px);
    border: 1px solid rgba(255, 255, 255, 0.10); border-left: 4px solid #ccff00;
    border-radius: 16px; padding: 13px 22px; box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45);
}
.lp-brand { font-family: 'Sora', sans-serif; font-size: 21px; font-weight: 800; color: #ffffff; letter-spacing: -0.5px; }
.lp-brand span { color: #ccff00; }
.lp-sub { font-size: 12px; color: #8b8f9c; margin-top: 2px; }
.lp-status {
    display: inline-flex; align-items: center; gap: 8px;
    font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700;
    padding: 6px 13px; border-radius: 999px;
}
.lp-sec { margin: 64px 0 26px 0; }
.lp-kicker {
    display: inline-flex; align-items: center; gap: 8px;
    font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700;
    color: #ccff00; letter-spacing: 1.2px; text-transform: uppercase; margin-bottom: 10px;
}
.lp-h2 { font-family: 'Sora', sans-serif; font-size: 34px; font-weight: 800; color: #ffffff; letter-spacing: -0.9px; line-height: 1.15; margin: 0 0 12px 0; }
.lp-h2 span { color: #ccff00; }
.lp-h2 em { color: #ff4d00; font-style: normal; }
.lp-lead { font-size: 15.5px; line-height: 1.72; color: #a1a6b4; max-width: 780px; }
.lp-divider { height: 1px; background: linear-gradient(90deg, transparent, rgba(204, 255, 0, 0.28), rgba(255, 77, 0, 0.25), transparent); margin: 56px 0 10px 0; }
.lp-split { display: grid; grid-template-columns: 1.15fr 1fr; gap: 32px; align-items: center; margin-top: 18px; }
.lp-story-card { background: linear-gradient(150deg, #131620 0%, #0d0f15 100%); border: 1px solid rgba(255, 255, 255, 0.09); border-radius: 22px; padding: 30px 32px; box-shadow: 0 20px 48px rgba(0, 0, 0, 0.42); }
.lp-stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.lp-stat-box { background: #12141b; border: 1px solid rgba(255, 255, 255, 0.09); border-top: 3px solid var(--st-col, #ccff00); border-radius: 18px; padding: 22px 20px; }
.lp-stat-num { font-family: 'Sora', sans-serif; font-size: 28px; font-weight: 800; color: #ffffff; letter-spacing: -0.6px; }
.lp-stat-lbl { font-family: 'JetBrains Mono', monospace; font-size: 11px; color: #ccff00; margin-top: 4px; text-transform: uppercase; }
.lp-stat-desc { font-size: 12.8px; color: #8b8f9c; margin-top: 8px; line-height: 1.5; }
.lp-timeline { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; margin-top: 22px; }
.lp-step { background: linear-gradient(180deg, #141720 0%, #0e1017 100%); border: 1px solid rgba(255, 255, 255, 0.09); border-top: 3px solid var(--sp-col, #ccff00); border-radius: 20px; padding: 24px 22px; }
.lp-step-num { font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #0a0b0e; background: var(--sp-col, #ccff00); padding: 4px 10px; border-radius: 8px; display: inline-block; margin-bottom: 14px; }
.lp-step-title { font-family: 'Sora', sans-serif; font-size: 18px; font-weight: 700; color: #ffffff; margin-bottom: 10px; }
.lp-step-body { font-size: 13.5px; line-height: 1.68; color: #b4b9c7; }
.lp-code { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: #ff8552; background: rgba(255, 77, 0, 0.12); padding: 2px 7px; border-radius: 6px; }
.lp-ws-strip { display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; margin-top: 20px; }
.lp-ws-card { background: #12141b; border: 1px solid rgba(255, 255, 255, 0.09); border-radius: 18px; padding: 20px 16px; }
.lp-ws-idx { font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #ccff00; margin-bottom: 8px; }
.lp-ws-name { font-family: 'Sora', sans-serif; font-size: 15px; font-weight: 700; color: #ffffff; margin-bottom: 6px; }
.lp-ws-desc { font-size: 12.5px; line-height: 1.55; color: #9ca3af; }
.lp-cta { margin-top: 64px; background: radial-gradient(circle at 85% 20%, rgba(255, 77, 0, 0.22) 0%, transparent 45%), radial-gradient(circle at 12% 80%, rgba(204, 255, 0, 0.16) 0%, transparent 48%), #12141b; border: 1px solid rgba(204, 255, 0, 0.34); border-radius: 26px; padding: 42px 38px; text-align: center; box-shadow: 0 24px 54px rgba(0, 0, 0, 0.52); }
.lp-footer { margin-top: 44px; padding: 20px 8px 6px 8px; border-top: 1px solid rgba(255, 255, 255, 0.08); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; font-family: 'JetBrains Mono', monospace; font-size: 11px; color: #717684; }
@media (max-width: 980px) {
    .lp-split, .lp-timeline, .lp-ws-strip, .lp-stat-grid { grid-template-columns: 1fr; }
}
</style>
""", unsafe_allow_html=True)

    t1, t2, t3 = st.columns([3.8, 1.0, 1.2])
    with t1:
        st_bg = "rgba(204,255,0,0.12)" if backend_up else "rgba(255,77,0,0.14)"
        st_bd = "rgba(204,255,0,0.42)" if backend_up else "rgba(255,77,0,0.45)"
        st_fg = "#ccff00" if backend_up else "#ff8552"
        st_lbl = f"● BACKEND ONLINE • {'ROVER LINKED' if rover_up else active_llm.upper()}" if backend_up else "● BACKEND STANDBY • DEMO READY"
        st.markdown(
            f'<div class="lp-nav">'
            f'<div><div class="lp-brand">TERRAGENESIS <span>// OS</span></div>'
            f'<div class="lp-sub">Autonomous Edge AgTech Rover • Multi-Modal Vision • Talking AI Agronomist</div></div>'
            f'<div class="lp-status" style="background:{st_bg};border:1px solid {st_bd};color:{st_fg};">{html.escape(st_lbl)}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with t2:
        st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)
        if st.button("🔐 Operator Login", key="land_login", type="secondary"):
            st.session_state["active_page"] = "login"
            st.rerun()
    with t3:
        st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)
        if st.button("⚡ Launch OS Studio", key="land_open", type="primary"):
            st.session_state["authenticated"] = True
            st.session_state["operator_name"] = "Viva Commander"
            st.session_state["active_page"] = "dashboard"
            st.rerun()

    st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)

    hero_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <link href="https://fonts.googleapis.com/css2?family=Sora:wght@700;800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@600;700&display=swap" rel="stylesheet">
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Inter', system-ui, sans-serif; }
      body { background: transparent; overflow: hidden; }
      .hero {
        position: relative; width: 100%; height: 455px; border-radius: 26px; overflow: hidden;
        background: radial-gradient(circle at 76% 46%, #1e2230 0%, #0d0f15 58%, #07080b 100%);
        border: 1px solid rgba(204, 255, 0, 0.28);
        box-shadow: 0 28px 64px rgba(0, 0, 0, 0.62);
      }
      canvas { position: absolute; inset: 0; width: 100%; height: 100%; }
      .inner {
        position: relative; z-index: 2; height: 100%; padding: 44px 48px;
        display: flex; flex-direction: column; justify-content: space-between;
        pointer-events: none;
      }
      .top-copy { max-width: 60%; }
      .badge {
        display: inline-flex; align-items: center; gap: 9px;
        background: rgba(204, 255, 0, 0.11); border: 1px solid rgba(204, 255, 0, 0.45);
        color: #ccff00; font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700;
        padding: 6px 15px; border-radius: 999px; margin-bottom: 18px; letter-spacing: 0.8px;
      }
      h1 {
        font-family: 'Sora', sans-serif; font-size: 46px; font-weight: 800;
        line-height: 1.08; letter-spacing: -1.3px; color: #ffffff; margin-bottom: 16px;
      }
      h1 span { color: #ccff00; }
      h1 em { color: #ff4d00; font-style: normal; }
      .desc { font-size: 15.5px; line-height: 1.68; color: #c4c9d6; max-width: 600px; }
      .hud-strip { display: flex; justify-content: space-between; align-items: flex-end; flex-wrap: wrap; gap: 12px; }
      .mini-cards { display: flex; gap: 10px; flex-wrap: wrap; }
      .mcard {
        background: rgba(10, 11, 14, 0.78); backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 12px;
        padding: 9px 14px;
      }
      .mk { font-family: 'JetBrains Mono', monospace; font-size: 9.5px; color: #8b8f9c; text-transform: uppercase; }
      .mv { font-family: 'Sora', sans-serif; font-size: 14px; font-weight: 700; color: #ffffff; margin-top: 2px; }
      .mv b { color: #ccff00; }
    </style>
    </head>
    <body>
      <div class="hero" id="hBox">
        <canvas id="hCan"></canvas>
        <div class="inner">
          <div class="top-copy">
            <div class="badge">⚡ AGRIBOT AI // DUAL-ESP32 + LOCAL QWEN3.5:4B + LIVE VISION</div>
            <h1>Autonomous Field <span>Robotics</span> &amp; Talking <em>AI Agronomy</em></h1>
            <p class="desc">An end-to-end agricultural rover that navigates crop rows autonomously, probes root soil &amp; micro-climate, maps 2D leaf pathology pins, and speaks real-time treatment plans completely offline.</p>
          </div>
          <div class="hud-strip">
            <div class="mini-cards">
              <div class="mcard"><div class="mk">LIVE SOIL / TEMP</div><div class="mv"><b>__SOIL__%</b> · __TEMP__°C</div></div>
              <div class="mcard"><div class="mk">LOCAL AI BRAIN</div><div class="mv"><b>__MODEL__</b> + RF + CV</div></div>
              <div class="mcard"><div class="mk">ROVER AP</div><div class="mv"><b>192.168.4.1</b> Direct</div></div>
              <div class="mcard"><div class="mk">OS ARCHITECTURE</div><div class="mv"><b>5</b> Clean Modules</div></div>
            </div>
          </div>
        </div>
      </div>
      <script>
        const c = document.getElementById('hCan');
        const ctx = c.getContext('2d');
        function resize() {
          c.width = c.offsetWidth * devicePixelRatio;
          c.height = c.offsetHeight * devicePixelRatio;
          ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
        }
        window.addEventListener('resize', resize); resize();

        let t = 0;
        function draw() {
          const W = c.offsetWidth, H = c.offsetHeight;
          ctx.clearRect(0, 0, W, H);
          t += 0.026;

          const cx = W * 0.80, cy = H * 0.47;
          [148, 114, 78].forEach((rad, idx) => {
            ctx.save();
            ctx.translate(cx, cy);
            ctx.rotate(t * (idx % 2 === 0 ? 0.32 : -0.50));
            ctx.beginPath();
            ctx.setLineDash(idx === 0 ? [24, 14] : [12, 10]);
            ctx.arc(0, 0, rad, 0, Math.PI * 2);
            ctx.strokeStyle = idx === 0 ? 'rgba(204, 255, 0, 0.30)' : 'rgba(255, 77, 0, 0.38)';
            ctx.lineWidth = 1.8;
            ctx.stroke();
            ctx.restore();
          });

          for (let i = 0; i < 18; i++) {
            const y = 44 + (i / 17) * (H - 110);
            const ph = t + i * 0.42;
            const sx = Math.sin(ph), cz = Math.cos(ph);
            const x1 = cx + sx * 68, x2 = cx - sx * 68;
            ctx.beginPath(); ctx.moveTo(x1, y); ctx.lineTo(x2, y);
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.22)'; ctx.lineWidth = 1.5; ctx.stroke();
            ctx.beginPath(); ctx.arc(x1, y, Math.max(2.5, 5.2 + cz * 2.1), 0, Math.PI * 2);
            ctx.fillStyle = '#ccff00'; ctx.fill();
            ctx.beginPath(); ctx.arc(x2, y, Math.max(2.5, 5.2 - cz * 2.1), 0, Math.PI * 2);
            ctx.fillStyle = '#ff4d00'; ctx.fill();
          }
          requestAnimationFrame(draw);
        }
        draw();
      </script>
    </body>
    </html>
    """
    hero_html = (
        hero_html
        .replace("__SOIL__", str(live_soil))
        .replace("__TEMP__", f"{live_temp:.1f}")
        .replace("__MODEL__", html.escape(active_llm))
    )
    components.html(hero_html, height=465)

    st.markdown(
        '<div class="ticker-shell"><div class="ticker-track">'
        '<span>ESP32 DEVKIT 4WD ROVER</span><span class="ticker-sep">//</span>'
        '<span>HC-SR04 RADAR AVOIDANCE</span><span class="ticker-sep">//</span>'
        '<span>ESP32-CAM LIVE VIEWFINDER</span><span class="ticker-sep">//</span>'
        '<span>QWEN3.5:4B LOCAL OLLAMA</span><span class="ticker-sep">//</span>'
        '<span>TERRA-BOT TALKING AI ROBOT</span><span class="ticker-sep">//</span>'
        '<span>2D DEAD-RECKONING PIN MAP</span><span class="ticker-sep">//</span>'
        '<span>ESP32 DEVKIT 4WD ROVER</span><span class="ticker-sep">//</span>'
        '<span>HC-SR04 RADAR AVOIDANCE</span>'
        '</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="lp-sec">'
        '<div class="lp-kicker">05 // MODULAR OS ARCHITECTURE</div>'
        '<div class="lp-h2">Five Dedicated Workspaces — <span>Zero Screen Clutter</span></div>'
        '<div class="lp-lead">Inside Volt-Carbon OS, every subsystem lives in its own focused screen navigated through the sleek left Sidebar OS Dock.</div>'
        '</div>'
        '<div class="lp-ws-strip">'
        '<div class="lp-ws-card"><div class="lp-ws-idx">MODULE 01</div><div class="lp-ws-name">📡 Sensors &amp; Agronomy</div><div class="lp-ws-desc">4 radial ESP32 gauges, VPD, Dew Point, Irrigation dose &amp; live pin register table.</div></div>'
        '<div class="lp-ws-card"><div class="lp-ws-idx">MODULE 02</div><div class="lp-ws-name">🎮 Rover Pilot &amp; 2D Map</div><div class="lp-ws-desc">4WD drive pad, PWM slider, voice control, D5 audio pads &amp; 60fps 2D pin map.</div></div>'
        '<div class="lp-ws-card"><div class="lp-ws-idx">MODULE 03</div><div class="lp-ws-name">🔬 Leaf Scan &amp; Pathology</div><div class="lp-ws-desc">Live ESP32-CAM viewfinder, 1-tap snap, Grad-CAM map, RF probabilities &amp; care plan.</div></div>'
        '<div class="lp-ws-card"><div class="lp-ws-idx">MODULE 04</div><div class="lp-ws-name">🤖 Talking AI Robot</div><div class="lp-ws-desc">Animated speaking TERRA-BOT with Ollama qwen3.5:4b + live web/weather mode.</div></div>'
        '<div class="lp-ws-card"><div class="lp-ws-idx">MODULE 05</div><div class="lp-ws-name">📋 Logs &amp; Certificate</div><div class="lp-ws-desc">Session KPIs, field audit dataframe, CSV export &amp; printable HTML/PDF certificate.</div></div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="lp-cta">'
        '<div style="font-family:\'JetBrains Mono\',monospace;font-size:11px;font-weight:700;color:#ccff00;letter-spacing:1.2px;margin-bottom:10px;">READY FOR DEPLOYMENT // PORT 5000 + PORT 8501</div>'
        '<div style="font-family:\'Sora\',sans-serif;font-size:32px;font-weight:800;color:#ffffff;letter-spacing:-0.8px;margin-bottom:10px;">Take Command of <span style="color:#ccff00;">AGRIBOT</span> &amp; Talk to <span style="color:#ff4d00;">TERRA-BOT</span></div>'
        '<div style="font-size:14.8px;color:#b4b9c7;max-width:620px;margin:0 auto;">Authenticate via the Operator Access Gate or jump straight into the 5-workspace Volt-Carbon OS Studio for live rover control, leaf pathology, and voice AI.</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height:16px;"></div>', unsafe_allow_html=True)
    _, cta1, cta2, _ = st.columns([1.1, 1.35, 1.15, 1.1], gap="medium")
    with cta1:
        if st.button("⚡ Launch Volt-Carbon OS Studio", key="land_cta_open", type="primary"):
            st.session_state["authenticated"] = True
            st.session_state["operator_name"] = "Viva Commander"
            st.session_state["active_page"] = "dashboard"
            st.rerun()
    with cta2:
        if st.button("🔐 Operator Login Gate", key="land_cta_login", type="secondary"):
            st.session_state["active_page"] = "login"
            st.rerun()

    st.markdown(
        '<div class="lp-footer">'
        '<div>TERRAGENESIS AI (AGRIBOT) // VOLT-CARBON OS</div>'
        '<div>DUAL-ESP32 • OPENCV GRAD-CAM • RANDOM FOREST • OLLAMA QWEN3.5:4B</div>'
        '</div>',
        unsafe_allow_html=True,
    )


# =========================================================================
# VIEW 2: FULL-BLEED OPERATOR LOGIN GATE
# =========================================================================
def render_login_page():
    backend_up, _ = fetch_system_status()
    _, mid, _ = st.columns([1.05, 1.25, 1.05])

    with mid:
        st.markdown('<div style="height:28px;"></div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(
                '<div style="text-align:center;margin-bottom:14px;">'
                '<div style="font-size:40px;">⚡</div>'
                '<div style="font-family:\'Sora\',sans-serif;font-size:24px;font-weight:800;color:#ffffff;">TERRAGENESIS // ACCESS GATE</div>'
                '<div style="font-size:13px;color:#8b8f9c;margin-top:4px;">Authenticate to enter the Volt-Carbon Sidebar OS</div>'
                '<div style="background:rgba(204,255,0,0.10);border:1px solid rgba(204,255,0,0.34);border-radius:10px;padding:8px 12px;'
                'font-family:\'JetBrains Mono\',monospace;font-size:11px;color:#ccff00;margin-top:10px;">'
                'Demo ID: <b>operator@terragenesis.ai</b> | Passkey: <b>agribot2026</b>'
                '</div></div>',
                unsafe_allow_html=True,
            )

            with st.form("volt_auth_form"):
                op_id = st.text_input("Operator ID / Email", value="operator@terragenesis.ai")
                op_pass = st.text_input("Access Passkey", value="agribot2026", type="password")
                op_role = st.selectbox("Unit Role", ["Field Rover Commander", "Plant Pathologist", "Viva Evaluator"])
                b1, b2 = st.columns(2)
                with b1:
                    ok = st.form_submit_button("🔓 Authenticate")
                with b2:
                    demo = st.form_submit_button("⚡ 1-Click Demo")

                if ok:
                    if len(op_id.strip()) >= 2 and len(op_pass.strip()) >= 4:
                        st.session_state["authenticated"] = True
                        st.session_state["operator_name"] = op_id.split("@")[0].replace(".", " ").title()
                        st.session_state["operator_role"] = op_role
                        st.session_state["active_page"] = "dashboard"
                        st.rerun()
                    else:
                        st.error("Enter a valid Operator ID and at least a 4-character passkey.")

                if demo:
                    st.session_state["authenticated"] = True
                    st.session_state["operator_name"] = "Viva Commander"
                    st.session_state["operator_role"] = op_role
                    st.session_state["active_page"] = "dashboard"
                    st.rerun()

            c1, c2 = st.columns([1, 1.4])
            with c1:
                if st.button("← Overview", key="login_back", type="secondary"):
                    st.session_state["active_page"] = "landing"
                    st.rerun()
            with c2:
                st.markdown(
                    f'<div class="sb-status {"sbs-ok" if backend_up else "sbs-warn"}" style="height:43px;justify-content:center;margin:0;">'
                    f'{"🟢 FLASK BACKEND ONLINE" if backend_up else "🟡 START backend/app.py"}'
                    f'</div>',
                    unsafe_allow_html=True,
                )


# =========================================================================
# VIEW 3: VOLT-CARBON SIDEBAR OS (STRICTLY 1 DEDICATED MODULE PER SCREEN)
# =========================================================================
def render_dashboard_page():
    if st.session_state.get("scan_notice"):
        st.toast(st.session_state.pop("scan_notice"), icon="⚡")

    backend_online, state = fetch_system_status()
    if not backend_online or not isinstance(state, dict):
        st.markdown(
            '<div class="sb-status sbs-alert" style="padding:18px;justify-content:center;">'
            '⚠️ Backend Offline — Run <code>python backend/app.py</code> in your VS Code terminal.'
            '</div>',
            unsafe_allow_html=True,
        )
        c1, c2, _ = st.columns([1, 1, 3])
        with c1:
            if st.button("🏠 Overview", key="off_home"):
                st.session_state["active_page"] = "landing"
                st.rerun()
        with c2:
            if st.button("🔄 Retry", key="off_retry", type="primary"):
                st.rerun()
        time.sleep(2)
        st.rerun()
        st.stop()

    robot_connected = bool(state.get("robot_connected", state.get("rover_connected", False)))
    active_endpoint = str(state.get("active_endpoint") or state.get("rover_ip") or "192.168.4.1")
    rover_mode = str(state.get("mode", "OFFLINE"))
    auto_stage = str(state.get("auto_stage", "MANUAL READY"))
    autonomous_mode = bool(state.get("autonomous_mode", False))
    disease_alert = bool(state.get("disease_alert", False))
    sensors = state.get("sensors") or {}
    movement = state.get("movement") or {}
    camera_state = state.get("camera") or {}
    prediction = state.get("prediction") or state.get("latest_diagnosis")
    scan_history = state.get("scan_history") or []
    agronomy = state.get("agronomy") or {}
    pose = state.get("pose") or {"x_cm": 0.0, "y_cm": 0.0, "heading_deg": 90.0, "total_dist_cm": 0.0}
    trajectory = state.get("trajectory") or []
    field_pins = state.get("field_pins") or []
    copilot_chat = state.get("copilot_chat") or []

    soil = int(sensors.get("soil_moisture", state.get("soil_moisture", 44)))
    temp = float(sensors.get("temperature", state.get("temperature", 26.8)))
    hum = float(sensors.get("humidity", state.get("humidity", 63.0)))
    dist = float(sensors.get("distance_cm", state.get("distance_cm", 999.0)))
    obstacle = bool(sensors.get("obstacle", state.get("obstacle", False)))
    updated_at = str(sensors.get("updated_at", state.get("last_sensor_time") or "Live"))
    active_cmd = str(movement.get("command", state.get("command", "stop"))).lower()
    active_speed = int(movement.get("speed", state.get("speed", 235)))
    soil_servo_deg = int(state.get("soil_servo_deg", 10))
    radar_servo_deg = int(state.get("radar_servo_deg", 90))
    last_audio = str(state.get("last_audio", "NONE"))
    op_name = html.escape(str(st.session_state.get("operator_name", "Commander")))
    cur_ws = st.session_state.get("workspace_id", "sensors")

    # =====================================================================
    # LEFT SIDEBAR OS DOCK
    # =====================================================================
    with st.sidebar:
        st.markdown(
            f'<div class="sb-brand">'
            f'<div class="sb-title">TERRA<span>GENESIS</span></div>'
            f'<div class="sb-sub">VOLT-CARBON OS • {op_name.upper()}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        if disease_alert:
            st.markdown('<div class="sb-status sbs-alert">🚨 BLIGHT ALERT ACTIVE</div>', unsafe_allow_html=True)
        elif obstacle:
            st.markdown(f'<div class="sb-status sbs-alert">🛑 OBSTACLE ({dist:.0f} cm)</div>', unsafe_allow_html=True)
        elif robot_connected:
            st.markdown(f'<div class="sb-status sbs-ok"><span class="v-dot"></span>LINKED • {html.escape(active_endpoint)}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="sb-status sbs-warn">● STANDBY • LINK 192.168.4.1</div>', unsafe_allow_html=True)

        st.markdown('<div class="sb-group-lbl">Workspaces</div>', unsafe_allow_html=True)
        ws_menu = [
            ("sensors",   "01 // Sensors & Agronomy"),
            ("control",   "02 // Rover Pilot & 2D Map"),
            ("pathology", "03 // Leaf Scan & Pathology"),
            ("copilot",   "04 // Talking AI Robot"),
            ("logs",      "05 // Logs & Certificate"),
        ]
        for ws_key, ws_lbl in ws_menu:
            btn_t = "primary" if cur_ws == ws_key else "secondary"
            if st.button(ws_lbl, key=f"sb_nav_{ws_key}", type=btn_t):
                st.session_state["workspace_id"] = ws_key
                st.session_state["cam_live_open"] = False
                st.rerun()

        st.markdown('<div class="sb-group-lbl">Rover Connection &amp; Safety</div>', unsafe_allow_html=True)
        sb_ip = st.text_input("Rover IP", value="192.168.4.1", label_visibility="collapsed", key="sb_ip_in")
        lc1, lc2 = st.columns(2)
        with lc1:
            if st.button("🔗 Link", key="sb_link_btn", type="secondary"):
                target_ip = sb_ip.strip() or "192.168.4.1"
                ok, info = link_rover_ip_manual(target_ip)
                st.toast(f"Linked {target_ip}!" if ok else f"Unreachable: {info.get('message', '')}", icon="⚡" if ok else "⚠️")
                if ok:
                    st.rerun()
        with lc2:
            if st.button("🛑 STOP", key="sb_estop", type="secondary"):
                set_autonomous_mode(False)
                send_move_command("stop", 0)
                st.rerun()

        if autonomous_mode:
            if st.button("⏸️ Pause Auto-Patrol", key="sb_auto_off", type="primary"):
                set_autonomous_mode(False)
                st.rerun()
        else:
            if st.button("🤖 Start Auto-Patrol", key="sb_auto_on", type="secondary"):
                set_autonomous_mode(True)
                st.rerun()

        st.markdown('<div class="sb-group-lbl">System</div>', unsafe_allow_html=True)
        auto_refresh = st.toggle("🔄 Live Telemetry Sync", value=False, key="sb_live_sync")
        sc1, sc2 = st.columns(2)
        with sc1:
            if st.button("🏠 Info", key="sb_home", type="secondary"):
                st.session_state["active_page"] = "landing"
                st.rerun()
        with sc2:
            if st.button("🚪 Exit", key="sb_exit", type="secondary"):
                st.session_state["authenticated"] = False
                st.session_state["active_page"] = "login"
                st.rerun()

    # =====================================================================
    # WORKSPACE 01: LIVE SENSORS & PRECISION AGRONOMY (ONLY THIS PAGE!)
    # =====================================================================
    # =====================================================================
    # WORKSPACE 01: ULTRA-LIVE SENSORS & AGRONOMY (0.3s FRAGMENT REFRESH)
    # =====================================================================
    if cur_ws == "sensors":
        ws_banner("MODULE 01 // REAL-TIME TELEMETRY", "Live Edge Sensors & Precision Agronomy", f"NET: {rover_mode} · 300ms LIVE STREAM")

        @st.fragment(run_every=0.3)
        def live_telemetry_panel():
            ok_live, live_st = fetch_system_status()
            s_data = (live_st.get("sensors") or {}) if (ok_live and isinstance(live_st, dict)) else sensors
            ag_data = (live_st.get("agronomy") or {}) if (ok_live and isinstance(live_st, dict)) else agronomy

            s_val = int(s_data.get("soil_moisture", soil))
            t_val = float(s_data.get("temperature", temp))
            h_val = float(s_data.get("humidity", hum))
            d_val = float(s_data.get("distance_cm", dist))
            obs_val = bool(s_data.get("obstacle", obstacle))
            upd_val = str(s_data.get("updated_at", updated_at))

            st.caption(f"⚡ Live Sync Active • Last Packet: {upd_val}")

            c1, c2, c3, c4 = st.columns(4, gap="medium")
            s_tag, s_bg, s_fg, s_foot = ("DRY · WATER", "rgba(255,77,0,0.18)", "#ff8552", "Below 35% root target") if s_val < 30 else (("OPTIMAL", "rgba(204,255,0,0.14)", "#ccff00", "Healthy 35%–70% range") if s_val <= 75 else ("WET", "rgba(228,228,231,0.14)", "#e4e4e7", "Pause irrigation"))
            with c1:
                st.markdown(
                    f'<div class="volt-card" style="--vc:#ccff00;">'
                    f'<div><div class="vc-pin">CH-01 • PIN D34</div><div class="vc-name">💧 Soil Moisture</div>'
                    f'<div class="vc-val">{s_val}%</div><span class="vc-tag" style="background:{s_bg};color:{s_fg};">{s_tag}</span>'
                    f'<div class="vc-note">{s_foot}</div></div>{svg_volt_ring(s_val, "#ccff00", f"{s_val}%")}</div>',
                    unsafe_allow_html=True,
                )

            t_tag, t_bg, t_fg, t_foot = ("HEAT ALERT", "rgba(255,46,85,0.20)", "#ff8fa3", "Above 36°C wilt risk") if t_val > 36 else (("IDEAL TEMP", "rgba(204,255,0,0.14)", "#ccff00", "15°C–35°C growth zone") if t_val >= 15 else ("COOL", "rgba(228,228,231,0.14)", "#e4e4e7", "Cool weather"))
            t_pct = min(100.0, max(5.0, (t_val / 50.0) * 100.0))
            with c2:
                st.markdown(
                    f'<div class="volt-card" style="--vc:#ff4d00;">'
                    f'<div><div class="vc-pin">CH-02 • PIN D4</div><div class="vc-name">🌡️ Air Temp</div>'
                    f'<div class="vc-val">{t_val:.1f}°C</div><span class="vc-tag" style="background:{t_bg};color:{t_fg};">{t_tag}</span>'
                    f'<div class="vc-note">{t_foot}</div></div>{svg_volt_ring(t_pct, "#ff4d00", f"{t_val:.0f}°")}</div>',
                    unsafe_allow_html=True,
                )

            h_tag, h_bg, h_fg, h_foot = ("SPORE RISK", "rgba(255,46,85,0.20)", "#ff8fa3", "Above 78% fungal risk") if h_val > 78 else (("DRY AIR", "rgba(255,77,0,0.18)", "#ff8552", "Below 35% dry air") if h_val < 35 else ("BALANCED", "rgba(228,228,231,0.14)", "#e4e4e7", "Healthy 35%–78% RH"))
            with c3:
                st.markdown(
                    f'<div class="volt-card" style="--vc:#e4e4e7;">'
                    f'<div><div class="vc-pin">CH-03 • PIN D4</div><div class="vc-name">🌫️ Air Humidity</div>'
                    f'<div class="vc-val">{h_val:.1f}%</div><span class="vc-tag" style="background:{h_bg};color:{h_fg};">{h_tag}</span>'
                    f'<div class="vc-note">{h_foot}</div></div>{svg_volt_ring(h_val, "#e4e4e7", f"{h_val:.0f}%")}</div>',
                    unsafe_allow_html=True,
                )

            d_disp = "CLEAR" if d_val >= 900 else f"{d_val:.0f}cm"
            o_tag, o_bg, o_fg, o_foot = ("OBSTACLE!", "rgba(255,46,85,0.22)", "#ff8fa3", "Edge failsafe active") if obs_val else ("PATH CLEAR", "rgba(204,255,0,0.14)", "#ccff00", "25 cm auto-stop ready")
            d_pct = 100.0 if d_val >= 900 else min(100.0, max(6.0, (min(d_val, 200.0) / 200.0) * 100.0))
            d_col = "#ff2e55" if obs_val else "#ccff00"
            with c4:
                st.markdown(
                    f'<div class="volt-card" style="--vc:{d_col};">'
                    f'<div><div class="vc-pin">CH-04 • D18/D19</div><div class="vc-name">📡 Front Sonar</div>'
                    f'<div class="vc-val">{d_disp}</div><span class="vc-tag" style="background:{o_bg};color:{o_fg};">{o_tag}</span>'
                    f'<div class="vc-note">{o_foot}</div></div>{svg_volt_ring(d_pct, d_col, ">2m" if d_val >= 900 else f"{d_val:.0f}")}</div>',
                    unsafe_allow_html=True,
                )

            st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)

            p1, p2, p3 = st.columns(3, gap="medium")
            with p1:
                st.markdown(
                    f'<div class="agro-tile" style="--ac:#ccff00;">'
                    f'<div class="at-k">🌿 Vapor Pressure Deficit (VPD)</div>'
                    f'<div class="at-v">{ag_data.get("vpd_kpa", 0.0)} kPa</div>'
                    f'<div class="at-s">{html.escape(str(ag_data.get("vpd_status", "")))}</div></div>',
                    unsafe_allow_html=True,
                )
            with p2:
                st.markdown(
                    f'<div class="agro-tile" style="--ac:#ff4d00;">'
                    f'<div class="at-k">💦 Dew Point &amp; Leaf Wetness</div>'
                    f'<div class="at-v">{ag_data.get("dew_point_c", 0.0)}°C <span style="font-size:15px;color:#8b8f9c;">(Δ{ag_data.get("dew_spread_c", 0.0)}°C)</span></div>'
                    f'<div class="at-s">{html.escape(str(ag_data.get("wetness_label", "")))}</div></div>',
                    unsafe_allow_html=True,
                )
            with p3:
                st.markdown(
                    f'<div class="agro-tile" style="--ac:#e4e4e7;">'
                    f'<div class="at-k">🚿 Smart Irrigation Estimator</div>'
                    f'<div class="at-v">{ag_data.get("irrigation_ml", 0)} mL <span style="font-size:15px;color:#8b8f9c;">/ plant</span></div>'
                    f'<div class="at-s">{html.escape(str(ag_data.get("irrigation_note", "")))}</div></div>',
                    unsafe_allow_html=True,
                )

        live_telemetry_panel()

        with st.container(border=True):
            st.markdown('<div style="font-family:\'Sora\',sans-serif;font-size:16px;font-weight:700;margin-bottom:10px;">Live ESP32 Hardware Registers</div>', unsafe_allow_html=True)
            hw_df = pd.DataFrame([
                {"Subsystem": "ESP32 DevKit Link", "GPIO / Endpoint": active_endpoint, "Live State": "Connected" if robot_connected else "Offline Standby"},
                {"Subsystem": "Front Radar Servo", "GPIO / Endpoint": "GPIO D25", "Live State": f"{radar_servo_deg}° ({'Left' if radar_servo_deg > 110 else ('Right' if radar_servo_deg < 70 else 'Center')})"},
                {"Subsystem": "Soil Dipper Servo", "GPIO / Endpoint": "GPIO D13", "Live State": f"{soil_servo_deg}° ({'Dipped in Soil' if soil_servo_deg >= 60 else 'Raised Travel'})"},
                {"Subsystem": "4WD Motor Driver", "GPIO / Endpoint": "L298N (D32 / D33)", "Live State": f"Command: {active_cmd.upper()} | PWM: {active_speed}/255"},
                {"Subsystem": "Polyphonic Buzzer", "GPIO / Endpoint": "GPIO D5", "Live State": f"Last Pattern: {last_audio}"},
            ])
            st.dataframe(hw_df, use_container_width=True, hide_index=True)

    # =====================================================================
    # WORKSPACE 02: ROVER PILOT & 2D TRAJECTORY PIN MAP (ONLY THIS PAGE!)
    # =====================================================================
    elif cur_ws == "control":
        ws_banner("MODULE 02 // KINEMATICS & ODOMETRY", "4WD Rover Pilot & Live 2D Field Map", f"STAGE: {auto_stage} · DRIVE: {active_cmd.upper()}")

        ctrl_col, map_col = st.columns([0.92, 1.58], gap="large")
        with ctrl_col:
            with st.container(border=True):
                st.markdown('<div style="font-family:\'Sora\',sans-serif;font-size:16px;font-weight:700;margin-bottom:8px;">4WD Manual Drive Pad</div>', unsafe_allow_html=True)
                safe_speed = min(255, max(150, active_speed))
                speed_val = st.slider("Motor Torque Speed (PWM 150–255)", 150, 255, safe_speed, 5)

                r1a, r1b, r1c = st.columns(3)
                with r1b:
                    if st.button("▲ FWD", key="btn_fwd", type="secondary"):
                        send_move_command("forward", speed_val)
                        st.rerun()
                r2a, r2b, r2c = st.columns(3)
                with r2a:
                    if st.button("◀ LEFT", key="btn_left", type="secondary"):
                        send_move_command("left", speed_val)
                        st.rerun()
                with r2b:
                    if st.button("■ STOP", key="btn_stop", type="primary"):
                        send_move_command("stop", speed_val)
                        st.rerun()
                with r2c:
                    if st.button("▶ RIGHT", key="btn_right", type="secondary"):
                        send_move_command("right", speed_val)
                        st.rerun()
                r3a, r3b, r3c = st.columns(3)
                with r3b:
                    if st.button("▼ BACK", key="btn_back", type="secondary"):
                        send_move_command("backward", speed_val)
                        st.rerun()

                st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
                vc1, vc2 = st.columns([2.7, 1.1])
                with vc1:
                    voice_cmd = st.text_input("Voice / Text Command", placeholder="forward, left, auto, scan, stop", label_visibility="collapsed")
                with vc2:
                    if st.button("▶ Exec", key="btn_voice", type="primary"):
                        if voice_cmd:
                            st.toast(parse_voice_or_text_command(voice_cmd, speed_val), icon="⚡")
                            time.sleep(0.2)
                            st.rerun()

            st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)

            with st.container(border=True):
                st.markdown('<div style="font-family:\'Sora\',sans-serif;font-size:16px;font-weight:700;margin-bottom:8px;">Polyphonic Buzzer Codes (Pin D5)</div>', unsafe_allow_html=True)
                au1, au2 = st.columns(2)
                with au1:
                    if st.button("🎵 Mission Start", key="au_start", type="secondary"):
                        trigger_audio_signature("start")
                        st.toast("Mission Start Chime sent", icon="🎵")
                    if st.button("⚠️ Obstacle Detour", key="au_detour", type="secondary"):
                        trigger_audio_signature("detour")
                        st.toast("Obstacle Detour Tone sent", icon="⚠️")
                with au2:
                    if st.button("🌱 Soil Done Chirp", key="au_soil", type="secondary"):
                        trigger_audio_signature("soil")
                        st.toast("Soil Probe Chirp sent", icon="🌱")
                    if st.button("🚨 Blight SOS", key="au_sos", type="secondary"):
                        trigger_audio_signature("sos")
                        st.toast("Severe Blight SOS sent", icon="🚨")

        with map_col:
            with st.container(border=True):
                mh1, mh2 = st.columns([3.2, 1.0])
                with mh1:
                    st.markdown('<div style="font-family:\'Sora\',sans-serif;font-size:16px;font-weight:700;padding-top:6px;">Live 2D Farm Trajectory &amp; Disease Pin Map</div>', unsafe_allow_html=True)
                with mh2:
                    if st.button("🧭 Zero (0,0)", key="btn_zero_map", type="secondary"):
                        reset_field_map()
                        st.toast("Map reset to (0, 0)!", icon="🧭")
                        st.rerun()

                render_2d_field_map_canvas(pose, trajectory, field_pins, radar_servo_deg, obstacle, active_cmd)

                mp1, mp2, mp3, mp4 = st.columns(4)
                mp1.metric("X Position", f"{pose.get('x_cm', 0.0)} cm")
                mp2.metric("Y Position", f"{pose.get('y_cm', 0.0)} cm")
                mp3.metric("Heading", f"{pose.get('heading_deg', 90.0)}°")
                mp4.metric("Distance", f"{round(float(pose.get('total_dist_cm', 0.0)) / 100.0, 2)} m")

    # =====================================================================
    # WORKSPACE 03: LEAF SCAN & PATHOLOGY LAB (ONLY THIS PAGE!)
    # =====================================================================
    elif cur_ws == "pathology":
        ws_banner("MODULE 03 // COMPUTER VISION LAB", "Leaf Vision Scanner & Plant Pathology", "OPENCV GRAD-CAM • RANDOM FOREST • OLLAMA")

        scan_col, report_col = st.columns([1.12, 1.48], gap="large")
        with scan_col:
            with st.container(border=True):
                st.markdown('<div style="font-family:\'Sora\',sans-serif;font-size:16px;font-weight:700;margin-bottom:8px;">1. Live ESP32-CAM Studio</div>', unsafe_allow_html=True)
                cam_ip = st.text_input("ESP32-CAM Static IP", value="192.168.4.3", key="esp_cam_ip_box")

                cb1, cb2 = st.columns(2, gap="small")
                with cb1:
                    if st.button("📹 1. Live Cam", key="btn_open_live_cam", type="secondary"):
                        st.session_state["cam_live_open"] = True
                        st.session_state["stream_nonce"] = int(time.time() * 1000)
                        st.rerun()
                with cb2:
                    if st.button("📸 2. Click Photo", key="btn_click_photo", type="primary"):
                        st.session_state["cam_live_open"] = False
                        clean_ip = cam_ip.strip()
                        try:
                            try:
                                requests.get(f"http://{clean_ip}/stop", timeout=1.0)
                            except Exception:
                                pass
                            r = requests.get(f"http://{clean_ip}/snap", timeout=6.0)
                            if r.status_code == 200 and len(r.content) > 500:
                                st.session_state["captured_leaf_bytes"] = r.content
                                st.session_state["scan_notice"] = "Photo Clicked! Now click '3. Run AI Diagnosis'."
                                st.rerun()
                            else:
                                st.error(f"Camera snap failed (HTTP {r.status_code}).")
                        except Exception as e:
                            st.error(f"ESP32-CAM ({clean_ip}) unreachable: {e}")

                if st.session_state["cam_live_open"]:
                    nonce = st.session_state["stream_nonce"]
                    clean_cam_ip = html.escape(cam_ip.strip())
                    st.markdown(
                        f'<div style="border:2px solid #ccff00; border-radius:14px; padding:10px; background:#090a0f; margin:10px 0;">'
                        f'<div style="display:flex; justify-content:space-between; color:#ccff00; font-family:\'JetBrains Mono\',monospace; font-size:11px; font-weight:700; margin-bottom:6px;">'
                        f'<span>● LIVE ESP32-CAM VIEWFINDER</span><span>{clean_cam_ip}</span>'
                        f'</div>'
                        f'<img src="http://{clean_cam_ip}/stream?t={nonce}" style="width:100%; min-height:290px; object-fit:cover; border-radius:10px; display:block; background:#050608;" />'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    if st.button("⏹ Close Live Cam", key="btn_close_live_cam", type="secondary"):
                        try:
                            requests.get(f"http://{cam_ip.strip()}/stop", timeout=1.0)
                        except Exception:
                            pass
                        st.session_state["cam_live_open"] = False
                        st.rerun()
                elif st.session_state["captured_leaf_bytes"] is not None:
                    st.image(
                        st.session_state["captured_leaf_bytes"],
                        caption="Captured Leaf Frame",
                        use_container_width=True,
                    )

                safe_demo_soil = min(95, max(5, soil))
                safe_demo_temp = min(42.0, max(12.0, float(temp)))
                safe_demo_hum = min(98.0, max(25.0, float(hum)))

                with st.expander("🎛️ Sensor Fusion Values", expanded=False):
                    demo_soil = st.slider("Soil Moisture %", 5, 95, safe_demo_soil)
                    demo_temp = st.slider("Air Temp (°C)", 12.0, 42.0, safe_demo_temp, 0.5)
                    demo_hum = st.slider("Air Humidity %", 25.0, 98.0, safe_demo_hum, 1.0)

                if st.button(
                    "⚡ 3. Run AI Diagnosis",
                    key="btn_run_cam_ai",
                    type="primary",
                    disabled=(st.session_state["captured_leaf_bytes"] is None),
                ):
                    with st.spinner("Running Grad-CAM Vision -> Random Forest ML -> Agronomist Protocol..."):
                        try:
                            files = {"file": ("esp32_cam_leaf.jpg", st.session_state["captured_leaf_bytes"], "image/jpeg")}
                            form_data = {
                                "soil": str(demo_soil),
                                "temp": str(demo_temp),
                                "humidity": str(demo_hum),
                                "source": "ESP32-CAM Live Studio",
                            }
                            res = requests.post(f"{BACKEND_URL}/api/predict", files=files, data=form_data, timeout=120)
                            if res.status_code == 200:
                                st.session_state["cam_live_open"] = False
                                st.session_state["scan_notice"] = "Complete Plant Diagnosis & 2D Pin Logged!"
                                st.rerun()
                            else:
                                st.error(f"Backend error ({res.status_code}): {res.text}")
                        except Exception as e:
                            st.error(f"Inference error: {e}")

                st.markdown('<div style="height:6px;"></div>', unsafe_allow_html=True)
                uploaded_leaf = st.file_uploader("Upload Leaf Image (JPG / PNG)", type=["jpg", "jpeg", "png"])
                if uploaded_leaf is not None:
                    if st.button("⚡ Diagnose Uploaded Leaf", key="btn_scan", type="secondary"):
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
                                    st.session_state["scan_notice"] = "Complete Plant Diagnosis & 2D Pin Logged!"
                                    st.rerun()
                                else:
                                    st.error(f"Backend error ({res.status_code}): {res.text}")
                            except Exception as e:
                                st.error(f"Inference error: {e}")

        with report_col:
            with st.container(border=True):
                has_pred = isinstance(prediction, dict) and bool(prediction)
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
                    px = prediction.get("coord_x_cm", pose.get("x_cm", 0.0))
                    py = prediction.get("coord_y_cm", pose.get("y_cm", 0.0))

                    h_pct = float(prediction.get("healthy_area_pct", 0.0))
                    c_pct = float(prediction.get("chlorotic_area_pct", 0.0))
                    d_pct = float(prediction.get("diseased_area_pct", 0.0))
                    surf_method = html.escape(str(prediction.get("surface_method", "CV Analysis")))

                    symptoms_html = html.escape(str(prediction.get("symptoms", ""))).replace("\n", "<br>")
                    remedy_html = html.escape(str(prediction.get("treatment", ""))).replace("\n", "<br>")
                    probs = prediction.get("class_probabilities") or {}
                    env_risk = prediction.get("env_risk") or {}
                    active_agro = prediction.get("agronomy") if isinstance(prediction.get("agronomy"), dict) else agronomy

                    pred_sick = bool(prediction.get("is_diseased"))
                    badge_bg = "rgba(255,46,85,0.22)" if pred_sick else "rgba(204,255,0,0.16)"
                    badge_fg = "#ff8fa3" if pred_sick else "#ccff00"

                    orig_url = safe_upload_url(camera_state.get("latest_image") or prediction.get("latest_image"), cache_tag)
                    heat_url = safe_upload_url(prediction.get("heatmap_image") or camera_state.get("latest_heatmap"), cache_tag)

                    st.markdown(
                        f'<div class="diag-head-box">'
                        f'<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">'
                        f'<div><div class="diag-title">🌿 {disease}</div>'
                        f'<div class="pill-row">'
                        f'<span class="meta-chip">⚡ {arch_txt}</span>'
                        f'<span class="meta-chip">📷 {src_lbl}</span>'
                        f'<span class="meta-chip">📍 Pin ({px}cm, {py}cm)</span>'
                        f'<span class="meta-chip">🧠 {llm_eng}</span>'
                        f'</div></div>'
                        f'<span style="background:{badge_bg};color:{badge_fg};padding:6px 15px;border-radius:999px;font-family:\'JetBrains Mono\',monospace;font-size:11.5px;font-weight:700;">{status_txt}</span>'
                        f'</div></div>',
                        unsafe_allow_html=True,
                    )

                    conf_note = "High model certainty" if conf_num >= 85 else ("Moderate certainty" if conf_num >= 60 else "Capture closer image")
                    sev_color = "#ff8fa3" if any(k in sev.lower() for k in ("severe", "high", "critical")) else ("#ff8552" if "mod" in sev.lower() else "#ccff00")
                    sev_note = "SOS alarm & pause active" if any(k in sev.lower() for k in ("severe", "high", "critical")) else "Monitor over 24–48h"
                    act_note = "Rover paused + SOS buzzer" if ("PAUSE" in action_note or "SOS" in action_note) else "Continue row patrol"

                    st.markdown(
                        f'<div class="kpi-4">'
                        f'<div class="kpi-box"><div class="kb-l">RF Confidence</div><div class="kb-v" style="color:#ccff00;">{conf}</div><div class="kb-s">{conf_note}</div></div>'
                        f'<div class="kpi-box"><div class="kb-l">Pathology Severity</div><div class="kb-v" style="color:{sev_color};">{sev}</div><div class="kb-s">{sev_note}</div></div>'
                        f'<div class="kpi-box"><div class="kb-l">Rover Action</div><div class="kb-v" style="font-size:12px;">{action_note}</div><div class="kb-s">{act_note}</div></div>'
                        f'<div class="kpi-box"><div class="kb-l">Fused Climate</div><div class="kb-v" style="font-size:14px;color:#ff8552;">{soil_used}% · {temp_used}°C · {humid_used}%</div><div class="kb-s">Soil · Temp · RH</div></div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

                    v_col, m_col = st.columns([1.06, 1.0], gap="medium")
                    with v_col:
                        ic1, ic2 = st.columns(2, gap="small")
                        with ic1:
                            if orig_url:
                                st.image(orig_url, caption="1. Captured / Uploaded Leaf", use_container_width=True)
                        with ic2:
                            if heat_url:
                                st.image(heat_url, caption="2. Grad-CAM Lesion Map", use_container_width=True)

                    with m_col:
                        st.markdown(
                            f'<div class="meter-box">'
                            f'<div class="mb-t">Leaf Surface Tissue Breakdown ({surf_method})</div>'
                            f'<div class="mb-r">'
                            f'<span style="color:#ccff00;font-weight:700;">● Healthy {h_pct:.1f}%</span>'
                            f'<span style="color:#ff8552;font-weight:700;">● Stress {c_pct:.1f}%</span>'
                            f'<span style="color:#ff2e55;font-weight:700;">● Lesion {d_pct:.1f}%</span>'
                            f'</div>'
                            f'<div class="mb-rail" style="height:10px;display:flex;">'
                            f'<div style="width:{min(100,max(0,h_pct))}%;background:#ccff00;height:100%;"></div>'
                            f'<div style="width:{min(100,max(0,c_pct))}%;background:#ff4d00;height:100%;"></div>'
                            f'<div style="width:{min(100,max(0,d_pct))}%;background:#ff2e55;height:100%;"></div>'
                            f'</div></div>',
                            unsafe_allow_html=True,
                        )

                        if isinstance(probs, dict) and probs:
                            bars_html = ""
                            for pk, pv in probs.items():
                                pv_f = min(100.0, max(0.0, float(pv)))
                                plbl = html.escape(pk.replace("_", " ").title())
                                bcol = "linear-gradient(90deg,#ff2e55,#ff4d00,#ff2e55)" if ("fung" in pk.lower() or "blight" in pk.lower()) else ("linear-gradient(90deg,#ff4d00,#ff9500,#ff4d00)" if "stress" in pk.lower() else "linear-gradient(90deg,#ccff00,#88ff00,#ccff00)")
                                bars_html += (
                                    f'<div style="margin-bottom:7px;">'
                                    f'<div class="mb-r"><span>{plbl}</span><b>{pv_f:.1f}%</b></div>'
                                    f'<div class="mb-rail"><div class="mb-fill" style="width:{pv_f}%;background:{bcol};"></div></div>'
                                    f'</div>'
                                )
                            st.markdown(f'<div class="meter-box"><div class="mb-t">Random Forest Class Probabilities</div>{bars_html}</div>', unsafe_allow_html=True)
                        elif isinstance(env_risk, dict) and env_risk:
                            bars_html = ""
                            for key, title, grad_mid in (
                                ("soil", "Root Moisture Stress", "linear-gradient(90deg,#ccff00,#e4e4e7,#ccff00)"),
                                ("humidity", "Fungal Spore Humidity Risk", "linear-gradient(90deg,#ff4d00,#ff8552,#ff4d00)"),
                                ("temperature", "Thermal Canopy Stress", "linear-gradient(90deg,#f59e0b,#ff4d00,#f59e0b)"),
                            ):
                                info = env_risk.get(key, {})
                                pct = min(100, max(0, int(info.get("pct", 0))))
                                lbl = html.escape(str(info.get("label", "")))
                                bcol = "linear-gradient(90deg,#ff2e55,#ff4d00,#ff2e55)" if pct >= 75 else (grad_mid if pct >= 45 else "linear-gradient(90deg,#ccff00,#88ff00,#ccff00)")
                                bars_html += (
                                    f'<div style="margin-bottom:7px;">'
                                    f'<div class="mb-r"><span>{title} · {lbl}</span><b>{pct}%</b></div>'
                                    f'<div class="mb-rail"><div class="mb-fill" style="width:{pct}%;background:{bcol};"></div></div>'
                                    f'</div>'
                                )
                            st.markdown(f'<div class="meter-box"><div class="mb-t">Environmental Risk Drivers</div>{bars_html}</div>', unsafe_allow_html=True)

                    preventive_html = build_preventive_plan(pred_sick, sev, active_agro)
                    g1, g2, g3 = st.columns(3, gap="medium")
                    with g1:
                        st.markdown(
                            f'<div class="advice-box" style="border-top:3px solid #e4e4e7;">'
                            f'<div class="ab-h" style="color:#ffffff;">🔬 Visual &amp; Sensor Findings</div>'
                            f'{symptoms_html}</div>',
                            unsafe_allow_html=True,
                        )
                    with g2:
                        st.markdown(
                            f'<div class="advice-box" style="border-top:3px solid #ccff00;">'
                            f'<div class="ab-h" style="color:#ccff00;">💊 Step-by-Step Treatment</div>'
                            f'{remedy_html}</div>',
                            unsafe_allow_html=True,
                        )
                    with g3:
                        st.markdown(
                            f'<div class="advice-box" style="border-top:3px solid #ff4d00;">'
                            f'<div class="ab-h" style="color:#ff8552;">🛡️ Irrigation &amp; Patrol Plan</div>'
                            f'{preventive_html}</div>',
                            unsafe_allow_html=True,
                        )
                else:
                    st.markdown(
                        '<div style="text-align:center;padding:68px 24px;border:1.5px dashed rgba(204,255,0,0.32);border-radius:16px;background:#0d0f14;">'
                        '<div style="font-size:44px;margin-bottom:8px;">🔬</div>'
                        '<div style="font-family:\'Sora\',sans-serif;font-size:19px;font-weight:700;color:#ffffff;">Vision &amp; Pathology Lab Ready</div>'
                        '<div style="font-size:13.5px;color:#8b8f9c;margin-top:6px;">Click <b>1. Live Cam</b> on the left to preview, <b>2. Click Photo</b> to snap, and <b>3. Run AI Diagnosis</b> to generate Grad-CAM lesion maps &amp; treatment protocols.</div>'
                        '</div>',
                        unsafe_allow_html=True,
                    )

    # =====================================================================
    # WORKSPACE 04: TALKING ANIMATED AI ROBOT CO-PILOT (ONLY THIS PAGE!)
    # =====================================================================
    elif cur_ws == "copilot":
        active_llm = str(state.get("active_ollama_model", "qwen3.5:4b")).upper()
        ws_banner(
            "MODULE 04 // INTERACTIVE VOICE AGENT",
            "TERRA-BOT — Talking AI Agronomist Robot",
            f"LOCAL OLLAMA {active_llm} + LIVE WEB SEARCH + VOICE",
        )

        robo_col, chat_col = st.columns([1.0, 1.35], gap="large")
        latest_reply = copilot_chat[-1].get("a", "") if copilot_chat else ""
        should_auto_speak = bool(st.session_state.pop("robot_auto_speak", False))

        with robo_col:
            render_talking_robot_stage(latest_reply, should_auto_speak, soil, temp, hum)

        with chat_col:
            with st.container(border=True):
                latest_dis = prediction.get("disease", "No leaf scanned yet") if isinstance(prediction, dict) else "No leaf scanned yet"
                st.markdown(
                    f'<div style="background:rgba(204,255,0,0.08);border:1px solid rgba(204,255,0,0.28);border-radius:12px;'
                    f'padding:10px 14px;margin-bottom:10px;font-size:12.5px;color:#e4e4e7;">'
                    f'<b style="color:#ccff00;">Live Neural Context:</b> Soil <b>{soil}%</b> · Temp <b>{temp:.1f}°C</b> · RH <b>{hum:.0f}%</b> · '
                    f'VPD <b>{agronomy.get("vpd_kpa", 0.0)} kPa</b> · Dose <b>{agronomy.get("irrigation_ml", 0)} mL</b> · '
                    f'Leaf: <b style="color:#ff8552;">{html.escape(str(latest_dis))}</b>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                web_mode_choice = st.radio(
                    "Real-Time Web Search Mode",
                    ["Auto (Smart)", "Always Live Web", "100% Offline Only"],
                    horizontal=True,
                    key="copilot_web_mode",
                )
                web_mode_map = {
                    "Auto (Smart)": "auto",
                    "Always Live Web": "always",
                    "100% Offline Only": "off",
                }
                selected_web_mode = web_mode_map[web_mode_choice]

                qp1, qp2 = st.columns(2)
                preset_q = None
                with qp1:
                    if st.button("💊 Kaun si dawai dalun?", key="qp_1", type="secondary"):
                        preset_q = "Is patte ke diagnosis aur VPD ke hisaab se kaun si dawai aur care karni chahiye?"
                    if st.button("🌦️ Aaj ka mausam & barish?", key="qp_3", type="secondary"):
                        preset_q = "Aaj ka live mausam aur barish ka chance kya hai, kya aaj khet mein sinchai ya spray karna sahi rahega?"
                with qp2:
                    if st.button("💧 Sinchai kab karein?", key="qp_2", type="secondary"):
                        preset_q = "Abhi ke soil moisture, VPD aur dew point ke hisaab se sinchai kab aur kitni karni chahiye?"
                    if st.button("🌾 Latest mandi bhav / yojana", key="qp_4", type="secondary"):
                        preset_q = "Madhya Pradesh mein gehu aur dhan ka latest MSP aur mandi rate kya chal raha hai?"

                st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)

                cq1, cq2 = st.columns([3.4, 1.1])
                with cq1:
                    user_q = st.text_input("Talk to TERRA-BOT", placeholder="Ask sensors, mausam, mandi bhav, or crop care...", label_visibility="collapsed")
                with cq2:
                    ask_clicked = st.button("⚡ Ask Bot", key="btn_ask_copilot", type="primary")

                final_q = preset_q or (user_q.strip() if ask_clicked else "")
                if final_q:
                    with st.spinner("TERRA-BOT syncing Live Telemetry + Web Search + Local Ollama..."):
                        ok, resp = ask_local_copilot(final_q, web_mode=selected_web_mode)
                        if ok:
                            st.session_state["robot_auto_speak"] = True
                            st.rerun()
                        else:
                            st.error(f"Co-Pilot error: {resp.get('error', 'Failed')}")

                st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)

                if copilot_chat:
                    for item in reversed(copilot_chat[-5:]):
                        q_esc = html.escape(str(item.get("q", "")))
                        a_esc = html.escape(str(item.get("a", ""))).replace("\n", "<br>")
                        eng_esc = html.escape(str(item.get("engine", "")))
                        ts_esc = html.escape(str(item.get("ts", "")))
                        srcs = item.get("sources") or []
                        src_html = (
                            f'<div class="rm-m" style="color:#ccff00;">🌐 Sources: {html.escape(" | ".join(str(s)[:65] for s in srcs[:2]))}</div>'
                            if srcs else ""
                        )
                        st.markdown(
                            f'<div class="robo-msg">'
                            f'<div class="rm-q">🧑‍🌾 You: {q_esc}</div>'
                            f'<div class="rm-a">🤖 TERRA-BOT: {a_esc}</div>'
                            f'{src_html}'
                            f'<div class="rm-m">⚡ {eng_esc} • {ts_esc}</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                else:
                    st.markdown(
                        '<div style="text-align:center;padding:34px 18px;border:1px dashed rgba(255,255,255,0.16);border-radius:14px;color:#8b8f9c;font-size:13px;">'
                        'Click a quick prompt or ask about live sensors, aaj ka mausam, ya mandi rate — TERRA-BOT will answer and speak live.'
                        '</div>',
                        unsafe_allow_html=True,
                    )

    # =====================================================================
    # WORKSPACE 05: FIELD LOGS & PRINTABLE FARM HEALTH CERTIFICATE (ONLY THIS PAGE!)
    # =====================================================================
    elif cur_ws == "logs":
        ws_banner("MODULE 05 // AUDIT & EXPORT", "Session Field Logs & Health Certificate", "CSV AUDIT • PRINTABLE HTML/PDF")

        total_scans = len(scan_history)
        infected_cnt = sum(1 for p in field_pins if p.get("is_diseased"))
        healthy_cnt = max(0, total_scans - infected_cnt)
        dist_m = round(float(pose.get("total_dist_cm", 0.0)) / 100.0, 2)

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Plants Screened", total_scans)
        k2.metric("Healthy Plants", healthy_cnt)
        k3.metric("Infected Alerts", infected_cnt)
        k4.metric("Distance Patrolled", f"{dist_m} m")

        st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)

        with st.container(border=True):
            if scan_history:
                df = pd.DataFrame(scan_history)
                st.dataframe(df, use_container_width=True, hide_index=True)

                dl1, dl2, dl3 = st.columns([1.6, 1.3, 1.0])
                with dl1:
                    cert_html = fetch_printable_certificate_html()
                    st.download_button(
                        label="📄 Download Farm Health Certificate (HTML/PDF)",
                        data=cert_html.encode("utf-8"),
                        file_name="TERRAGENESIS_Farm_Health_Certificate.html",
                        mime="text/html",
                    )
                with dl2:
                    st.download_button(
                        label="📥 Export Session CSV Log",
                        data=df.to_csv(index=False).encode("utf-8"),
                        file_name="TERRAGENESIS_Audit_Log.csv",
                        mime="text/csv",
                    )
                with dl3:
                    if st.button("🗑️ Clear History", key="btn_clear_hist", type="secondary"):
                        clear_scan_history()
                        st.rerun()
            else:
                dl_a, dl_b = st.columns([1.6, 2.4])
                with dl_a:
                    cert_html = fetch_printable_certificate_html()
                    st.download_button(
                        label="📄 Download Telemetry Certificate",
                        data=cert_html.encode("utf-8"),
                        file_name="TERRAGENESIS_Farm_Health_Certificate.html",
                        mime="text/html",
                    )
                with dl_b:
                    st.info("Scan a leaf inside '03 // Leaf Scan & Pathology' to populate the audit table and embed leaf + Grad-CAM images in your certificate.")

    if auto_refresh and not st.session_state.get("cam_live_open", False):
        time.sleep(0.5)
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