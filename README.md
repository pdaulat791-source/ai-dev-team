# Multi-Agent AI Software Engineer & Debugger

A production-grade multi-agent AI system built with Python, Google GenAI SDK (gemini-2.5-flash), Git, and Streamlit.

## Features
- Architect Agent: Plans multi-file project architecture from natural language prompts.
- Coder/Debugger Agent: Generates and iteratively fixes multi-file Python codebases.
- Tester Agent: Executes generated test suites inside an isolated workspace/ directory.
- Git Auto-Commit: Automatically initializes Git and commits verified working code.
- Live Web UI: Interactive Streamlit dashboard to watch agents plan, build, test, and commit in real time.

## Setup & Usage
1. Install dependencies: pip install -r requirements.txt
2. Add your Gemini API key in a .env file: GEMINI_API_KEY=your_api_key_here
3. Run the web app: py -m streamlit run app.py
