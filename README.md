---
title: ScamShield
emoji: 🛡️
colorFrom: blue
colorTo: green
sdk: gradio
app_file: app.py
pinned: false
license: mit
---

# 🛡️ ScamShield — Fighting AI-Powered Scams in India

Built for **PromptWars x Quad Bengaluru** (Theme: *Fraud Shield – Fighting AI-Powered Scams*).

Scammers in India increasingly use AI-cloned relative voices, fake police/CBI video calls (**Digital Arrest**), bank KYC expiry links, courier customs traps, prepaid WhatsApp job scams, and fake SEBI investment groups to panic ordinary people—especially elderly parents, students, and non-technical users—into losing money within minutes.

**ScamShield** is a calm, plain-language web assistant built with **Gradio** and **Google Gemini** that helps panicked or hurried users verify suspicious messages, screenshots, links, and live phone calls in seconds.

---

## ✨ Key Features

- **Clear Risk Banner (`SAFE` / `SUSPICIOUS` / `HIGH DANGER`)**: Color-coded, unmistakable result banner with AI confidence (`High`, `Medium`, `Low`).
- **Simple Everyday Language + English / Hindi Toggle**: Switch between **English** and **हिंदी (Hindi)** anytime. Explanations avoid technical jargon so anyone can understand them immediately.
- **Screenshot Support (Gemini Vision)**: Upload a screenshot of a WhatsApp chat, SMS, or payment screen—Gemini reads the text from the image and checks it automatically.
- **Live Call Guardian Mode (`Live Call Help` tab)**: Paste what a caller is saying *line by line during a live call* to get ultra-short, 3-second readable advice (e.g., *"HANG UP NOW — Fake Police Scam"*).
- **What NOT To Do & Immediate Action Steps**: Highlights dangerous traps (like sharing OTP/UPI PIN or installing AnyDesk) and gives India-specific next steps including **1930** and **cybercrime.gov.in**.
- **Ready-to-Copy Family Alert Message**: One-click copyable message the user can immediately send to a son, daughter, parent, or trusted friend for help.
- **6 Realistic Indian Scam Examples**: Built-in clickable scenarios for instant testing:
  1. Digital Arrest (Fake Mumbai Cyber Police / CBI)
  2. Fake Bank KYC SMS
  3. Courier / Customs Scam (FedEx / NCB)
  4. Fake Job / Prepaid Task Offer
  5. Cloned Relative Voice (Emergency Accident UPI Trap)
  6. Stock / Investment Scam (Fake SEBI VIP Group + APK)

---

## 🏗️ Project Structure

```text
├── app.py                  # Gradio web app entrypoint (full-screen multi-page UI + language toggle)
├── scamshield/
│   ├── __init__.py
│   ├── analyzer.py         # Google Gemini text + vision analyzer & Live Call Guardian
│   ├── prompts.py          # Indian-scam system prompts & English/Hindi instructions
│   ├── examples.py         # 6 realistic Indian scam examples + Live Call sample lines
│   └── ui.py               # Calm, accessible, XSS-safe HTML cards and CSS
├── tests/
│   └── test_scamshield.py  # Unit tests (and optional live Gemini integration tests)
├── requirements.txt
├── .env.example
├── .gitignore
└── LICENSE
```

---

## 🚀 Quickstart (Local Setup)

### 1. Clone the repository
```bash
git clone https://github.com/el-shadowkai/Scamshield.git
cd scamshield
```

### 2. Create a virtual environment & install dependencies
```bash
python -m venv .venv
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure your Google Gemini API key
Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey), then copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env`:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

### 4. Run ScamShield
```bash
python app.py
```
Open the local URL printed in the terminal (usually `http://127.0.0.1:7860`).

---

## 🧪 Running Tests

Run unit tests (no API key required):
```bash
pytest
```

If `GEMINI_API_KEY` is set in `.env` or your environment, you can also run live Gemini integration checks:
```bash
RUN_LIVE_GEMINI_TESTS=1 pytest -v
```

---

## ☁️ Deploying from GitHub

### Option A: Hugging Face Spaces (Fastest & Free for Gradio)
1. Push this repository to GitHub (`.env` is already ignored by `.gitignore`).
2. Create a new **Space** on [Hugging Face](https://huggingface.co/spaces) selecting **Gradio** SDK, and connect/push your GitHub repo.
3. In the Space **Settings → Variables and secrets**, add a **Secret**:
   - Name: `GEMINI_API_KEY`
   - Value: your Gemini API key
4. Hugging Face automatically detects the YAML header at the top of `README.md` and launches `app.py`.

### Option B: Render / Railway
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `python app.py`
- **Environment Variables:** `GEMINI_API_KEY`, `GRADIO_SERVER_NAME=0.0.0.0`, `PORT=7860`

---

## 🇮🇳 Important Safety Disclaimer & Helpline

ScamShield is an AI decision-support tool designed to help users pause, spot common scam tactics, and stay calm. Always verify financial or legal requests directly through official bank numbers or family members.

- **India National Cyber Crime Helpline:** **1930**
- **Report Online Cyber Fraud:** [cybercrime.gov.in](https://cybercrime.gov.in)
- **Report Scam Calls / SMS (Chakshu):** [sancharsaathi.gov.in](https://sancharsaathi.gov.in)
