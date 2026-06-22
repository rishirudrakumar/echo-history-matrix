import streamlit as st
import json
import pandas as pd
import asyncio
import sys
from simulator import run_local_history_simulation, LocalButterflySimulation

# --- SILENCE WINDOWS PROACTOR CONNECTION LOST ASYNCIO NOISE ---
if sys.platform == 'win32':
    from asyncio.proactor_events import _ProactorBasePipeTransport
    orig_call_connection_lost = _ProactorBasePipeTransport._call_connection_lost
    def patched_call_connection_lost(self, exc=None):
        try: orig_call_connection_lost(self, exc)
        except (ConnectionResetError, ConnectionAbortedError): pass
    _ProactorBasePipeTransport._call_connection_lost = patched_call_connection_lost

st.set_page_config(page_title="EchoHistory Matrix", layout="wide")

# --- CYBERPUNK HUD CUSTOM ENGINE INJECTION CSS ---
st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at 50% 50%, #0d1527 0%, #050914 100%) !important;
        color: #e2e8f0 !important;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }
    h1, h2, h3 {
        color: #00ffcc !important;
        text-shadow: 0 0 12px rgba(0, 255, 204, 0.4);
        font-family: 'Courier New', monospace;
        font-weight: bold;
    }
    .macro-box {
        background: rgba(22, 31, 54, 0.6);
        border: 1px solid rgba(0, 255, 204, 0.2);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        backdrop-filter: blur(8px);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
    }
    div.stButton > button {
        background: linear-gradient(135deg, #111a2e 0%, #060d1a 100%) !important;
        color: #00ffcc !important;
        border: 1px solid #00ffcc !important;
        box-shadow: 0 0 8px rgba(0, 255, 204, 0.2) !important;
        border-radius: 8px !important;
        padding: 14px 20px !important;
        font-weight: bold !important;
        font-family: 'Courier New', monospace !important;
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 0 20px rgba(0, 255, 204, 0.6) !important;
        background: #00ffcc !important;
        color: #050914 !important;
    }
    div.stButton > button[data-testid="baseButton-primary"] {
        background: linear-gradient(135deg, #00ffcc 0%, #00bcff 100%) !important;
        color: #050914 !important;
        border: none !important;
        box-shadow: 0 0 15px rgba(0, 255, 204, 0.4) !important;
    }
    div.stButton > button[data-testid="baseButton-primary"]:hover {
        box-shadow: 0 0 25px rgba(0, 255, 204, 0.8) !important;
        transform: scale(1.02) !important;
    }
    .map-square-node {
        display: flex;
        align-items: center;
        justify-content: center;
        height: 100px;
        color: #ffffff;
        font-weight: bold;
        font-family: 'Courier New', monospace;
        border-radius: 10px;
        text-shadow: 2px 2px 4px #000;
        border: 1px solid rgba(255,255,255,0.1);
        transition: all 0.5s ease;
    }
    @keyframes pulse-glow {
        0%, 100% { box-shadow: 0 0 8px rgba(255, 51, 51, 0.4); opacity: 0.8; }
        50% { box-shadow: 0 0 25px rgba(255, 51, 51, 0.9); opacity: 1; }
    }
    @keyframes stable-wave {
        0%, 100% { box-shadow: 0 0 8px rgba(0, 255, 204, 0.3); }
        50% { box-shadow: 0 0 20px rgba(0, 255, 204, 0.6); }
    }
    @keyframes flicker-break {
        0%, 100% { opacity: 1; box-shadow: 0 0 15px rgba(222, 191, 90, 0.6); }
        24%, 26%, 71% { opacity: 0.2; }
        25%, 27%, 72% { opacity: 1; }
    }
    .pulse_danger { animation: pulse-glow 2s infinite ease-in-out; border: 1px solid #ff3333 !important; }
    .stable_grow { animation: stable-wave 3s infinite ease-in-out; border: 1px solid #00ffcc !important; }
    .flicker_collapse { animation: flicker-break 4s infinite; border: 1px solid #debf5a !important; }
    .ticker-bar {
        background: rgba(6, 13, 26, 0.8);
        border-top: 1px solid #00ffcc;
        border-bottom: 1px solid #00ffcc;
        padding: 8px 0;
        font-family: 'Courier New', monospace;
        color: #00ffcc;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("<h1>⏳ ECHO-HISTORY ENGINE // CORE MATRIX v4.5</h1>", unsafe_allow_html=True)

# Initialize Session Memory States
if "raw_json_state" not in st.session_state: st.session_state.raw_json_state = None
if "timeline_history" not in st.session_state: st.session_state.timeline_history = []
if "stability_chart_data" not in st.session_state: st.session_state.stability_chart_data = []

# --- DEEP INTELLIGENCE DOSSIER MODAL OVERLAY ---
@st.dialog("📋 SECURE DATABANK ACCESS // DOSSIER DEPLOYED")
def show_region_dossier(region_data):
    st.markdown(f"<h2 style='color:#00ffcc; margin-top:0;'>📁 INTERCEPTED MEMORY BLOCK: {region_data.region_name}</h2>", unsafe_allow_html=True)
    st.markdown(f"**Geopolitical Index Key:** `{region_data.region_id}` | **Dynamic Vector:** `{region_data.animation_style.upper()}`")
    st.markdown("<hr style='border: 1px solid rgba(0,255,204,0.2);'>", unsafe_allow_html=True)
    st.write(region_data.deep_intelligence_dossier)
    if st.button("Disconnect Terminal Sync", use_container_width=True): st.rerun()

# --- SIDEBAR CONTROL HUD ---
st.sidebar.markdown("<h3 style='text-align:center;'>🕹️ HUD CONTROLS</h3>", unsafe_allow_html=True)

if st.session_state.raw_json_state is None:
    st.sidebar.subheader("Seed Point of Divergence")
    user_input = st.sidebar.text_area("Initialize Temporal Shift Event String:", value="shivaji maharaj never escapes from aurangzeb jail")
    if st.sidebar.button("💥 Boot Alternate Timeline", use_container_width=True) and user_input:
        with st.spinner("🤖 Simulating initial temporal ripple vectors..."):
            raw_res = run_local_history_simulation(user_input)
            st.session_state.raw_json_state = raw_res
            st.session_state.timeline_history.append(f"Origin Point: {user_input}")
            try:
                parsed = LocalButterflySimulation.model_validate_json(raw_res)
                st.session_state.stability_chart_data.append({"Timeline Milestone": parsed.detected_era, "Instability Index": max(0, min(100, parsed.global_tension_score))})
            except:
                st.session_state.stability_chart_data.append({"Timeline Milestone": "Origin Point", "Instability Index": 50})
            st.rerun()

if st.session_state.raw_json_state is not None:
    st.sidebar.subheader("✍️ Override Manual Insertion")
    time_skip_input = st.sidebar.text_input("Force custom intervention command:")
    if st.sidebar.button("⚡ Inject Custom Vector", use_container_width=True) and time_skip_input:
        with st.spinner("🧠 Recalculating timeline vectors..."):
            raw_res = run_local_history_simulation(time_skip_input, current_history_state=st.session_state.raw_json_state)
            st.session_state.raw_json_state = raw_res
            st.session_state.timeline_history.append(f"Manual Leap: {time_skip_input}")
            try:
                parsed = LocalButterflySimulation.model_validate_json(raw_res)
                st.session_state.stability_chart_data.append({"Timeline Milestone": parsed.detected_era, "Instability Index": max(0, min(100, parsed.global_tension_score))})
            except:
                st.session_state.stability_chart_data.append({"Timeline Milestone": f"Leap {len(st.session_state.timeline_history)}", "Instability Index": 50})
            st.rerun()
            
    if st.sidebar.button("🔄 Wipe System Memory", type="secondary", use_container_width=True):
        st.session_state.raw_json_state, st.session_state.timeline_history, st.session_state.stability_chart_data = None, [], []
        st.rerun()

if st.session_state.timeline_history:
    st.sidebar.markdown("<hr style='border: 1px solid rgba(0,255,204,0.1);'>", unsafe_allow_html=True)
    st.sidebar.write("### 📜 CHRONOLOGY LOGS")
    for log in st.session_state.timeline_history: st.sidebar.caption(f"⚙️ {log}")

# --- MAIN DASHBOARD VISUALIZATION ---
if st.session_state.raw_json_state:
    try:
        state = LocalButterflySimulation.model_validate_json(st.session_state.raw_json_state)
        c1, c2 = st.columns([3, 1])
        with c1:
            st.markdown(f"### 📍 CURRENT ERA MATRIX // {state.detected_era.upper()}")
            st.markdown(f"<div class='macro-box'>🌐 <b>Macro-Trajectory:</b> {state.core_butterfly_effect}</div>", unsafe_allow_html=True)
        with c2:
            st.markdown("### ⚡ VOLATILITY")
            st.progress(max(0, min(100, state.global_tension_score)) / 100)
            st.metric(label="System Tension Index", value=f"{state.global_tension_score}/100")

        ticker_html = " || ".join([f"[ALERT] {h.upper()}" for h in state.news_ticker_headlines])
        st.markdown(f"<div class='ticker-bar'><marquee scrollamount='5'>{ticker_html}</marquee></div><br>", unsafe_allow_html=True)

        map_colors = { "REG_NORTH": "#333", "REG_SOUTH": "#333", "REG_EAST": "#333", "REG_WEST": "#333", "REG_CENTRAL": "#333" }
        map_anims = { "REG_NORTH": "", "REG_SOUTH": "", "REG_EAST": "", "REG_WEST": "", "REG_CENTRAL": "" }
        for r in state.impacted_regions:
            if r.region_id in map_colors:
                map_colors[r.region_id] = r.map_color_hex
                map_anims[r.region_id] = r.animation_style

        map_col, text_col = st.columns([5, 4])
        with map_col:
            st.write("##### 🗺️ STRUCTURAL MAP BLUEPRINT MATRIX")
            r1_1, r1_2, r1_3 = st.columns(3)
            r2_1, r2_2, r2_3 = st.columns(3)
            r3_1, r3_2, r3_3 = st.columns(3)
            with r1_2: st.markdown(f"<div class='map-square-node {map_anims['REG_NORTH']}' style='background-color: {map_colors['REG_NORTH']};'>NORTH ZONE</div>", unsafe_allow_html=True)
            with r2_1: st.markdown(f"<div class='map-square-node {map_anims['REG_WEST']}' style='background-color: {map_colors['REG_WEST']};'>WEST ZONE</div>", unsafe_allow_html=True)
            with r2_2: st.markdown(f"<div class='map-square-node {map_anims['REG_CENTRAL']}' style='background-color: {map_colors['REG_CENTRAL']}; box-shadow: inset 0 0 15px rgba(0,255,204,0.5);'>CENTRAL CORE</div>", unsafe_allow_html=True)
            with r2_3: st.markdown(f"<div class='map-square-node {map_anims['REG_EAST']}' style='background-color: {map_colors['REG_EAST']};'>EAST ZONE</div>", unsafe_allow_html=True)
            with r3_2: st.markdown(f"<div class='map-square-node {map_anims['REG_SOUTH']}' style='background-color: {map_colors['REG_SOUTH']};'>SOUTH ZONE</div>", unsafe_allow_html=True)

        with text_col:
            st.write("##### 📜 LOCAL ZONE OVERVIEWS (CLICK FOR INTEL BRIEF)")
            for region in state.impacted_regions:
                if st.button(f"📊 {region.region_name} [{region.region_id}] — {region.what_happened}", key=f"btn_{region.region_id}", use_container_width=True):
                    show_region_dossier(region)
        
        st.markdown("<hr style='border: 1px solid rgba(0,255,204,0.1);'>", unsafe_allow_html=True)
        st.write("##### 🔮 DETECTED CHRONOLOGY DIVERGENCE VECTORS // SELECT NEXT ACTION")
        choice_cols = st.columns(3)
        for idx, choice in enumerate(state.future_interventions):
            with choice_cols[idx]:
                st.markdown(f"<div style='background:rgba(255,255,255,0.03); padding:12px; border-radius:6px; min-height:65px; font-size:0.9rem; border-left:3px solid #00ffcc;'>🛰️ <i>{choice.consequence_preview}</i></div>", unsafe_allow_html=True)
                st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
                if st.button(f"🎯 {choice.label.upper()}", key=f"action_{choice.choice_id}", use_container_width=True, type="primary"):
                    with st.spinner("💥 Quantum calculations running..."):
                        raw_res = run_local_history_simulation(choice.label, current_history_state=st.session_state.raw_json_state)
                        st.session_state.raw_json_state = raw_res
                        st.session_state.timeline_history.append(f"Selected Choice: {choice.label}")
                        try:
                            parsed_next = LocalButterflySimulation.model_validate_json(raw_res)
                            st.session_state.stability_chart_data.append({"Timeline Milestone": parsed_next.detected_era, "Instability Index": max(0, min(100, parsed_next.global_tension_score))})
                        except:
                            st.session_state.stability_chart_data.append({"Timeline Milestone": f"Choice {choice.choice_id}", "Instability Index": 50})
                        st.rerun()

        st.markdown("<hr style='border: 1px solid rgba(0,255,204,0.1);'>", unsafe_allow_html=True)
        st.write("##### 📈 TEMPORAL RADIAL INSTABILITY CHRONO-GRAPH")
        if st.session_state.stability_chart_data:
            df = pd.DataFrame(st.session_state.stability_chart_data).set_index("Timeline Milestone")
            st.line_chart(df, y="Instability Index", color="#00ffcc")
                
    except Exception as e:
        st.error(f"⚠️ Temporal Schema Desynchronization Error.")
        if st.button("🔄 Direct System Flush"):
            st.session_state.raw_json_state, st.session_state.timeline_history, st.session_state.stability_chart_data = None, [], []
            st.rerun()
else:
    st.warning("🔮 System Status: Offline. Awaiting initial temporal prompt configuration via the sidebar panel.")