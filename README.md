# 🛸 Anti-Gravity: Neural Verification System v4.0
### **"In a world of synthetic reality, trust the code, not the pixels."**

![GitHub last commit](https://img.shields.io/github/last-commit/harshil200521/deepfake-detection-ai?style=for-the-badge&color=blue)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Framework-Flask-red?style=for-the-badge&logo=flask)
![Deep Learning](https://img.shields.io/badge/Neural-Network-green?style=for-the-badge)

---

## 🌌 Overview
**Anti-Gravity** is an AI-powered **Neural Verification System** built to detect **deepfakes, fake news, manipulated media, and suspicious URLs** through a futuristic cybersecurity interface.

It combines **computer vision**, **text intelligence**, **forensic scoring**, and **live verification workflows** into a single platform designed for digital trust and authenticity analysis.

Wrapped in a high-performance **AI cybersecurity dashboard**, Anti-Gravity provides a professional forensic environment for analyzing text, images, videos, and web content.

---

## 🔥 Professional Features (v4.0)

### 🌐 1. Live Internet Fact-Checking Bridge (Anti-Hallucination)
Most AI models hallucinate about current events because their training data is cut off in the past. **Anti-Gravity v4.0** includes a custom **Real-Time Internet Bridge** that silently scrapes global knowledge bases (like Wikipedia) for real-time facts and injects them directly into the AI's neural prompt, forcing it to override its outdated internal memory with live internet truth.

### 🧠 2. Google Gemini 2.5 Flash Lite Engine
Powered by the state-of-the-art `gemini-2.5-flash-lite` model, the system leverages massive intelligence quotas while delivering near-instant text and URL verification. 

### 🎥 3. Deepfake Image & Video Detection
The platform detects manipulated **images and videos** using a **PyTorch CNN-based vision model**, scanning temporal frames for artifact inconsistencies to estimate authenticity.

### 🔗 4. URL Content Extraction
Users can submit suspicious URLs. The system automatically crawls the webpage, extracts readable content, strips out scripts/trackers, and feeds the raw text into the Gemini engine for real-time fact-checking.

### 📊 5. Dynamic Dashboard with True-Green/Fake-Red UX
Every scan produces a structured result that directly manipulates the UI:
- **Verified Facts** light up the dashboard in bright Neon Green (`#00ff88`).
- **Fake News** triggers high-risk alerts in Neon Red (`#FF5400`).
- Granular forensic details explain *exactly* why the AI made its decision.

### 📁 6. Scan History & PDF Reporting
Authenticated users can view their recent scan history and instantly export highly detailed **PDF Forensic Reports** for documentation.

### 💬 7. WhatsApp Webhook Integration
Includes **Twilio WhatsApp webhook support**, allowing users to text the AI suspicious news or URLs directly from their phone and get a forensic verification instantly via text message.

### 👤 8. Complete Authentication System
- Secure user registration, login, and session tracking.
- API Key generation and management for developers.
- Daily Rate Limiting to prevent API abuse.

---

## ⚡ Product Highlights

- **Real-Time Internet Scraper Bridge** (Prevents AI Hallucinations)
- **Google Gemini 2.5 Flash Lite** Integration
- **PyTorch CNN** for Deepfake Media Forensics
- **WhatsApp Bot Integration** via Twilio
- **Dynamic Neon UX** (True-Green / Fake-Red)

---

## 🛠️ The Cyber-Stack

- **Backend:** Flask, Python
- **Generative AI:** Google `gemini-2.5-flash-lite` API
- **Live Internet Scraping:** Wikipedia Public API
- **Neural Engine (Vision):** PyTorch, OpenCV, TorchVision
- **NLP / Text Intelligence:** Scikit-learn
- **Frontend Interface:** HTML, Vanilla CSS, jQuery, Canvas (Matrix Rain)
- **Authentication:** Flask-Login, JWT, bcrypt
- **Messaging / Webhooks:** Twilio WhatsApp integration
- **Database:** SQLite (local) / PostgreSQL (production-ready)

---

## 📁 Neural Repository Structure

- `backend/` — The forensic brain: routes, models, authentication, AI logic
- `frontend/` — The interface: landing page, dashboard UI, static assets
- `models/` — Trained model files and vectorizers
- `extension/` — Browser extension files
- `backend/run.py` — Local app runner
- `Procfile` — Deployment process definition

---

## ⚙️ Local Setup
1. **Clone the Source:**
   ```bash
   git clone https://github.com/harshil200521/deepfake-detection-ai.git
   cd deepfake-detection-ai
   ```
2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   ```
3. **Activate it:**
   ```bash
   source .venv/bin/activate
   ```
   On Windows PowerShell:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   On Windows Command Prompt:
   ```bat
   .venv\Scripts\activate.bat
   ```
4. **Install dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   ```
5. **Start the app:**
   ```bash
   python backend/run.py
   ```
6. **Open the app:** `http://localhost:5001`

## 🔐 Environment Variables
Copy `backend/.env.example` to `backend/.env`, then fill only the values you actually use. For local login and registration, `DATABASE_URL` and `REDIS_URL` are optional. If you leave them unset, the app uses local SQLite plus in-memory rate limiting automatically.

```bash
cp backend/.env.example backend/.env
```

On Windows PowerShell:
```powershell
Copy-Item backend/.env.example backend/.env
```

Example:
```env
GEMINI_API_KEY=
SECRET_KEY=
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_WHATSAPP_NUMBER=
# Optional for local development:
# DATABASE_URL=postgresql://user:pass@host:port/dbname
# REDIS_URL=redis://localhost:6379/0
```

If login or registration fails on another machine, first remove placeholder values from `backend/.env` and restart the server.
On Windows or any machine without Redis running locally, leave `REDIS_URL` unset or commented out so auth falls back to in-memory rate limiting.
For a fresh local database, the app auto-creates a default admin account with `admin@gmail.com` and `admin123` unless you override `ADMIN_EMAIL` or `ADMIN_PASSWORD`.

## 🚀 Production Deploy
- `Procfile` is included for `gunicorn --chdir backend run:app`
- `backend/requirements.txt` now includes all auth, API, and webhook dependencies
- CORS is enabled for API routes and webhook endpoints
