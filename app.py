import streamlit as st
import streamlit.components.v1 as components
import requests

st.set_page_config(page_title="DK AI Studio", page_icon="DK", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; }
  .stApp { background: #070b14; color: #f8fafc; }
  #MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
  .block-container { padding-top: 1.4rem; max-width: 1220px; }

  /* Sidebar exact mockup style */
  section[data-testid="stSidebar"] { background: #0a101d; border-right: 1px solid #1e293b; }
  section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
  .dk-logo { font-size: 28px; font-weight: 800; letter-spacing: -1px; color: #3b82f6 !important; line-height: 1; }
  .dk-sub { font-size: 13px; font-weight: 600; color: #f8fafc !important; margin-bottom: 18px; }
  .ws-pill { background: #131c2e; border: 1px solid #1e293b; border-radius: 10px; padding: 9px 12px; font-size: 12.5px; color: #cbd5e1 !important; margin-bottom: 18px; }
  section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 6px; }
  section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent; border: 1px solid transparent; border-radius: 10px;
    padding: 10px 14px; font-size: 13.5px; font-weight: 500; transition: 0.2s; width: 100%;
  }
  section[data-testid="stSidebar"] div[role="radiogroup"] label:hover { background: #131c2e; border-color: #1e293b; }
  section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: #2563eb !important; color: #ffffff !important; font-weight: 600;
  }

  /* Top search bar & hero */
  .top-search { background: #0d1424; border: 1px solid #1e293b; border-radius: 12px; padding: 10px 16px; color: #64748b; font-size: 13px; display: flex; justify-content: space-between; margin-bottom: 18px; }
  .hero-glow {
    background: radial-gradient(circle at 80% 20%, rgba(37,99,235,0.28), rgba(13,20,36,0.96) 55%);
    border: 1px solid #1e293b; border-radius: 16px; padding: 24px 28px; margin-bottom: 18px;
  }
  .dk-card { background: #0d1424; border: 1px solid #1e293b; border-radius: 14px; padding: 18px 20px; margin-bottom: 14px; }
  .dk-card-title { font-size: 14px; font-weight: 600; color: #f8fafc; margin-bottom: 12px; display: flex; justify-content: space-between; }
  .badge-ready { background: rgba(16,185,129,0.16); color: #34d399; border: 1px solid rgba(16,185,129,0.35); padding: 3px 10px; border-radius: 99px; font-size: 11.5px; font-weight: 600; }
  .badge-draft { background: rgba(59,130,246,0.16); color: #60a5fa; border: 1px solid rgba(59,130,246,0.35); padding: 3px 10px; border-radius: 99px; font-size: 11.5px; font-weight: 600; }
  .row-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid #1e293b; font-size: 13px; }
  .row-item:last-child { border-bottom: none; }
  .qa-item { background: #131c2e; border: 1px solid #1e293b; border-radius: 10px; padding: 11px 14px; margin-bottom: 9px; font-size: 13px; font-weight: 500; color: #f1f5f9; display: flex; justify-content: space-between; }

  /* Fix main area labels, radio text & dark textarea */
  .stApp label, .stApp label p, .stApp div[data-testid="stRadio"] label, .stApp div[data-testid="stRadio"] p, .stApp div[data-testid="stWidgetLabel"] p {
    color: #f8fafc !important;
    font-weight: 500 !important;
  }
  .stApp textarea, .stApp input, .stApp div[data-baseweb="select"] > div {
    background-color: #0d1424 !important;
    color: #f8fafc !important;
    border: 1px solid #334155 !important;
    border-radius: 10px !important;
  }
  .stApp textarea::placeholder { color: #64748b !important; }
  .stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #2563eb, #4f46e5) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 10px 22px !important;
  }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="dk-logo">DK</div><div class="dk-sub">DK AI Studio</div>', unsafe_allow_html=True)
    st.markdown('<div class="ws-pill">👤 Personal Workspace</div>', unsafe_allow_html=True)
    page = st.radio("Navigation", ["Overview", "Live AI Avatar (Anam)", "Live Testing", "AI Agents"], label_visibility="collapsed")
    st.markdown("---")
    st.caption("100% Free • Clean Edition")

if page == "Overview":
    st.markdown('<div class="top-search"><span>🔍 Search projects, tools, commands...</span><span>Ctrl K</span></div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="hero-glow">
      <div style="font-size:30px;font-weight:800;margin-bottom:4px;">Your workspace</div>
      <div style="color:#94a3b8;font-size:14px;">Build, test and manage AI experiences in one place.</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("""
    <div class="dk-card">
      <div class="dk-card-title"><span>🕒 Continue where you left off</span></div>
      <div class="row-item">
        <div><b style="color:#f8fafc;">Live AI Avatar</b><br><span style="color:#94a3b8;font-size:12px;">Real-time AI avatar experience</span></div>
        <span class="badge-ready">● Ready</span>
      </div>
    </div>
    """, unsafe_allow_html=True)
    left, right = st.columns([1.7, 1])
    with left:
        st.markdown("""
        <div class="dk-card">
          <div class="dk-card-title"><span>⊞ Recent projects</span><span style="color:#60a5fa;font-size:12px;">View all →</span></div>
          <div class="row-item"><span><b>Live AI Avatar (Anam)</b></span><span class="badge-ready">● Ready</span></div>
          <div class="row-item"><span><b>HackerRank Live Test</b></span><span class="badge-ready">● Passed</span></div>
          <div class="row-item"><span><b>AI Dev Agents</b></span><span class="badge-draft">● Active</span></div>
        </div>
        """, unsafe_allow_html=True)
    with right:
        st.markdown("""
        <div class="dk-card">
          <div class="dk-card-title"><span>⚡ Quick actions</span></div>
          <div class="qa-item"><span>🎥 Open Live Avatar</span><span>→</span></div>
          <div class="qa-item"><span>🤖 Open AI Agents</span><span>→</span></div>
          <div class="qa-item"><span>💻 Start Live Test</span><span>→</span></div>
        </div>
        """, unsafe_allow_html=True)

elif page == "Live AI Avatar (Anam)":
    st.title("🎥 Live AI Interviewer (Anam.ai)")
    st.write("Real-time video aur aawaz ke saath AI mock interview. Button dabayein aur mic permission Allow karein.")
    if st.button("🚀 Start Live Interview", type="primary"):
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

elif page == "AI Agents":
    st.markdown("""
    <div class="hero-glow" style="padding:20px 24px;">
      <div style="font-size:26px;font-weight:800;margin-bottom:4px;">🤖 AI Development Agents</div>
      <div style="color:#94a3b8;font-size:13.5px;">Powered by Gemini • Full Multi-Agent Pipeline (Architect → Coder → Reviewer → Tester)</div>
    </div>
    """, unsafe_allow_html=True)

    api_key = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
    if not api_key:
        st.error("⚠️ Streamlit Secrets mein GEMINI_API_KEY (ya GOOGLE_API_KEY) nahi mili! Kripya add karein.")
        st.stop()

    def call_gemini(system_role, user_prompt):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key.strip()}"
        payload = {
            "contents": [{
                "parts": [{"text": f"Role: {system_role}\n\nTask:\n{user_prompt}"}]
            }]
        }
        r = requests.post(url, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]

    mode = st.radio(
        "Select Mode",
        ["🚀 Full Team Pipeline (All 4 Agents)", "🎯 Single Agent Mode"],
        horizontal=True
    )

    if mode == "🎯 Single Agent Mode":
        selected_agent = st.selectbox(
            "Choose Agent",
            ["Architect Agent", "Coder Agent", "Reviewer Agent", "Tester Agent"]
        )

    task_input = st.text_area(
        "Apna project idea, coding task, ya code yahan likhein:",
        height=120,
        placeholder="Example: Ek Python FastAPI app banao jo user registration aur JWT login handle kare..."
    )

    if st.button("⚡ Run AI Agents", type="primary"):
        if not task_input.strip():
            st.warning("Kripya pehle koi task ya code likhein!")
        else:
            roles = {
                "Architect Agent": "You are a Senior Software Architect. Design a clean system architecture, folder structure, tech stack, and step-by-step plan. Be concise and practical.",
                "Coder Agent": "You are a Principal Software Engineer. Write clean, production-ready, well-commented code based on the requirements and architecture.",
                "Reviewer Agent": "You are a Security & Code Reviewer. Identify bugs, edge cases, security risks, and performance improvements. Provide exact fixes.",
                "Tester Agent": "You are a QA Automation Engineer. Write comprehensive unit tests (e.g., pytest) and edge-case test scenarios."
            }
            results = {}
            prog = st.progress(0)
            status = st.empty()

            try:
                if mode == "🚀 Full Team Pipeline (All 4 Agents)":
                    status.info("🏗️ Architect Agent kaam kar raha hai...")
                    results["Architect"] = call_gemini(roles["Architect Agent"], task_input)
                    prog.progress(25)

                    status.info("💻 Coder Agent code likh raha hai...")
                    results["Coder"] = call_gemini(roles["Coder Agent"], f"User Task:\n{task_input}\n\nArchitecture:\n{results['Architect']}")
                    prog.progress(50)

                    status.info("🔍 Reviewer Agent bugs aur security check kar raha hai...")
                    results["Reviewer"] = call_gemini(roles["Reviewer Agent"], f"User Task:\n{task_input}\n\nCode:\n{results['Coder']}")
                    prog.progress(75)

                    status.info("🧪 Tester Agent test cases bana raha hai...")
                    results["Tester"] = call_gemini(roles["Tester Agent"], f"User Task:\n{task_input}\n\nCode:\n{results['Coder']}")
                    prog.progress(100)
                    status.success("✅ Chaaron Agents ne kaam poora kar diya!")

                    t1, t2, t3, t4 = st.tabs(["🏗️ Architect", "💻 Coder", "🔍 Reviewer", "🧪 Tester"])
                    with t1: st.markdown(results["Architect"])
                    with t2: st.markdown(results["Coder"])
                    with t3: st.markdown(results["Reviewer"])
                    with t4: st.markdown(results["Tester"])

                    full_md = "\n\n---\n\n".join([f"# {k} Agent\n\n{v}" for k, v in results.items()])
                    st.download_button("📥 Download Full Report (.md)", full_md, file_name="dk_ai_agents_report.md", mime="text/markdown")
                else:
                    status.info(f"⚡ {selected_agent} kaam kar raha hai...")
                    out = call_gemini(roles[selected_agent], task_input)
                    prog.progress(100)
                    status.success(f"✅ {selected_agent} Done!")
                    st.markdown(out)
                    st.download_button("📥 Download Output (.md)", out, file_name="agent_output.md", mime="text/markdown")
            except Exception as e:
                st.error(f"Gemini API Error: {e}")
elif page == "Live Testing":
    st.title("💻 Live Coding Test")
    st.info("Aapka HackerRank-style proctored workspace yahan ready hai.")



