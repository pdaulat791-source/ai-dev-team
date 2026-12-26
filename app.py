import streamlit as st
import requests

st.set_page_config(page_title="DK AI Studio", page_icon="DK", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; }

  /* Hide default Streamlit chrome & collapsible sidebar */
  #MainMenu, footer, header[data-testid="stHeader"], section[data-testid="stSidebar"], [data-testid="collapsedControl"] {
    display: none !important;
  }

  /* Exact ChatGPT Mobile AMOLED Black Background */
  .stApp { background-color: #000000 !important; color: #f5f5f5 !important; }
  .block-container { padding: 0.75rem 1.2rem 1.5rem 0.75rem !important; max-width: 100% !important; }

  /* Fixed Left Sidebar Column ONLY (Top-level horizontal block) */
  .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stHorizontalBlock"] > div:first-child > div[data-testid="stVerticalBlock"],
  .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="element-container"] + div[data-testid="stHorizontalBlock"] > div:first-child > div[data-testid="stVerticalBlock"] {
    background-color: #171717 !important;
    border: 1px solid #262626 !important;
    border-radius: 18px !important;
    padding: 18px 14px !important;
    min-height: 92vh !important;
  }
  /* Keep inner columns (like top bar) transparent */
  div[data-testid="stHorizontalBlock"] div[data-testid="stHorizontalBlock"] > div:first-child > div[data-testid="stVerticalBlock"] {
    background-color: transparent !important;
    border: none !important;
    padding: 0 !important;
    min-height: auto !important;
  }

  .cg-brand { font-size: 21px; font-weight: 700; color: #ffffff; letter-spacing: -0.3px; }
  .cg-search-icon {
    width: 34px; height: 34px; border-radius: 50%; background: #262626;
    display: flex; align-items: center; justify-content: center; color: #ececec; font-size: 14px;
  }
  .cg-divider { height: 1px; background: #2a2a2a; margin: 14px 0; }
  .cg-section-label { font-size: 11px; color: #8e8e8e; text-transform: uppercase; letter-spacing: 0.6px; margin: 8px 4px; }

  /* Sidebar Radio / Nav Buttons */
  div[data-testid="stHorizontalBlock"] > div:first-child .stButton > button {
    background-color: transparent !important;
    color: #ececec !important;
    border: none !important;
    border-radius: 10px !important;
    text-align: left !important;
    justify-content: flex-start !important;
    padding: 10px 12px !important;
    font-size: 14.5px !important;
    font-weight: 500 !important;
  }
  div[data-testid="stHorizontalBlock"] > div:first-child .stButton > button:hover {
    background-color: #262626 !important;
    color: #ffffff !important;
  }
  div[data-testid="stHorizontalBlock"] > div:first-child .stButton > button[kind="primary"] {
    background-color: #3b82f6 !important;
    color: #ffffff !important;
    border-radius: 999px !important;
    justify-content: center !important;
    font-weight: 600 !important;
  }

  /* User DP Badge */
  .cg-dp {
    width: 38px; height: 38px; border-radius: 50%; background: #f59e0b; color: #000000;
    font-weight: 700; font-size: 13px; display: flex; align-items: center; justify-content: center; margin: auto;
  }

  /* Top Bar Pills */
  .cg-top-pill {
    display: inline-block; background: #1f2937; color: #93c5fd; border: 1px solid #374151;
    border-radius: 999px; padding: 6px 16px; font-size: 13px; font-weight: 600;
  }
  .cg-top-circle {
    width: 36px; height: 36px; border-radius: 50%; background: #1c1c1c; border: 1px solid #2f2f2f;
    display: flex; align-items: center; justify-content: center; color: #ececec; font-size: 15px;
  }

  /* Single Pill Input Bar & Blue Circular Send Button */
  .stApp div[data-baseweb="input"], .stApp div[data-baseweb="base-input"] {
    background-color: #1f1f1f !important;
    border: 1px solid #333333 !important;
    border-radius: 999px !important;
    overflow: hidden !important;
  }
  .stApp input {
    background-color: #1f1f1f !important; color: #f5f5f5 !important;
    border: none !important; padding: 12px 18px !important; font-size: 15px !important;
  }
  .stApp textarea, .stApp div[data-baseweb="select"] > div {
    background-color: #1f1f1f !important; color: #f5f5f5 !important;
    border: 1px solid #333333 !important; border-radius: 20px !important; padding: 12px 16px !important;
  }
  .stApp input::placeholder, .stApp textarea::placeholder { color: #8e8e8e !important; }
  .stApp label, .stApp label p, .stApp div[data-testid="stRadio"] label, .stApp div[data-testid="stRadio"] p, .stApp div[data-testid="stWidgetLabel"] p {
    color: #f5f5f5 !important; font-weight: 500 !important;
  }

  /* Primary Send Button (Blue Pill) */
  .stButton > button[kind="primary"] {
    background-color: #3b82f6 !important; color: #ffffff !important;
    border: none !important; border-radius: 999px !important; font-weight: 600 !important;
  }
  .stButton > button[kind="primary"]:hover { background-color: #2563eb !important; }
  .stButton > button {
    background-color: #1f1f1f !important; color: #f5f5f5 !important;
    border: 1px solid #333333 !important; border-radius: 999px !important; font-weight: 500 !important;
  }
</style>
""", unsafe_allow_html=True)

PAGES = ["Overview", "Live AI Avatar (Anam)", "Live Testing", "AI Agents"]
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Overview"

# Locked 2-Column Layout (Always Visible Sidebar + Main AMOLED Screen)
col_sidebar, col_main = st.columns([1.05, 3.2], gap="large")

with col_sidebar:
    st.markdown("""
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
      <div class="cg-brand">DK AI Studio</div>
      <div class="cg-search-icon">🔍</div>
    </div>
    """, unsafe_allow_html=True)

    for label, p_name in [
        ("🏠  Overview", "Overview"),
        ("🎥  Live AI Avatar (Anam)", "Live AI Avatar (Anam)"),
        ("💻  Live Testing", "Live Testing"),
        ("🤖  AI Agents", "AI Agents"),
    ]:
        if st.button(label, key=f"nav_{p_name}", use_container_width=True):
            st.session_state.nav_page = p_name
            st.rerun()

    st.markdown('<div class="cg-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="cg-section-label">Active Engine</div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:13px;color:#b4b4b4;padding:4px 8px;">✦ Gemini 2.5 Flash</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:34vh;'></div>", unsafe_allow_html=True)
    b1, b2 = st.columns([2.4, 1])
    with b1:
        if st.button("✎  Chat", type="primary", use_container_width=True, key="btn_new_chat"):
            st.session_state.nav_page = "AI Agents"
            st.rerun()
    with b2:
        st.markdown('<div class="cg-dp">DP</div>', unsafe_allow_html=True)

page = st.session_state.nav_page

with col_main:
    # ChatGPT-style Top Bar
    t_left, t_mid, t_right = st.columns([1, 4, 1])
    with t_left:
        st.markdown('<div class="cg-top-circle">＝</div>', unsafe_allow_html=True)
    with t_mid:
        st.markdown(f'<div style="text-align:center;"><span class="cg-top-pill">✦ {page} • Gemini 2.5 Flash</span></div>', unsafe_allow_html=True)
    with t_right:
        st.markdown('<div style="display:flex;justify-content:flex-end;"><div class="cg-top-circle">↻</div></div>', unsafe_allow_html=True)

    if page == "Overview":
        st.markdown("<div style='height:62vh;'></div>", unsafe_allow_html=True)
        ic1, ic2 = st.columns([6.5, 0.9])
        with ic1:
            quick_prompt = st.text_input("Ask DK AI", placeholder="+   Ask DK AI", label_visibility="collapsed")
        with ic2:
            if st.button("↑", type="primary", use_container_width=True, key="overview_send"):
                if quick_prompt.strip():
                    st.session_state.prefill_task = quick_prompt
                    st.session_state.nav_page = "AI Agents"
                    st.rerun()

    elif page == "AI Agents":
        st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
        api_key = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
        if not api_key:
            st.error("⚠️ Streamlit Secrets mein GEMINI_API_KEY (ya GOOGLE_API_KEY) nahi mili!")
            st.stop()

        def call_gemini(system_role, user_prompt):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key.strip()}"
            payload = {"contents": [{"parts": [{"text": f"Role: {system_role}\n\nTask:\n{user_prompt}"}]}]}
            r = requests.post(url, json=payload, timeout=60)
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]

        mode = st.radio("Mode", ["Full Team Pipeline (All 4 Agents)", "Single Agent Mode"], horizontal=True)
        if mode == "Single Agent Mode":
            selected_agent = st.selectbox("Choose Agent", ["Architect Agent", "Coder Agent", "Reviewer Agent", "Tester Agent"])

        default_text = st.session_state.pop("prefill_task", "")
        task_input = st.text_area("Message", value=default_text, height=130, placeholder="+   Ask DK AI Agents...", label_visibility="collapsed")

        if st.button("Send ↑", type="primary"):
            if not task_input.strip():
                st.warning("Pehle koi task ya code likhein!")
            else:
                roles = {
                    "Architect Agent": "You are a Senior Software Architect. Design a clean system architecture, folder structure, tech stack, and step-by-step plan.",
                    "Coder Agent": "You are a Principal Software Engineer. Write clean, production-ready, well-commented code.",
                    "Reviewer Agent": "You are a Security & Code Reviewer. Identify bugs, edge cases, security risks, and exact fixes.",
                    "Tester Agent": "You are a QA Automation Engineer. Write comprehensive unit tests (pytest) and edge-case scenarios."
                }
                results = {}
                prog = st.progress(0)
                status = st.empty()
                try:
                    if mode == "Full Team Pipeline (All 4 Agents)":
                        status.info("Architect Agent...")
                        results["Architect"] = call_gemini(roles["Architect Agent"], task_input)
                        prog.progress(25)

                        status.info("Coder Agent...")
                        results["Coder"] = call_gemini(roles["Coder Agent"], f"User Task:\n{task_input}\n\nArchitecture:\n{results['Architect']}")
                        prog.progress(50)

                        status.info("Reviewer Agent...")
                        results["Reviewer"] = call_gemini(roles["Reviewer Agent"], f"User Task:\n{task_input}\n\nCode:\n{results['Coder']}")
                        prog.progress(75)

                        status.info("Tester Agent...")
                        results["Tester"] = call_gemini(roles["Tester Agent"], f"User Task:\n{task_input}\n\nCode:\n{results['Coder']}")
                        prog.progress(100)
                        status.success("Done!")

                        t1, t2, t3, t4 = st.tabs(["Architect", "Coder", "Reviewer", "Tester"])
                        with t1: st.markdown(results["Architect"])
                        with t2: st.markdown(results["Coder"])
                        with t3: st.markdown(results["Reviewer"])
                        with t4: st.markdown(results["Tester"])

                        full_md = "\n\n---\n\n".join([f"# {k} Agent\n\n{v}" for k, v in results.items()])
                        st.download_button("Download Report (.md)", full_md, file_name="dk_ai_agents_report.md", mime="text/markdown")
                    else:
                        status.info(f"{selected_agent}...")
                        out = call_gemini(roles[selected_agent], task_input)
                        prog.progress(100)
                        status.success("Done!")
                        st.markdown(out)
                        st.download_button("Download Output (.md)", out, file_name="agent_output.md", mime="text/markdown")
                except Exception as e:
                    st.error(f"Gemini API Error: {e}")

    elif page == "Live AI Avatar (Anam)":
        st.markdown("<div style='height:30px;'></div>", unsafe_allow_html=True)
        if st.button("Start Live Interview", type="primary"):
            if "ANAM_API_KEY" not in st.secrets:
                st.error("ANAM_API_KEY Streamlit Secrets mein nahi mili!")
            else:
                try:
                    resp = requests.post(
                        "https://api.anam.ai/v1/auth/session-token",
                        headers={"Authorization": f"Bearer {st.secrets['ANAM_API_KEY'].strip()}", "Content-Type": "application/json"},
                        json={"personaConfig": {
                            "name": "HackerRank AI Interviewer",
                            "avatarId": "071b0286-4cce-4808-bee2-e642f1062de3",
                            "voiceId": "de23e340-1416-4dd8-977d-065a7ca11697",
                            "llmId": "a7cf662c-2ace-4de1-a21e-ef0fbf144bb7",
                            "systemPrompt": "You are a strict yet helpful technical interviewer like HackerRank."
                        }},
                        timeout=15
                    )
                    resp.raise_for_status()
                    token = resp.json().get("sessionToken", "")
                    st.success("✅ Anam AI Interviewer Connected!")
                    st.code(f"Session Token Active: {token[:24]}...", language="text")
                except Exception as e:
                    st.error(f"Anam connect error: {e}")

    elif page == "Live Testing":
        st.markdown("<div style='height:30px;'></div>", unsafe_allow_html=True)
        st.info("Yahan aapka HackerRank-style workspace ready hai.")

