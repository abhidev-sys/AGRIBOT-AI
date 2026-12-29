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
    page_title="TERRAGENESIS AI — Autonomous Bio-Rover & Local AI Studio",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================================
# SESSION NAVIGATION & AUTH STATE
# Pages: "landing" -> "login" -> "dashboard"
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
# GLOBAL BIO-HELIX ARCHITECTURAL THEME & FULL MOTION ENGINE
# =========================================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700;800&display=swap');

:root {
--bg-carbon: #090b10;
--panel-bg: rgba(14, 18, 28, 0.84);
--panel-sub: rgba(10, 13, 21, 0.88);
--border-dim: rgba(255, 255, 255, 0.09);
--emerald: #22c55e;
--emerald-hi: #4ade80;
--amber: #f59e0b;
--amber-hi: #fbbf24;
--sky: #38bdf8;
--rose: #f43f5e;
--text-main: #f8fafc;
--text-sub: #cbd5e1;
--text-muted: #94a3b8;
}

.stApp {
background-color: var(--bg-carbon);
background-image:
radial-gradient(ellipse 65% 48% at 12% 8%, rgba(34, 197, 94, 0.15) 0%, transparent 60%),
radial-gradient(ellipse 55% 45% at 88% 12%, rgba(245, 158, 11, 0.12) 0%, transparent 60%),
radial-gradient(ellipse 65% 50% at 50% 94%, rgba(56, 189, 248, 0.12) 0%, transparent 60%),
radial-gradient(rgba(255, 255, 255, 0.06) 1px, transparent 1px);
background-size: 100% 100%, 100% 100%, 100% 100%, 26px 26px;
animation: dotMatrixShift 28s linear infinite;
color: var(--text-main);
font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container {
padding-top: 0.75rem !important;
padding-bottom: 2.2rem !important;
max-width: 1600px;
}

@keyframes dotMatrixShift {
0% { background-position: 0 0, 0 0, 0 0, 0 0; }
100% { background-position: 0 0, 0 0, 0 0, 26px 26px; }
}
@keyframes cardEnter {
0% { opacity: 0; transform: translateY(16px) scale(0.985); }
100% { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes floatSlow {
0%, 100% { transform: translateY(0px); }
50% { transform: translateY(-7px); }
}
@keyframes statusPulse {
0%, 100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.75); }
50% { transform: scale(1.18); box-shadow: 0 0 0 8px rgba(34, 197, 94, 0); }
}
@keyframes waveFlow {
0% { stroke-dashoffset: 120; }
100% { stroke-dashoffset: 0; }
}
@keyframes shimmerTrack {
0% { background-position: 0% 50%; }
100% { background-position: 200% 50%; }
}
@keyframes dangerPulse {
0%, 100% { box-shadow: 0 0 0 0 rgba(244, 63, 94, 0.25); }
50% { box-shadow: 0 0 22px 2px rgba(244, 63, 94, 0.55); }
}
@keyframes sonarSweep {
0% { opacity: 0.75; transform: scale(0.82); }
100% { opacity: 0; transform: scale(1.42); }
}
@keyframes wheelSpinFwd {
0% { stroke-dashoffset: 16; }
100% { stroke-dashoffset: 0; }
}
@keyframes wheelSpinRev {
0% { stroke-dashoffset: 0; }
100% { stroke-dashoffset: 16; }
}
@keyframes dnaNodeGlow {
0%, 100% { opacity: 0.55; r: 4.2; }
50% { opacity: 1; r: 6.2; }
}
@keyframes dnaRungPulse {
0%, 100% { stroke-opacity: 0.28; }
50% { stroke-opacity: 0.92; }
}
@keyframes dnaSpinIcon {
0% { transform: rotate(0deg); }
100% { transform: rotate(360deg); }
}

.wheel-fwd { stroke-dasharray: 4 4; animation: wheelSpinFwd 0.42s linear infinite; }
.wheel-rev { stroke-dasharray: 4 4; animation: wheelSpinRev 0.42s linear infinite; }
.sonar-ring { transform-origin: 160px 42px; animation: sonarSweep 2s ease-out infinite; }
.wave-line { stroke-dasharray: 8 4; animation: waveFlow 3s linear infinite; }
.dna-node-a { animation: dnaNodeGlow 2.2s ease-in-out infinite; }
.dna-node-b { animation: dnaNodeGlow 2.2s ease-in-out 1.1s infinite; }
.dna-rung { animation: dnaRungPulse 2.4s ease-in-out infinite; }

/* --- Landing Page Styles --- */
.nav-shell {
background: rgba(13, 17, 27, 0.88);
border: 1px solid rgba(255, 255, 255, 0.10);
border-radius: 16px;
padding: 11px 20px;
margin-bottom: 16px;
backdrop-filter: blur(18px);
display: flex;
justify-content: space-between;
align-items: center;
flex-wrap: wrap;
gap: 12px;
animation: cardEnter 0.4s ease-out;
}
.hero-box {
background: linear-gradient(140deg, rgba(14, 19, 31, 0.94), rgba(18, 26, 42, 0.90));
border: 1px solid rgba(74, 222, 128, 0.24);
border-radius: 22px;
padding: 32px 34px;
margin-bottom: 16px;
box-shadow: 0 20px 50px rgba(0, 0, 0, 0.48), inset 0 0 36px rgba(34, 197, 94, 0.05);
animation: cardEnter 0.55s cubic-bezier(0.22, 1, 0.36, 1);
}
.hero-eyebrow {
display: inline-flex;
align-items: center;
gap: 8px;
font-family: 'JetBrains Mono', monospace;
font-size: 11px;
font-weight: 700;
color: #86efac;
background: rgba(34, 197, 94, 0.12);
border: 1px solid rgba(34, 197, 94, 0.38);
padding: 5px 13px;
border-radius: 999px;
margin-bottom: 14px;
}
.hero-h1 {
font-size: 36px;
font-weight: 800;
line-height: 1.16;
letter-spacing: -0.7px;
color: #ffffff;
margin-bottom: 12px;
}
.hero-h1 span {
background: linear-gradient(90deg, #4ade80, #fbbf24, #38bdf8);
background-size: 200% auto;
animation: shimmerTrack 6s linear infinite;
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
}
.hero-lead {
font-size: 15px;
line-height: 1.65;
color: var(--text-sub);
margin-bottom: 18px;
}
.hero-pills { display: flex; gap: 8px; flex-wrap: wrap; }
.hero-chip {
font-family: 'JetBrains Mono', monospace;
font-size: 11px;
font-weight: 600;
padding: 5px 11px;
border-radius: 9px;
background: rgba(255, 255, 255, 0.05);
border: 1px solid rgba(255, 255, 255, 0.10);
color: #e2e8f0;
}
.showcase-card {
background: rgba(9, 12, 19, 0.90);
border: 1px solid rgba(56, 189, 248, 0.28);
border-radius: 20px;
padding: 18px;
animation: floatSlow 5.5s ease-in-out infinite;
box-shadow: 0 18px 40px rgba(0, 0, 0, 0.5);
}
.feat-card {
background: var(--panel-bg);
border: 1px solid var(--border-dim);
border-top: 2px solid var(--top-c, #22c55e);
border-radius: 16px;
padding: 18px;
height: 100%;
backdrop-filter: blur(14px);
transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.28s ease, box-shadow 0.28s ease;
animation: cardEnter 0.6s cubic-bezier(0.22, 1, 0.36, 1);
}
.feat-card:hover {
transform: translateY(-5px);
border-color: rgba(255, 255, 255, 0.22);
box-shadow: 0 16px 32px rgba(0, 0, 0, 0.42);
}
.feat-num {
font-family: 'JetBrains Mono', monospace;
font-size: 11px;
font-weight: 800;
color: #38bdf8;
margin-bottom: 6px;
}
.feat-title { font-size: 16px; font-weight: 800; color: #ffffff; margin-bottom: 6px; }
.feat-desc { font-size: 13px; line-height: 1.58; color: var(--text-sub); }
.hw-spec-card {
background: rgba(11, 15, 24, 0.88);
border: 1px solid rgba(255, 255, 255, 0.08);
border-radius: 14px;
padding: 14px 16px;
height: 100%;
transition: border-color 0.25s ease, transform 0.25s ease;
}
.hw-spec-card:hover { border-color: rgba(74, 222, 128, 0.4); transform: translateY(-3px); }
.hw-spec-head { font-size: 14px; font-weight: 800; color: #4ade80; margin-bottom: 6px; }
.hw-spec-list { font-size: 12.5px; line-height: 1.65; color: #cbd5e1; }
.cta-footer {
background: linear-gradient(135deg, rgba(20, 32, 26, 0.92), rgba(15, 24, 40, 0.92));
border: 1px solid rgba(74, 222, 128, 0.35);
border-radius: 18px;
padding: 22px 26px;
margin-top: 14px;
display: flex;
justify-content: space-between;
align-items: center;
flex-wrap: wrap;
gap: 14px;
}

/* --- Login Gate Styles --- */
.login-shell {
background: linear-gradient(155deg, rgba(14, 19, 31, 0.95), rgba(18, 25, 42, 0.92));
border: 1px solid rgba(74, 222, 128, 0.34);
border-top: 3px solid #22c55e;
border-radius: 22px;
padding: 26px 28px 20px 28px;
margin-top: 14px;
box-shadow: 0 24px 55px rgba(0, 0, 0, 0.55);
animation: cardEnter 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}
.login-title { font-size: 22px; font-weight: 800; color: #ffffff; text-align: center; margin-top: 8px; }
.login-sub { font-size: 13px; color: var(--text-muted); text-align: center; margin-top: 4px; margin-bottom: 14px; }
.cred-hint {
background: rgba(56, 189, 248, 0.10);
border: 1px solid rgba(56, 189, 248, 0.28);
border-radius: 11px;
padding: 9px 12px;
font-family: 'JetBrains Mono', monospace;
font-size: 11px;
color: #bae6fd;
margin-bottom: 12px;
text-align: center;
}

/* --- Dashboard Console Styles --- */
.console-header {
background: linear-gradient(135deg, rgba(14, 18, 28, 0.94), rgba(18, 24, 38, 0.92));
border: 1px solid rgba(255, 255, 255, 0.11);
border-left: 4px solid var(--emerald);
border-radius: 18px;
padding: 13px 22px;
margin-bottom: 12px;
backdrop-filter: blur(18px);
display: flex;
justify-content: space-between;
align-items: center;
gap: 14px;
flex-wrap: wrap;
box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45);
animation: cardEnter 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}
.header-left { display: flex; align-items: center; gap: 14px; }
.console-title { font-size: 21px; font-weight: 800; letter-spacing: -0.3px; color: #ffffff; }
.console-title span {
background: linear-gradient(90deg, #4ade80, #fbbf24, #38bdf8);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
}
.console-sub { font-size: 12.5px; color: var(--text-muted); font-weight: 500; margin-top: 2px; }
.header-right { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.sys-tag {
font-family: 'JetBrains Mono', monospace;
font-size: 11px;
font-weight: 700;
padding: 6px 12px;
border-radius: 10px;
display: inline-flex;
align-items: center;
gap: 7px;
}
.tag-net { background: rgba(56, 189, 248, 0.10); border: 1px solid rgba(56, 189, 248, 0.32); color: #7dd3fc; }
.tag-live { background: rgba(34, 197, 94, 0.12); border: 1px solid rgba(34, 197, 94, 0.38); color: #86efac; }
.tag-op { background: rgba(245, 158, 11, 0.12); border: 1px solid rgba(245, 158, 11, 0.36); color: #fcd34d; }
.live-beacon {
width: 8px;
height: 8px;
border-radius: 50%;
background: #22c55e;
animation: statusPulse 1.9s infinite;
}

.mod-head {
display: flex;
justify-content: space-between;
align-items: center;
background: rgba(16, 21, 34, 0.85);
border: 1px solid rgba(255, 255, 255, 0.08);
border-radius: 11px;
padding: 7px 12px;
margin: 4px 0 9px 0;
}
.mod-title-wrap { display: flex; align-items: center; gap: 8px; }
.mod-num {
font-family: 'JetBrains Mono', monospace;
font-size: 10.5px;
font-weight: 800;
color: #090b10;
background: linear-gradient(135deg, #4ade80, #38bdf8);
padding: 2px 7px;
border-radius: 6px;
}
.mod-title { font-size: 13.5px; font-weight: 800; color: #f8fafc; letter-spacing: -0.1px; }
.mod-sub { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: var(--text-muted); }

.mission-pill {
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
.m-green { background: rgba(34, 197, 94, 0.13); border: 1px solid rgba(34, 197, 94, 0.42); color: #86efac; }
.m-amber { background: rgba(245, 158, 11, 0.13); border: 1px solid rgba(245, 158, 11, 0.42); color: #fcd34d; }
.m-sky   { background: rgba(56, 189, 248, 0.12); border: 1px solid rgba(56, 189, 248, 0.38); color: #bae6fd; }
.m-rose  { background: rgba(244, 63, 94, 0.18); border: 1px solid rgba(244, 63, 94, 0.65); color: #fecdd3; animation: dangerPulse 1.5s infinite; }

.ch-card {
background: var(--panel-bg);
border: 1px solid var(--border-dim);
border-top: 2px solid var(--accent-line, #22c55e);
border-radius: 16px;
padding: 12px 15px 8px 15px;
margin-top: 4px;
margin-bottom: 12px;
backdrop-filter: blur(16px);
transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.25s ease, box-shadow 0.25s ease;
animation: cardEnter 0.55s cubic-bezier(0.22, 1, 0.36, 1);
}
.ch-card:hover {
transform: translateY(-4px);
border-color: rgba(255, 255, 255, 0.22);
box-shadow: 0 14px 28px rgba(0, 0, 0, 0.4);
}
.ch-body { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
.ch-meta { flex: 1; min-width: 0; }
.ch-id { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; color: var(--text-muted); letter-spacing: 0.4px; }
.ch-name { font-size: 13px; font-weight: 700; color: #e2e8f0; margin-top: 1px; }
.ch-val { font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; font-size: 25px; font-weight: 800; color: #ffffff; margin: 2px 0 4px 0; }
.ch-badge { display: inline-block; font-size: 10.5px; font-weight: 700; padding: 2px 9px; border-radius: 999px; }
.ch-hint { font-size: 11px; color: var(--text-muted); margin-top: 4px; }

.struct-box {
background: var(--panel-bg);
border: 1px solid var(--border-dim);
border-radius: 16px;
padding: 13px 14px;
margin-bottom: 10px;
backdrop-filter: blur(16px);
}
.act-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px; margin-top: 8px; }
.act-cell {
background: var(--panel-sub);
border: 1px solid rgba(255, 255, 255, 0.07);
border-radius: 9px;
padding: 6px 9px;
display: flex;
justify-content: space-between;
align-items: center;
font-size: 11px;
}
.act-k { color: var(--text-muted); font-weight: 600; }
.act-v { font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #4ade80; }

.dna-core-card {
background: linear-gradient(170deg, rgba(14, 19, 30, 0.92), rgba(16, 24, 36, 0.90));
border: 1px solid rgba(34, 197, 94, 0.28);
border-radius: 16px;
padding: 12px;
margin-bottom: 10px;
text-align: center;
box-shadow: inset 0 0 26px rgba(34, 197, 94, 0.06);
}
.dna-legend {
display: flex;
justify-content: space-between;
font-family: 'JetBrains Mono', monospace;
font-size: 10px;
font-weight: 700;
padding: 4px 6px;
border-radius: 8px;
background: rgba(9, 11, 16, 0.72);
margin-top: 6px;
}

.diag-header-card {
background: linear-gradient(135deg, rgba(15, 20, 32, 0.92), rgba(20, 27, 42, 0.90));
border-radius: 16px;
padding: 14px 16px;
margin-bottom: 10px;
animation: cardEnter 0.4s cubic-bezier(0.22, 1, 0.36, 1);
}
.diag-name { font-size: 19px; font-weight: 800; color: #ffffff; line-height: 1.25; }
.tag-strip { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 7px; }
.info-chip {
font-size: 11px;
font-weight: 600;
padding: 3px 9px;
border-radius: 8px;
background: rgba(255, 255, 255, 0.06);
border: 1px solid rgba(255, 255, 255, 0.10);
color: #e2e8f0;
}

.kpi-2x2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 7px; margin-bottom: 9px; }
.kpi-cell { background: var(--panel-sub); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 11px; padding: 9px 11px; }
.kpi-lbl { font-size: 11px; color: var(--text-muted); font-weight: 600; }
.kpi-val { font-family: 'JetBrains Mono', monospace; font-size: 15px; font-weight: 800; margin-top: 2px; }
.kpi-note { font-size: 10.5px; color: var(--text-sub); margin-top: 2px; }

.bar-card { background: var(--panel-sub); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 11px; padding: 10px 12px; margin-bottom: 9px; }
.bar-card-title { font-size: 12px; font-weight: 700; color: #f1f5f9; margin-bottom: 5px; }
.bar-meta { display: flex; justify-content: space-between; font-size: 11px; margin-bottom: 3px; color: #cbd5e1; }
.bar-rail { width: 100%; height: 8px; background: rgba(255, 255, 255, 0.08); border-radius: 999px; overflow: hidden; }
.bar-flow { height: 100%; border-radius: 999px; background-size: 200% 100%; animation: shimmerTrack 2.8s linear infinite; transition: width 0.5s ease; }

.protocol-card {
background: var(--panel-sub);
border: 1px solid rgba(255, 255, 255, 0.08);
border-radius: 13px;
padding: 12px 13px;
font-size: 12.6px;
line-height: 1.56;
color: #e2e8f0;
min-height: 168px;
}
.protocol-head { font-size: 12px; font-weight: 800; margin-bottom: 6px; }

div.stButton > button {
width: 100%;
height: 41px;
font-family: 'Plus Jakarta Sans', sans-serif !important;
font-size: 12.5px !important;
font-weight: 700 !important;
color: #f8fafc !important;
background: linear-gradient(180deg, rgba(24, 31, 48, 0.95), rgba(15, 20, 32, 0.95)) !important;
border: 1px solid rgba(74, 222, 128, 0.32) !important;
border-radius: 10px !important;
transition: all 0.2s cubic-bezier(0.22, 1, 0.36, 1) !important;
}
div.stButton > button:hover {
background: linear-gradient(135deg, #22c55e, #16a34a) !important;
color: #051109 !important;
border-color: #86efac !important;
transform: translateY(-2px);
box-shadow: 0 7px 18px rgba(34, 197, 94, 0.32) !important;
}
div.stButton > button:active { transform: scale(0.97); }

.standby-card {
background: rgba(14, 18, 28, 0.68);
border: 1px dashed rgba(74, 222, 128, 0.35);
border-radius: 16px;
padding: 64px 24px;
text-align: center;
color: #cbd5e1;
}
</style>
""", unsafe_allow_html=True)

# =========================================================================
# BACKEND API & SVG VISUAL HELPERS
# =========================================================================
def fetch_system_status():
    try:
        r = requests.get(f"{BACKEND_URL}/api/status", timeout=2.0)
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

def mod_header(num: str, title: str, subtitle: str):
    st.markdown(
        f'<div class="mod-head">'
        f'<div class="mod-title-wrap"><span class="mod-num">{html.escape(num)}</span>'
        f'<span class="mod-title">{html.escape(title)}</span></div>'
        f'<span class="mod-sub">{html.escape(subtitle)}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

def svg_mini_dna_crest(size: int = 36) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 36 36" style="animation:dnaSpinIcon 16s linear infinite;">'
        f'<circle cx="18" cy="18" r="16" fill="rgba(34,197,94,0.12)" stroke="rgba(74,222,128,0.45)" stroke-width="1.4"/>'
        f'<path d="M11,8 C25,13 25,23 11,28" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round"/>'
        f'<path d="M25,8 C11,13 11,23 25,28" fill="none" stroke="#4ade80" stroke-width="2" stroke-linecap="round"/>'
        f'<line x1="12" y1="12" x2="24" y2="12" stroke="#fbbf24" stroke-width="1.5"/>'
        f'<line x1="14" y1="18" x2="22" y2="18" stroke="#fbbf24" stroke-width="1.5"/>'
        f'<line x1="12" y1="24" x2="24" y2="24" stroke="#fbbf24" stroke-width="1.5"/>'
        f'</svg>'
    )

def svg_sensor_ring_and_wave(pct: float, color_hex: str, center_txt: str, wave_path: str) -> tuple[str, str]:
    clamped = min(100.0, max(0.0, float(pct)))
    circ = 188.5
    offset = round(circ * (1.0 - clamped / 100.0), 1)
    ring_svg = (
        f'<svg width="68" height="68" viewBox="0 0 76 76">'
        f'<circle cx="38" cy="38" r="30" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="6"/>'
        f'<circle cx="38" cy="38" r="30" fill="none" stroke="{color_hex}" stroke-width="6" '
        f'stroke-linecap="round" stroke-dasharray="{circ}" stroke-dashoffset="{offset}" '
        f'transform="rotate(-90 38 38)"/>'
        f'<text x="38" y="42" text-anchor="middle" fill="#f8fafc" font-family="JetBrains Mono, monospace" '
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

def build_botanical_dna_helix_svg(has_scan: bool, is_sick: bool, soil: int, temp: float, hum: float) -> str:
    strand_a = "#38bdf8"
    strand_b = "#4ade80"
    fusion_col = "#f43f5e" if (has_scan and is_sick) else ("#fbbf24" if has_scan else "#22c55e")

    rungs, nodes_a, nodes_b = [], [], []
    coords = [
        (24, 52, 168), (46, 86, 134), (68, 146, 74), (90, 168, 52),
        (112, 134, 86), (134, 74, 146), (156, 52, 168), (178, 86, 134),
        (200, 146, 74), (222, 168, 52)
    ]
    for idx, (y, x1, x2) in enumerate(coords):
        delay = round(idx * 0.22, 2)
        mid_x = int((x1 + x2) / 2)
        rungs.append(
            f'<line class="dna-rung" x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" '
            f'stroke="{fusion_col}" stroke-width="2" style="animation-delay:{delay}s;"/>'
            f'<circle cx="{mid_x}" cy="{y}" r="2.2" fill="#fbbf24" opacity="0.85"/>'
        )
        nodes_a.append(f'<circle class="dna-node-a" cx="{x1}" cy="{y}" r="4.5" fill="{strand_a}" style="animation-delay:{delay}s;"/>')
        nodes_b.append(f'<circle class="dna-node-b" cx="{x2}" cy="{y}" r="4.5" fill="{strand_b}" style="animation-delay:{delay}s;"/>')

    return (
        f'<svg width="100%" height="236" viewBox="0 0 220 245">'
        f'<defs>'
        f'<linearGradient id="helixBg" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.12"/>'
        f'<stop offset="100%" stop-color="#22c55e" stop-opacity="0.12"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect x="14" y="8" width="192" height="228" rx="14" fill="url(#helixBg)" stroke="rgba(255,255,255,0.07)"/>'
        f'{"".join(rungs)}'
        f'<path d="M52,24 C86,46 146,68 168,90 C134,112 74,134 52,156 C86,178 146,200 168,222" '
        f'fill="none" stroke="{strand_a}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M168,24 C134,46 74,68 52,90 C86,112 146,134 168,156 C134,178 74,200 52,222" '
        f'fill="none" stroke="{strand_b}" stroke-width="2.6" stroke-linecap="round"/>'
        f'{"".join(nodes_a)}'
        f'{"".join(nodes_b)}'
        f'<text x="110" y="239" text-anchor="middle" fill="#cbd5e1" font-family="JetBrains Mono, monospace" '
        f'font-size="8.5" font-weight="700">FUSION: S{soil}% · T{temp:.0f}° · H{hum:.0f}%</text>'
        f'</svg>'
    )

def build_rover_twin_svg(cmd: str, speed: int, radar_deg: int, soil_deg: int, obstacle: bool, auto_mode: bool) -> str:
    c = cmd.lower().strip()
    fl_cls = fr_cls = rl_cls = rr_cls = ""
    fl_col = fr_col = rl_col = rr_col = "#475569"
    if c == "forward":
        fl_cls = fr_cls = rl_cls = rr_cls = "wheel-fwd"
        fl_col = fr_col = rl_col = rr_col = "#22c55e"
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
    beam_col = "#f43f5e" if obstacle else ("#fbbf24" if auto_mode else "#38bdf8")
    probe_col = "#4ade80" if soil_deg >= 60 else "#94a3b8"
    pwm_w = int((min(255, max(0, speed)) / 255.0) * 82)

    return (
        f'<svg width="100%" height="172" viewBox="0 0 320 176">'
        f'<defs>'
        f'<linearGradient id="roverBody" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#111827"/><stop offset="100%" stop-color="#1e293b"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<circle class="sonar-ring" cx="160" cy="42" r="25" fill="none" stroke="{beam_col}" stroke-width="1.5"/>'
        f'<g transform="rotate({turret_rot} 160 42)">'
        f'<polygon points="160,42 128,4 192,4" fill="{beam_col}" fill-opacity="0.18"/>'
        f'<rect x="146" y="34" width="28" height="12" rx="4" fill="#090b10" stroke="{beam_col}" stroke-width="1.6"/>'
        f'<circle cx="153" cy="34" r="2.8" fill="{beam_col}"/>'
        f'<circle cx="167" cy="34" r="2.8" fill="{beam_col}"/>'
        f'</g>'
        f'<rect x="92" y="50" width="16" height="31" rx="5" fill="#090b10" stroke="{fl_col}" stroke-width="2.4" class="{fl_cls}"/>'
        f'<rect x="92" y="109" width="16" height="31" rx="5" fill="#090b10" stroke="{rl_col}" stroke-width="2.4" class="{rl_cls}"/>'
        f'<rect x="212" y="50" width="16" height="31" rx="5" fill="#090b10" stroke="{fr_col}" stroke-width="2.4" class="{fr_cls}"/>'
        f'<rect x="212" y="109" width="16" height="31" rx="5" fill="#090b10" stroke="{rr_col}" stroke-width="2.4" class="{rr_cls}"/>'
        f'<rect x="112" y="43" width="96" height="104" rx="15" fill="url(#roverBody)" stroke="rgba(74,222,128,0.52)" stroke-width="1.6"/>'
        f'<rect x="121" y="54" width="78" height="82" rx="9" fill="rgba(9,11,16,0.72)" stroke="rgba(255,255,255,0.08)"/>'
        f'<text x="160" y="70" text-anchor="middle" fill="#f8fafc" font-family="Plus Jakarta Sans, sans-serif" font-size="10.5" font-weight="800">AGRIBOT 4WD</text>'
        f'<text x="160" y="84" text-anchor="middle" fill="#4ade80" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700">DRIVE: {html.escape(c.upper())}</text>'
        f'<rect x="119" y="95" width="82" height="7" rx="3.5" fill="rgba(255,255,255,0.08)"/>'
        f'<rect x="119" y="95" width="{pwm_w}" height="7" rx="3.5" fill="#22c55e"/>'
        f'<text x="160" y="115" text-anchor="middle" fill="#cbd5e1" font-family="JetBrains Mono, monospace" font-size="8">PWM: {speed}/255</text>'
        f'<text x="160" y="128" text-anchor="middle" fill="#fbbf24" font-family="JetBrains Mono, monospace" font-size="8">RADAR D25: {radar_deg}°</text>'
        f'<g transform="rotate({arm_rot} 208 95)">'
        f'<rect x="208" y="91" width="42" height="8" rx="4" fill="#1e293b" stroke="{probe_col}" stroke-width="1.5"/>'
        f'<circle cx="250" cy="95" r="4.5" fill="{probe_col}"/>'
        f'</g>'
        f'<text x="272" y="163" text-anchor="middle" fill="{probe_col}" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700">ARM D13: {soil_deg}°</text>'
        f'<text x="48" y="163" text-anchor="middle" fill="#94a3b8" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700">L298N DUAL-H</text>'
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

    # Top Glass Navigation Bar
    nav_l, nav_b1, nav_b2 = st.columns([3.6, 1.1, 1.2])
    with nav_l:
        st.markdown(
            f'<div class="nav-shell" style="margin-bottom:0;">'
            f'<div class="header-left">{svg_mini_dna_crest(34)}'
            f'<div><div class="console-title" style="font-size:18px;">TERRAGENESIS // <span>BIO-HELIX AI</span></div>'
            f'<div class="console-sub">Autonomous Edge AgTech Rover & Multi-Modal Plant Pathology System</div></div></div>'
            f'<div class="sys-tag tag-live"><div class="live-beacon"></div>{srv_badge}</div>'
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
        if st.button("🚀 Launch Console", key="nav_console_btn"):
            st.session_state["authenticated"] = True
            st.session_state["operator_name"] = "Guest Evaluator"
            st.session_state["operator_role"] = "Live Demo Session"
            st.session_state["active_page"] = "dashboard"
            st.rerun()

    st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)

    # Hero Showcase Section
    h_left, h_right = st.columns([1.45, 1.05], gap="large")
    with h_left:
        st.markdown(
            '<div class="hero-box">'
            '<div class="hero-eyebrow">🌱 100% EDGE-LOCAL • ZERO CLOUD API • DUAL-ESP32 ARCHITECTURE</div>'
            '<div class="hero-h1">Autonomous Crop Intelligence, From <span>Root Soil to Cellular Lesion</span></div>'
            '<div class="hero-lead">'
            '<b>TERRAGENESIS AI (AGRIBOT)</b> is an end-to-end autonomous agricultural rover and local multi-modal AI studio. '
            'Equipped with ultrasonic radar obstacle avoidance, a servo-actuated soil moisture dipper, micro-climate sensors, '
            'and an ESP32-CAM vision module, it inspects crops row-by-row and fuses computer vision with telemetry to diagnose '
            'plant stress and fungal outbreaks offline in real time.'
            '</div>'
            '<div class="hero-pills">'
            '<span class="hero-chip">ESP32 DevKit + ESP32-CAM</span>'
            '<span class="hero-chip">OpenCV Grad-CAM Attention</span>'
            '<span class="hero-chip">Random Forest Sensor Fusion</span>'
            '<span class="hero-chip">Local Ollama qwen2.5:1.5b</span>'
            '<span class="hero-chip">Closed-Loop Rover Alerting</span>'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        cta1, cta2, cta3 = st.columns([1.2, 1.3, 1.2])
        with cta1:
            if st.button("🔐 Sign In to Console", key="hero_login"):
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
                f'<div class="mission-pill {"m-green" if rover_up else "m-sky"}" style="height:41px;">'
                f'{"🟢 Rover Linked Live" if rover_up else "📡 Ready for Rover & Uploads"}'
                f'</div>',
                unsafe_allow_html=True,
            )

    with h_right:
        dna_preview = build_botanical_dna_helix_svg(True, False, 48, 26.5, 64.0)
        st.markdown(
            f'<div class="showcase-card">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">'
            f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:11px;font-weight:800;color:#4ade80;">LIVE BIO-HELIX FUSION ENGINE</span>'
            f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:10.5px;color:#38bdf8;">STRAND A + B SYNC</span>'
            f'</div>'
            f'{dna_preview}'
            f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:8px;text-align:center;">'
            f'<div class="act-cell" style="justify-content:center;"><span class="act-v">CV + ML + LLM</span></div>'
            f'<div class="act-cell" style="justify-content:center;"><span class="act-v" style="color:#fbbf24;">25cm FAILSAFE</span></div>'
            f'<div class="act-cell" style="justify-content:center;"><span class="act-v" style="color:#38bdf8;">CSV AUDIT</span></div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # End-to-End 4-Phase Workflow Section
    mod_header("ARCH-01", "END-TO-END AUTONOMOUS SYSTEM WORKFLOW", "HOW HARDWARE, TELEMETRY & LOCAL AI WORK TOGETHER")
    w1, w2, w3, w4 = st.columns(4, gap="medium")
    phases = [
        ("PHASE 01", "Autonomous Patrol & Radar", "#22c55e",
         "4WD L298N chassis navigates crop rows via a non-blocking millis() state machine. HC-SR04 sonar on a D25 servo scans 155° Left & 25° Right to steer clear of obstacles or execute dead-end U-turns."),
        ("PHASE 02", "Soil & Micro-Climate Probing", "#f59e0b",
         "At crop stations, the D13 servo dips a capacitive probe (D34) into root soil while a custom WDT-safe DHT11 driver (D4) measures ambient temperature and relative humidity."),
        ("PHASE 03", "ESP32-CAM Leaf Acquisition", "#38bdf8",
         "ESP32-CAM polls the local Flask server over Wi-Fi, captures high-clarity leaf macro images on station trigger or manual command, and streams frames directly to the local AI pipeline."),
        ("PHASE 04", "3-Stage Multi-Modal AI Brain", "#a855f7",
         "OpenCV segments healthy vs. lesion tissue & generates Grad-CAM maps, Random Forest fuses vision + sensor data, and local Ollama (qwen2.5:1.5b) writes treatment steps—pausing the rover on severe blight."),
    ]
    for col, (p_num, p_title, p_col, p_desc) in zip((w1, w2, w3, w4), phases):
        with col:
            st.markdown(
                f'<div class="feat-card" style="--top-c:{p_col};">'
                f'<div class="feat-num">{p_num}</div>'
                f'<div class="feat-title">{p_title}</div>'
                f'<div class="feat-desc">{p_desc}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)

    # Complete Hardware & Software Architecture Matrix
    mod_header("ARCH-02", "COMPLETE HARDWARE PINOUT & LOCAL AI STACK", "VERIFIED ENGINEERING SPECIFICATIONS")
    hw1, hw2, hw3 = st.columns(3, gap="medium")
    with hw1:
        st.markdown(
            '<div class="hw-spec-card">'
            '<div class="hw-spec-head">🤖 Edge Rover Controller (ESP32 DevKit)</div>'
            '<div class="hw-spec-list">'
            '• <b>4WD Motor Drive:</b> L298N Dual H-Bridge (ENA D32, ENB D33, IN1–IN4 D26/D27/D14/D16)<br>'
            '• <b>Ultrasonic Radar:</b> HC-SR04 (Trig D18, Echo D19) + D25 Turret Servo<br>'
            '• <b>Soil & Climate:</b> Capacitive Soil ADC (D34), D13 Dipper Servo, DHT11 (D4)<br>'
            '• <b>Alerts & Network:</b> Smart 3-Beep Buzzer (D5), Wi-Fi STA + AGRIBOT_ROVER AP fallback'
            '</div></div>',
            unsafe_allow_html=True,
        )
    with hw2:
        st.markdown(
            '<div class="hw-spec-card">'
            '<div class="hw-spec-head" style="color:#38bdf8;">📸 Vision & Local Inference Backend</div>'
            '<div class="hw-spec-list">'
            '• <b>Camera Node:</b> ESP32-CAM (AI-Thinker) wireless trigger & JPEG upload<br>'
            '• <b>API & Discovery:</b> Multi-threaded Flask Server (Port 5000) with auto subnet rover scan<br>'
            '• <b>Computer Vision:</b> OpenCV HSV leaf tissue segmentation + Grad-CAM attention heatmap<br>'
            '• <b>Sensor-Fusion ML:</b> Scikit-Learn Random Forest classifier + Local Ollama LLM'
            '</div></div>',
            unsafe_allow_html=True,
        )
    with hw3:
        st.markdown(
            '<div class="hw-spec-card">'
            '<div class="hw-spec-head" style="color:#fbbf24;">📊 Operator Studio & Safety Loops</div>'
            '<div class="hw-spec-list">'
            '• <b>Live Digital Twin:</b> Real-time SVG 4WD wheel rotation, radar angle & soil arm telemetry<br>'
            '• <b>Closed-Loop Protection:</b> Automatic rover halt & buzzer alert on severe fungal detection<br>'
            '• <b>Offline Resilience:</b> Demo sensor override sliders for laboratory & viva testing<br>'
            '• <b>Field Reporting:</b> Timestamped session pathology log with 1-click CSV export'
            '</div></div>',
            unsafe_allow_html=True,
        )

    # Bottom Call-To-Action Strip
    cta_l, cta_r = st.columns([3.3, 1.3])
    with cta_l:
        st.markdown(
            '<div class="cta-footer" style="margin-top:14px;">'
            '<div><div style="font-size:17px;font-weight:800;color:#ffffff;">Ready to Control the Rover or Scan Leaf Samples?</div>'
            '<div style="font-size:13px;color:#94a3b8;margin-top:2px;">Sign in via the Operator Gate or jump directly into the live Bio-Helix Command Console.</div></div>'
            '<div style="font-family:\'JetBrains Mono\',monospace;font-size:11.5px;color:#4ade80;">PORT 5000 API • PORT 8501 STUDIO</div>'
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
            f'<div class="login-shell">'
            f'<div style="text-align:center;">{svg_mini_dna_crest(54)}</div>'
            f'<div class="login-title">TERRAGENESIS // Operator Access Gate</div>'
            f'<div class="login-sub">Authenticate to unlock live ESP32 rover actuation & 3-Stage Local AI diagnostics</div>'
            f'<div class="cred-hint">'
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
                    st.session_state["scan_notice"] = f"Welcome, {display_name}! Command Console unlocked."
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
                f'<div class="mission-pill {"m-green" if backend_up else "m-amber"}" style="height:41px;font-size:11.5px;">'
                f'{"🟢 Flask Backend Connected" if backend_up else "🟡 Start backend/app.py for Live AI"}'
                f'</div>',
                unsafe_allow_html=True,
            )


# =========================================================================
# VIEW 3: FULL BIO-HELIX COMMAND CONSOLE DASHBOARD
# =========================================================================
def render_dashboard_page():
    if st.session_state.get("scan_notice"):
        st.toast(st.session_state.pop("scan_notice"), icon="✅")

    backend_online, state = fetch_system_status()
    if not backend_online or not isinstance(state, dict):
        st.markdown(
            '<div class="mission-pill m-rose" style="height:auto;padding:18px;">'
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

    # Top Console Bar + Quick Page Switchers
    top_banner, top_home, top_logout = st.columns([4.4, 0.8, 0.8])
    with top_banner:
        st.markdown(
            f'<div class="console-header" style="margin-bottom:0;">'
            f'<div class="header-left">{svg_mini_dna_crest(34)}'
            f'<div>'
            f'<div class="console-title">TERRAGENESIS // <span>BIO-HELIX COMMAND CONSOLE</span></div>'
            f'<div class="console-sub">Edge Telemetry • Grad-CAM Vision • Random Forest Fusion • Local Agronomist AI</div>'
            f'</div></div>'
            f'<div class="header-right">'
            f'<div class="sys-tag tag-op">👤 {op_name}</div>'
            f'<div class="sys-tag tag-net">NET: {html.escape(rover_mode)} · {html.escape(updated_at)}</div>'
            f'<div class="sys-tag tag-live"><div class="live-beacon"></div>{link_label}</div>'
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
    # [ 00 ] MISSION & ROVER MODE BAR
    # =========================================================================
    mod_header("00", "MISSION CONTROL & ROVER SAFETY BAR", "LIVE MODE • AUTO-PATROL • EMERGENCY STOP")
    m1, m2, m3, m4 = st.columns([1.7, 2.0, 1.25, 1.05])
    with m1:
        if robot_connected:
            st.markdown(f'<div class="mission-pill m-green">🟢 ESP32 DevKit Linked ({html.escape(active_endpoint)})</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="mission-pill m-amber">🟡 Rover Standby — Demo Overrides Ready</div>', unsafe_allow_html=True)
    with m2:
        if disease_alert:
            st.markdown('<div class="mission-pill m-rose">🚨 Severe Leaf Infection — Rover Alerted</div>', unsafe_allow_html=True)
        elif obstacle:
            st.markdown(f'<div class="mission-pill m-rose">🛑 Obstacle at {dist:.0f} cm — Edge Stop Active</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="mission-pill m-sky">🧭 {html.escape(auto_stage)} · Drive: {html.escape(active_cmd.upper())}</div>', unsafe_allow_html=True)
    with m3:
        if autonomous_mode:
            if st.button("⏸️ Pause Auto-Patrol", key="btn_auto_off"):
                set_autonomous_mode(False)
                st.rerun()
        else:
            if st.button("🤖 Start Auto-Patrol", key="btn_auto_on"):
                set_autonomous_mode(True)
                st.rerun()
    with m4:
        if st.button("🛑 E-STOP", key="estop_top"):
            set_autonomous_mode(False)
            send_move_command("stop", 0)
            st.rerun()

    # =========================================================================
    # [ 01 ] 4-CHANNEL EDGE TELEMETRY MATRIX
    # =========================================================================
    mod_header("01", "LIVE EDGE TELEMETRY MATRIX", "ESP32 DEVKIT SENSOR BUS • REAL-TIME SIGNALS")
    c1, c2, c3, c4 = st.columns(4)

    if soil < 30:
        soil_badge, soil_bg, soil_fg, soil_hint = "Dry · Needs Water", "rgba(245,158,11,0.18)", "#fcd34d", "Below 35% root target"
    elif soil <= 75:
        soil_badge, soil_bg, soil_fg, soil_hint = "Optimal Moisture", "rgba(34,197,94,0.18)", "#86efac", "Ideal 35%–70% crop zone"
    else:
        soil_badge, soil_bg, soil_fg, soil_hint = "Very Wet", "rgba(56,189,248,0.18)", "#7dd3fc", "Above 75% — pause water"
    ring1, wave1 = svg_sensor_ring_and_wave(soil, "#22c55e", f"{soil}%", "M0,12 Q25,4 55,11 T110,9 T165,12 T220,8")
    with c1:
        st.markdown(
            f'<div class="ch-card" style="--accent-line:#22c55e;">'
            f'<div class="ch-body"><div class="ch-meta">'
            f'<div class="ch-id">CH-01 • PIN D34 ADC</div>'
            f'<div class="ch-name">💧 Soil Moisture</div>'
            f'<div class="ch-val">{soil}%</div>'
            f'<span class="ch-badge" style="background:{soil_bg};color:{soil_fg};">{soil_badge}</span>'
            f'<div class="ch-hint">{soil_hint}</div>'
            f'</div>{ring1}</div>{wave1}</div>',
            unsafe_allow_html=True,
        )

    if temp > 36:
        temp_badge, temp_bg, temp_fg, temp_hint = "High Heat Stress", "rgba(244,63,94,0.20)", "#fecdd3", "Above 36°C leaf wilt risk"
    elif temp >= 15:
        temp_badge, temp_bg, temp_fg, temp_hint = "Ideal Temperature", "rgba(34,197,94,0.18)", "#86efac", "Optimal 15°C–35°C climate"
    else:
        temp_badge, temp_bg, temp_fg, temp_hint = "Cool Weather", "rgba(56,189,248,0.18)", "#7dd3fc", "Below 15°C slow growth"
    temp_pct = min(100.0, max(4.0, (temp / 50.0) * 100.0))
    ring2, wave2 = svg_sensor_ring_and_wave(temp_pct, "#f59e0b", f"{temp:.0f}°", "M0,10 Q30,15 60,8 T120,12 T180,6 T220,11")
    with c2:
        st.markdown(
            f'<div class="ch-card" style="--accent-line:#f59e0b;">'
            f'<div class="ch-body"><div class="ch-meta">'
            f'<div class="ch-id">CH-02 • PIN D4 DHT11</div>'
            f'<div class="ch-name">🌡️ Air Temperature</div>'
            f'<div class="ch-val">{temp:.1f}°C</div>'
            f'<span class="ch-badge" style="background:{temp_bg};color:{temp_fg};">{temp_badge}</span>'
            f'<div class="ch-hint">{temp_hint}</div>'
            f'</div>{ring2}</div>{wave2}</div>',
            unsafe_allow_html=True,
        )

    if hum > 78:
        hum_badge, hum_bg, hum_fg, hum_hint = "High Fungal Risk", "rgba(244,63,94,0.20)", "#fecdd3", "Above 78% RH spore risk"
    elif hum < 35:
        hum_badge, hum_bg, hum_fg, hum_hint = "Dry Air Stress", "rgba(245,158,11,0.18)", "#fcd34d", "Below 35% RH dry air"
    else:
        hum_badge, hum_bg, hum_fg, hum_hint = "Balanced Humidity", "rgba(56,189,248,0.18)", "#7dd3fc", "Healthy 35%–78% RH"
    ring3, wave3 = svg_sensor_ring_and_wave(hum, "#38bdf8", f"{hum:.0f}%", "M0,9 Q28,3 56,13 T112,7 T168,13 T220,8")
    with c3:
        st.markdown(
            f'<div class="ch-card" style="--accent-line:#38bdf8;">'
            f'<div class="ch-body"><div class="ch-meta">'
            f'<div class="ch-id">CH-03 • PIN D4 DHT11</div>'
            f'<div class="ch-name">🌫️ Air Humidity</div>'
            f'<div class="ch-val">{hum:.1f}%</div>'
            f'<span class="ch-badge" style="background:{hum_bg};color:{hum_fg};">{hum_badge}</span>'
            f'<div class="ch-hint">{hum_hint}</div>'
            f'</div>{ring3}</div>{wave3}</div>',
            unsafe_allow_html=True,
        )

    dist_disp = "Clear (>2m)" if dist >= 900 else f"{dist:.1f} cm"
    obs_badge = "Obstacle Near!" if obstacle else "Path Clear"
    obs_bg = "rgba(244,63,94,0.22)" if obstacle else "rgba(34,197,94,0.18)"
    obs_fg = "#fecdd3" if obstacle else "#86efac"
    obs_hint = "Edge stop & 3-beep alert" if obstacle else "Failsafe active at 25 cm"
    dist_pct = 100.0 if dist >= 900 else min(100.0, max(6.0, (min(dist, 200.0) / 200.0) * 100.0))
    dist_col = "#f43f5e" if obstacle else "#4ade80"
    dist_short = ">2m" if dist >= 900 else f"{dist:.0f}cm"
    ring4, wave4 = svg_sensor_ring_and_wave(dist_pct, dist_col, dist_short, "M0,13 L35,13 L45,4 L55,15 L65,9 L115,9 L125,4 L135,14 L145,10 L220,10")
    with c4:
        st.markdown(
            f'<div class="ch-card" style="--accent-line:{dist_col};">'
            f'<div class="ch-body"><div class="ch-meta">'
            f'<div class="ch-id">CH-04 • PINS D18/D19</div>'
            f'<div class="ch-name">📡 Front Sonar</div>'
            f'<div class="ch-val">{dist_disp}</div>'
            f'<span class="ch-badge" style="background:{obs_bg};color:{obs_fg};">{obs_badge}</span>'
            f'<div class="ch-hint">{obs_hint}</div>'
            f'</div>{ring4}</div>{wave4}</div>',
            unsafe_allow_html=True,
        )

    # =========================================================================
    # SYSTEMATIC 3-COLUMN WORKSPACE:
    # [02] ROVER DRIVE (LEFT) | [03] DNA FUSION & UPLOAD (CENTER) | [04] DIAGNOSIS REPORT (RIGHT)
    # =========================================================================
    col_drive, col_dna, col_report = st.columns([0.92, 0.78, 1.55], gap="medium")

    with col_drive:
        mod_header("02", "ROVER KINEMATICS & DRIVE", "ACTUATORS + D-PAD")

        arm_txt = f"Dipped ({soil_servo_deg}°)" if soil_servo_deg >= 60 else f"Raised ({soil_servo_deg}°)"
        radar_txt = "Left" if radar_servo_deg > 110 else ("Right" if radar_servo_deg < 70 else "Center")
        cam_txt = "Capturing..." if cam_trigger_pending else ("Station Ready" if auto_station_ready else "Armed")
        buzz_txt = "Alerting" if (obstacle or disease_alert) else "Silent"

        twin_svg = build_rover_twin_svg(active_cmd, active_speed, radar_servo_deg, soil_servo_deg, obstacle, autonomous_mode)
        st.markdown(
            f'<div class="struct-box">'
            f'{twin_svg}'
            f'<div class="act-grid">'
            f'<div class="act-cell"><span class="act-k">Radar (D25)</span><span class="act-v">{radar_servo_deg}° · {radar_txt}</span></div>'
            f'<div class="act-cell"><span class="act-k">Probe (D13)</span><span class="act-v">{arm_txt}</span></div>'
            f'<div class="act-cell"><span class="act-k">ESP32-CAM</span><span class="act-v">{cam_txt}</span></div>'
            f'<div class="act-cell"><span class="act-k">Buzzer (D5)</span><span class="act-v">{buzz_txt}</span></div>'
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
                    st.toast(parse_voice_or_text_command(voice_cmd, speed_val), icon="🌱")
                    time.sleep(0.2)
                    st.rerun()

    with col_dna:
        mod_header("03", "BIO-DNA FUSION CORE", "VISION + SENSOR SYNTHESIS")

        has_pred = isinstance(prediction, dict) and bool(prediction)
        pred_sick = bool(prediction.get("is_diseased")) if has_pred else False
        dna_svg = build_botanical_dna_helix_svg(has_pred, pred_sick, soil, temp, hum)

        st.markdown(
            f'<div class="dna-core-card">'
            f'{dna_svg}'
            f'<div class="dna-legend">'
            f'<span style="color:#38bdf8;">● STRAND A: CV VISION</span>'
            f'<span style="color:#4ade80;">● STRAND B: SENSORS</span>'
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
            if st.button("🧬 Run 3-Stage AI Diagnosis", key="btn_scan"):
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
                            st.session_state["scan_notice"] = "Complete Bio-Helix Diagnosis Ready!"
                            st.rerun()
                        else:
                            st.error(f"Backend error ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Inference error: {e}")

    with col_report:
        mod_header("04", "PLANT PATHOLOGY & TREATMENT INTELLIGENCE", "COMPLETE END-TO-END DIAGNOSTIC REPORT")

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
            card_border = "rgba(244, 63, 94, 0.55)" if is_sick else "rgba(34, 197, 94, 0.55)"
            badge_bg = "rgba(244, 63, 94, 0.20)" if is_sick else "rgba(34, 197, 94, 0.18)"
            badge_fg = "#fecdd3" if is_sick else "#86efac"

            orig_url = safe_upload_url(camera_state.get("latest_image") or prediction.get("latest_image"), cache_tag)
            heat_url = safe_upload_url(prediction.get("heatmap_image") or camera_state.get("latest_heatmap"), cache_tag)

            st.markdown(
                f'<div class="diag-header-card" style="border:1px solid {card_border};">'
                f'<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">'
                f'<div>'
                f'<div class="diag-name">🌿 {disease}</div>'
                f'<div class="tag-strip">'
                f'<span class="info-chip">⚡ {arch_txt}</span>'
                f'<span class="info-chip">📷 {src_lbl}</span>'
                f'<span class="info-chip">🧠 {llm_eng}</span>'
                f'<span class="info-chip">🕒 {html.escape(scan_ts)}</span>'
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
                    f'<div class="bar-card">'
                    f'<div class="bar-card-title">Leaf Surface Tissue Breakdown <span style="color:#94a3b8;font-weight:500;">({surf_method})</span></div>'
                    f'<div class="bar-meta">'
                    f'<span style="color:#4ade80;font-weight:700;">● Healthy {h_pct:.1f}%</span>'
                    f'<span style="color:#fbbf24;font-weight:700;">● Stress {c_pct:.1f}%</span>'
                    f'<span style="color:#fb7185;font-weight:700;">● Lesion {d_pct:.1f}%</span>'
                    f'</div>'
                    f'<div class="bar-rail" style="height:9px;display:flex;">'
                    f'<div style="width:{min(100,max(0,h_pct))}%;background:#22c55e;height:100%;"></div>'
                    f'<div style="width:{min(100,max(0,c_pct))}%;background:#f59e0b;height:100%;"></div>'
                    f'<div style="width:{min(100,max(0,d_pct))}%;background:#f43f5e;height:100%;"></div>'
                    f'</div>'
                    f'<div style="font-size:11px;color:#94a3b8;margin-top:5px;">{tissue_note}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            with kpi_col:
                conf_note = "High model certainty" if conf_num >= 85 else ("Moderate certainty" if conf_num >= 60 else "Capture closer image")
                sev_color = "#fb7185" if any(k in sev.lower() for k in ("severe", "high", "critical")) else ("#fbbf24" if "mod" in sev.lower() else "#4ade80")
                sev_note = "Immediate isolation advised" if any(k in sev.lower() for k in ("severe", "high", "critical")) else ("Inspect within 24–48h" if "mod" in sev.lower() else "Routine patrol")
                act_note = "Rover paused + buzzer alert" if ("PAUSE" in action_note or "ALERT" in action_note) else "Continue row patrol"

                st.markdown(
                    f'<div class="kpi-2x2">'
                    f'<div class="kpi-cell"><div class="kpi-lbl">RF Confidence</div><div class="kpi-val" style="color:#38bdf8;">{conf}</div><div class="kpi-note">{conf_note}</div></div>'
                    f'<div class="kpi-cell"><div class="kpi-lbl">Pathology Severity</div><div class="kpi-val" style="color:{sev_color};">{sev}</div><div class="kpi-note">{sev_note}</div></div>'
                    f'<div class="kpi-cell"><div class="kpi-lbl">Rover Response</div><div class="kpi-val" style="color:#fbbf24;font-size:12px;">{action_note}</div><div class="kpi-note">{act_note}</div></div>'
                    f'<div class="kpi-cell"><div class="kpi-lbl">Fused Micro-Climate</div><div class="kpi-val" style="font-size:13px;color:#4ade80;">{soil_used}% · {temp_used}°C · {humid_used}%</div><div class="kpi-note">Soil · Temp · Humidity</div></div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                if isinstance(probs, dict) and probs:
                    bars_html = ""
                    for pk, pv in probs.items():
                        pv_f = min(100.0, max(0.0, float(pv)))
                        plbl = html.escape(pk.replace("_", " ").title())
                        bcol = "linear-gradient(90deg,#f43f5e,#fb7185,#f43f5e)" if ("fung" in pk.lower() or "blight" in pk.lower()) else ("linear-gradient(90deg,#f59e0b,#fbbf24,#f59e0b)" if "stress" in pk.lower() else "linear-gradient(90deg,#22c55e,#4ade80,#22c55e)")
                        bars_html += (
                            f'<div style="margin-bottom:6px;">'
                            f'<div class="bar-meta"><span>{plbl}</span><b>{pv_f:.1f}%</b></div>'
                            f'<div class="bar-rail"><div class="bar-flow" style="width:{pv_f}%;background:{bcol};"></div></div>'
                            f'</div>'
                        )
                    st.markdown(f'<div class="bar-card"><div class="bar-card-title">Random Forest Class Probabilities</div>{bars_html}</div>', unsafe_allow_html=True)
                elif isinstance(env_risk, dict) and env_risk:
                    bars_html = ""
                    for key, title, grad_mid in (
                        ("soil", "Root Moisture Stress", "linear-gradient(90deg,#0284c7,#38bdf8,#0284c7)"),
                        ("humidity", "Fungal Spore Humidity Risk", "linear-gradient(90deg,#d97706,#fbbf24,#d97706)"),
                        ("temperature", "Thermal Canopy Stress", "linear-gradient(90deg,#ea580c,#fb923c,#ea580c)"),
                    ):
                        info = env_risk.get(key, {})
                        pct = min(100, max(0, int(info.get("pct", 0))))
                        lbl = html.escape(str(info.get("label", "")))
                        bcol = "linear-gradient(90deg,#f43f5e,#fb7185,#f43f5e)" if pct >= 75 else (grad_mid if pct >= 45 else "linear-gradient(90deg,#22c55e,#4ade80,#22c55e)")
                        bars_html += (
                            f'<div style="margin-bottom:6px;">'
                            f'<div class="bar-meta"><span>{title} · {lbl}</span><b>{pct}%</b></div>'
                            f'<div class="bar-rail"><div class="bar-flow" style="width:{pct}%;background:{bcol};"></div></div>'
                            f'</div>'
                        )
                    st.markdown(f'<div class="bar-card"><div class="bar-card-title">Sensor-Fusion Environmental Risk Drivers</div>{bars_html}</div>', unsafe_allow_html=True)

            preventive_html = build_preventive_plan(is_sick, sev, int(soil_used), float(temp_used), float(humid_used), autonomous_mode)
            p1, p2, p3 = st.columns(3, gap="small")
            with p1:
                st.markdown(
                    f'<div class="protocol-card" style="border-top:3px solid #38bdf8;">'
                    f'<div class="protocol-head" style="color:#7dd3fc;">🔬 Visual & Sensor Findings</div>'
                    f'{symptoms_html}'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            with p2:
                st.markdown(
                    f'<div class="protocol-card" style="border-top:3px solid #22c55e;">'
                    f'<div class="protocol-head" style="color:#86efac;">💊 Step-by-Step Treatment</div>'
                    f'{remedy_html}'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            with p3:
                st.markdown(
                    f'<div class="protocol-card" style="border-top:3px solid #f59e0b;">'
                    f'<div class="protocol-head" style="color:#fcd34d;">🛡️ Irrigation & Patrol Plan</div>'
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
                '<div class="standby-card">'
                '<div style="font-size:42px;margin-bottom:10px;">🧬</div>'
                '<div style="font-size:17.5px;font-weight:800;color:#ffffff;margin-bottom:6px;">Bio-Helix Pathology Center Ready</div>'
                '<div style="font-size:13px;color:#94a3b8;max-width:500px;margin:0 auto;line-height:1.55;">'
                'Upload a leaf image or click <b>Capture Cam</b> in Module 03.<br>'
                'Side-by-side Grad-CAM lesion attention, leaf tissue ratios, risk drivers, and a 3-column agronomist protocol will appear right here.'
                '</div>'
                '</div>',
                unsafe_allow_html=True,
            )

    # =========================================================================
    # [ 05 ] SESSION SCAN LOG & CSV REPORT
    # =========================================================================
    mod_header("05", "SESSION SCAN LOG & EXPORTABLE FARM REPORT", "AUDIT HISTORY • CSV DOWNLOAD")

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
                file_name="TERRAGENESIS_BioHelix_Report.csv",
                mime="text/csv",
            )
        with dl2:
            if st.button("🗑️ Clear Log", key="btn_clear_hist"):
                clear_scan_history()
                st.rerun()
        with dl3:
            st.markdown(
                f'<div style="color:#94a3b8;font-size:13px;padding-top:9px;">Total plants analyzed in session: <b style="color:#4ade80;">{len(scan_history)}</b></div>',
                unsafe_allow_html=True,
            )
    else:
        st.markdown('<div style="color:#94a3b8;font-size:13px;">No scans recorded yet. Upload a leaf photo or capture from ESP32-CAM above to build your farm report.</div>', unsafe_allow_html=True)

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