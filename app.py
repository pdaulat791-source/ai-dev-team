import streamlit as st
import streamlit.components.v1 as components
import requests

st.set_page_config(page_title="DK AI Studio", page_icon="👑", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .stApp { background-color: #0b1120; color: #f1f5f9; }
    section[data-testid="stSidebar"] { background-color: #0f172a; border-right: 1px solid #1e293b; }
    .brand-title { font-size: 24px; font-weight: 800; color: #38bdf8; margin-bottom: 4px; }
    .brand-sub { font-size: 12px; color: #94a3b8; margin-bottom: 20px; }
    .hero-card { background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); border: 1px solid #334155; border-radius: 14px; padding: 28px; margin-bottom: 20px; }
    .agent-card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 18px; height: 100%; }
    .agent-title { font-size: 16px; font-weight: 700; color: #38bdf8; margin-bottom: 6px; }
    .agent-desc { font-size: 13px; color: #cbd5e1; line-height: 1.5; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="brand-title">👑 DK AI Studio</div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-sub">Build • Create • Innovate</div>', unsafe_allow_html=True)
    page = st.radio("Navigation", ["Home", "Live AI Avatar (Anam)", "Live Testing", "AI Agents"], label_visibility="collapsed")
    st.markdown("---")
    st.caption("100% Free • Clean Edition")

if page == "Home":
    st.markdown("""
    <div class="hero-card">
        <h1 style="margin:0; color:#f8fafc; font-size:32px;">👑 DK AI Studio</h1>
        <p style="color:#94a3b8; font-size:15px; margin-top:8px;">Real-Time AI Video Interviewer, Proctored Live Coding Judge & Multi-Agent Dev Team.</p>
    </div>
    """, unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="agent-card"><div class="agent-title">🎥 Live AI Avatar</div><div class="agent-desc">Real-time voice aur video ke saath Anam.ai powered technical mock interview.</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="agent-card"><div class="agent-title">💻 Live Testing</div><div class="agent-desc">HackerRank-style proctored coding test with sequential lock, auto anti-cheat & PDF report.</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="agent-card"><div class="agent-title">🤖 AI Agents</div><div class="agent-desc">Architect, Coder, Reviewer & Tester agents ek hi clean workspace mein.</div></div>', unsafe_allow_html=True)

elif page == "Live AI Avatar (Anam)":
    st.title("🎥 Live AI Interviewer (Anam.ai)")
    st.write("Real-time video aur aawaz ke saath AI mock interview. Neeche button dabayein aur mic permission Allow karein.")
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

elif page == "Live Testing":
    _hr_html = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, sans-serif; }
  body { background: #0e141e; color: #e2e8f0; height: 640px; overflow: hidden; }
  .reg-overlay { position: relative; width: 100%; height: 100%; background: #0e141e; display: flex; align-items: center; justify-content: center; }
  .reg-card { width: 420px; background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 26px; }
  .reg-card h2 { font-size: 20px; color: #38bdf8; margin-bottom: 6px; }
  .reg-card p { font-size: 12.5px; color: #94a3b8; margin-bottom: 16px; }
  .reg-field { margin-bottom: 12px; }
  .reg-field label { display: block; font-size: 12px; color: #cbd5e1; margin-bottom: 4px; font-weight: 600; }
  .reg-field input, .reg-field textarea { width: 100%; padding: 9px 11px; border-radius: 6px; border: 1px solid #475569; background: #0f172a; color: #f1f5f9; font-size: 13px; }
  .reg-err { color: #f87171; font-size: 12px; margin-bottom: 8px; display: none; }
  .btn-start { width: 100%; padding: 11px; border: none; border-radius: 6px; background: #0284c7; color: #fff; font-weight: 700; font-size: 14px; cursor: pointer; }
  .hr-wrap { display: none; height: 100%; border: 1px solid #2d3748; border-radius: 10px; overflow: hidden; }
  .sidebar { width: 64px; background: #141c2b; border-right: 1px solid #2d3748; display: flex; flex-direction: column; align-items: center; padding: 12px 4px; gap: 12px; }
  .timer { background: #1e293b; color: #38bdf8; font-size: 11px; font-weight: 700; padding: 6px 4px; border-radius: 6px; text-align: center; width: 54px; }
  .q-btn { width: 38px; height: 38px; border-radius: 6px; border: 1px solid #334155; background: #0f172a; color: #94a3b8; font-weight: 700; cursor: pointer; font-size: 13px; }
  .q-btn.active { background: #0ea5e9; color: #fff; }
  .q-btn.done { background: #15803d; color: #fff; }
  .q-btn.locked { opacity: 0.45; cursor: not-allowed; }
  .prob-pane { width: 42%; background: #f8fafc; color: #1e293b; padding: 18px; overflow-y: auto; border-right: 1px solid #cbd5e1; }
  .cand-bar { font-size: 11.5px; color: #475569; background: #e2e8f0; padding: 6px 10px; border-radius: 6px; margin-bottom: 10px; }
  .prob-pane h2 { font-size: 18px; color: #0f172a; margin-bottom: 8px; }
  .prob-pane pre { background: #e2e8f0; padding: 8px 10px; border-radius: 6px; font-size: 12px; margin: 6px 0; }
  .cheat-pill { margin-top: 12px; padding: 8px 10px; border-radius: 6px; font-size: 12px; font-weight: 600; background: #dcfce7; color: #166534; }
  .cheat-pill.warn { background: #fee2e2; color: #991b1b; }
  .code-pane { flex: 1; display: flex; flex-direction: column; background: #1e1e1e; }
  .topbar { height: 42px; background: #252526; display: flex; align-items: center; justify-content: space-between; padding: 0 14px; font-size: 12.5px; }
  .score-badge { background: #0f172a; border: 1px solid #38bdf8; color: #38bdf8; padding: 3px 10px; border-radius: 12px; font-weight: 700; }
  .editor-wrap { flex: 1; display: flex; overflow: hidden; }
  .lines { width: 40px; background: #1e1e1e; color: #6e7681; padding: 12px 6px; text-align: right; font-family: Consolas, monospace; font-size: 13px; line-height: 1.5; }
  textarea#editor { flex: 1; background: #1e1e1e; color: #d4d4d4; border: none; outline: none; padding: 12px; font-family: Consolas, monospace; font-size: 13px; line-height: 1.5; resize: none; }
  .console { height: 110px; background: #141820; border-top: 1px solid #334155; padding: 10px 14px; font-family: Consolas, monospace; font-size: 12px; overflow-y: auto; }
  .bottombar { height: 50px; background: #1e293b; border-top: 1px solid #334155; display: flex; align-items: center; justify-content: space-between; padding: 0 12px; }
  .btn-group { display: flex; gap: 8px; }
  .btn { padding: 7px 13px; border-radius: 6px; border: none; font-weight: 600; font-size: 12.5px; cursor: pointer; }
  .btn-run { background: #334155; color: #f1f5f9; }
  .btn-test { background: #0284c7; color: #fff; }
  .btn-submit { background: #16a34a; color: #fff; }
  .btn-pdf { background: #9333ea; color: #fff; }
  .disq { position: fixed; inset: 0; background: rgba(15, 23, 42, 0.96); display: none; align-items: center; justify-content: center; flex-direction: column; z-index: 99; color: #ef4444; text-align: center; }
</style>
</head>
<body>
<div class="reg-overlay" id="reg-overlay">
  <div class="reg-card">
    <h2>📝 Candidate Registration</h2>
    <p>Test shuru karne se pehle apni details bharein. Yeh aapki final PDF report mein dikhegi.</p>
    <div class="reg-field"><label>Full Name *</label><input type="text" id="cand-name" placeholder="e.g. Daulat Prajapat"></div>
    <div class="reg-field"><label>Email Address *</label><input type="email" id="cand-email" placeholder="e.g. name@example.com"></div>
    <div class="reg-field"><label>Phone Number *</label><input type="text" id="cand-phone" placeholder="e.g. 9876543210"></div>
    <div class="reg-field"><label>Address / City *</label><textarea id="cand-addr" rows="2" placeholder="City, State"></textarea></div>
    <div class="reg-err" id="reg-err">⚠️ Kripya sabhi fields bharein!</div>
    <button class="btn-start" onclick="startTest()">Start Live Coding Test →</button>
  </div>
</div>
<div class="hr-wrap" id="hr-wrap">
  <div class="sidebar">
    <div class="timer" id="timer">59m<br>00s</div>
    <button class="q-btn active" onclick="loadQ(0)" id="q0">1</button>
    <button class="q-btn locked" onclick="loadQ(1)" id="q1">🔒</button>
    <button class="q-btn locked" onclick="loadQ(2)" id="q2">🔒</button>
  </div>
  <div class="prob-pane">
    <div class="cand-bar" id="cand-bar">Candidate: -</div>
    <h2 id="p-title"></h2>
    <div id="p-desc"></div>
    <div class="cheat-pill" id="cheat-status">🟢 Proctoring ON | Tab Switches: 0 | Pastes: 0 | Penalty: 0</div>
  </div>
  <div class="code-pane">
    <div class="topbar"><span>Language: <b>JavaScript</b></span><span class="score-badge" id="score-badge">Score: 0 / 100</span></div>
    <div class="editor-wrap"><div class="lines" id="line-nums">1</div><textarea id="editor" spellcheck="false" oninput="updateLines()"></textarea></div>
    <div class="console" id="console">Pehle sawal 1 solve karke Submit karein tabhi sawal 2 unlock hoga.</div>
    <div class="bottombar">
      <span style="font-size:11.5px; color:#94a3b8;">Auto Anti-Cheat + Lock</span>
      <div class="btn-group">
        <button class="btn btn-run" onclick="runTests(false)">Run</button>
        <button class="btn btn-test" onclick="runTests(false)">Run Tests</button>
        <button class="btn btn-submit" onclick="runTests(true)">Submit</button>
        <button class="btn btn-pdf" onclick="downloadPDF()">📄 PDF Report</button>
      </div>
    </div>
  </div>
</div>
<div class="disq" id="disq-overlay"><h1>🚫 DISQUALIFIED</h1><p style="color:#cbd5e1;margin-top:10px;">3 se zyada cheating attempts detect hue hain.</p><button class="btn btn-pdf" style="margin-top:16px;" onclick="downloadPDF()">📄 Download PDF Report</button></div>
<script>
  const questions = [
    { title: "1. Two Sum", desc: "<p>Return indices of two numbers that add up to <code>target</code>.</p><pre>nums = [2,7,11,15], target = 9 -> [0,1]</pre>", starter: "function solve(nums, target) {\n    // Write your code here\n\n}", tests: [{ args: [[2,7,11,15], 9], exp: "[0,1]" }, { args: [[3,2,4], 6], exp: "[1,2]" }, { args: [[3,3], 6], exp: "[0,1]" }] },
    { title: "2. Palindrome Check", desc: "<p>Return <code>true</code> if string <code>s</code> is a palindrome (case-insensitive).</p><pre>'RaceCar' -> true</pre>", starter: "function solve(s) {\n    // Write your code here\n\n}", tests: [{ args: ["madam"], exp: "true" }, { args: ["RaceCar"], exp: "true" }, { args: ["hello"], exp: "false" }] },
    { title: "3. Fibonacci Modulo", desc: "<p>Return <code>n</code>-th Fibonacci number mod <code>1000000007</code>.</p><pre>n = 7 -> 13</pre>", starter: "function solve(n) {\n    // Write your code here\n\n}", tests: [{ args: [5], exp: "5" }, { args: [7], exp: "13" }, { args: [10], exp: "55" }] }
  ];
  let candidate = { name: "", email: "", phone: "", addr: "" }, testStarted = false, cur = 0, unlockedUpTo = 0, solved = [false, false, false], rawScore = 0, penalty = 0, tabs = 0, pastes = 0, totalViolations = 0;
  function startTest() {
    const n = document.getElementById('cand-name').value.trim(), e = document.getElementById('cand-email').value.trim(), p = document.getElementById('cand-phone').value.trim(), a = document.getElementById('cand-addr').value.trim();
    if (!n || !e || !p || !a) { document.getElementById('reg-err').style.display = 'block'; return; }
    candidate = { name: n, email: e, phone: p, addr: a };
    document.getElementById('cand-bar').innerHTML = "<b>" + n + "</b> | " + p + " | " + a;
    document.getElementById('reg-overlay').style.display = 'none';
    document.getElementById('hr-wrap').style.display = 'flex';
    testStarted = true; loadQ(0);
    let secs = 59 * 60; setInterval(() => { if (secs > 0) secs--; document.getElementById('timer').innerHTML = Math.floor(secs/60) + "m<br>" + ((secs%60)<10?"0":"") + (secs%60) + "s"; }, 1000);
  }
  function refreshSidebar() {
    for (let i = 0; i < questions.length; i++) {
      const btn = document.getElementById('q' + i); btn.classList.remove('active', 'locked', 'done');
      if (solved[i]) { btn.classList.add('done'); btn.innerText = '✓'; } else if (i > unlockedUpTo) { btn.classList.add('locked'); btn.innerText = '🔒'; } else { btn.innerText = (i + 1).toString(); }
      if (i === cur) btn.classList.add('active');
    }
  }
  function loadQ(i) {
    if (i > unlockedUpTo) { document.getElementById('console').innerHTML = "<div style='color:#fbbf24;'>🔒 Pehle sawal " + (unlockedUpTo + 1) + " pass karke Submit karein!</div>"; return; }
    cur = i; refreshSidebar(); document.getElementById('p-title').innerText = questions[i].title; document.getElementById('p-desc').innerHTML = questions[i].desc; document.getElementById('editor').value = questions[i].starter; updateLines();
  }
  function updateLines() { document.getElementById('line-nums').innerHTML = Array.from({length: document.getElementById('editor').value.split('\n').length}, (_, i) => i + 1).join('<br>'); }
  function updateScoreUI() {
    document.getElementById('score-badge').innerText = "Score: " + Math.max(0, rawScore - penalty) + " / 100";
    const pill = document.getElementById('cheat-status'); pill.innerText = (totalViolations > 0 ? "🚨" : "🟢") + " Tab Switches: " + tabs + " | Pastes: " + pastes + " | Penalty: -" + penalty;
    if (totalViolations > 0) pill.classList.add('warn'); if (totalViolations >= 3) document.getElementById('disq-overlay').style.display = 'flex';
  }
  function runTests(isSubmit) {
    let log = '', passed = 0;
    try {
      const fn = new Function(document.getElementById('editor').value + "; return solve;")();
      questions[cur].tests.forEach((t, idx) => { const res = JSON.stringify(fn(...t.args)); if (res === t.exp) { passed++; log += "<div style='color:#4ade80;'>✅ Test " + (idx+1) + ": Passed</div>"; } else { log += "<div style='color:#f87171;'>❌ Test " + (idx+1) + ": Expected " + t.exp + ", Got " + res + "</div>"; } });
      if (isSubmit) { if (passed === questions[cur].tests.length) { solved[cur] = true; rawScore = Math.round((solved.filter(Boolean).length / questions.length) * 100); if (cur === unlockedUpTo && unlockedUpTo < questions.length - 1) unlockedUpTo++; refreshSidebar(); log += "<div style='color:#38bdf8;'><b>🎉 Passed & Submitted!</b></div>"; } else { log += "<div style='color:#fbbf24;'><b>⚠️ Saare test cases pass hone par hi agla sawal unlock hoga!</b></div>"; } }
      updateScoreUI();
    } catch (e) { log = "<div style='color:#f87171;'>Error: " + e.message + "</div>"; }
    document.getElementById('console').innerHTML = log;
  }
  function downloadPDF() {
    const win = window.open('', '_blank', 'width=800,height=650');
    const qRows = questions.map((q, i) => "<tr><td>" + q.title + "</td><td>" + (solved[i] ? "Passed" : "Pending") + "</td></tr>").join('');
    win.document.write("<html><head><title>Scorecard</title><style>body{font-family:Segoe UI,sans-serif;padding:32px;}table{width:100%;border-collapse:collapse;margin:16px 0;}th,td{border:1px solid #cbd5e1;padding:10px;text-align:left;}</style></head><body><h1>DK AI Studio — Scorecard</h1><table><tr><th>Name</th><td>" + candidate.name + "</td></tr><tr><th>Email</th><td>" + candidate.email + "</td></tr><tr><th>Phone</th><td>" + candidate.phone + "</td></tr><tr><th>Address</th><td>" + candidate.addr + "</td></tr></table><h2>Final Score: " + Math.max(0, rawScore - penalty) + " / 100</h2><table><tr><th>Question</th><th>Status</th></tr>" + qRows + "</table><p>Tab Switches: " + tabs + " | Pastes: " + pastes + " | Penalty: -" + penalty + "</p><script>window.onload=function(){window.print();}<\/script></body></html>");
    win.document.close();
  }
  document.addEventListener("visibilitychange", () => { if (testStarted && document.hidden) { tabs++; penalty += 10; totalViolations++; updateScoreUI(); } });
  document.getElementById('editor').addEventListener('paste', (e) => { if (!testStarted) return; e.preventDefault(); pastes++; penalty += 15; totalViolations++; updateScoreUI(); });
</script>
</body>
</html>"""
    components.html(_hr_html, height=660)

elif page == "AI Agents":
    st.title("🤖 AI Development Agents")
    st.write("Aapki multi-agent development team ek hi clean dashboard par:")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="agent-card"><div class="agent-title">🏗️ Architect Agent</div><div class="agent-desc">Project ka system design, folder structure aur technical blueprint taiyar karta hai.</div></div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="agent-card"><div class="agent-title">🔍 Reviewer Agent</div><div class="agent-desc">Code quality, bugs, edge cases aur security vulnerabilities check karta hai.</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="agent-card"><div class="agent-title">💻 Coder Agent</div><div class="agent-desc">Blueprint ke hisaab se clean aur production-ready code generate karta hai.</div></div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="agent-card"><div class="agent-title">🧪 Tester Agent</div><div class="agent-desc">Test cases run karke code ki reliability aur correctness verify karta hai.</div></div>', unsafe_allow_html=True)
