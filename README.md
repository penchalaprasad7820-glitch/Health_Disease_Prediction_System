# MediPredict AI - Disease Prediction System

Clinical-grade disease risk forecasting powered by Machine Learning, Explainable AI (SHAP & LIME), and automated clinical PDF reporting. Built with Flask, MongoEngine / MongoDB Atlas, and a modular architecture.

---

## Clean Project Architecture

The project is structured with a clear separation between **`backend/`** (server logic, machine learning, and database) and **`frontend/`** (templates, styles, and static assets):

```text
Disease_prediction_system/
│
├── backend/                       # Python Backend (Flask, ML & Database)
│   ├── app.py                     # Flask application factory & UI route registry
│   ├── database/
│   │   ├── __init__.py
│   │   └── db.py                  # MongoDB Atlas connection & local mock DB persistence
│   ├── models/                    # MongoEngine Document Schemas
│   │   ├── __init__.py
│   │   ├── user.py                # User credentials, roles & OTP fields
│   │   └── prediction.py          # PredictionHistory, Vitals & Report schemas
│   ├── routes/                    # REST API Endpoints
│   │   ├── __init__.py
│   │   ├── auth_routes.py         # /api/auth (register, login, logout, password OTP)
│   │   └── prediction_routes.py   # /api/predictions (predict, history, pdf download)
│   ├── services/                  # Business & Decision Services
│   │   ├── __init__.py
│   │   ├── auth_service.py        # LoginManager, admin_required, doctor_required
│   │   ├── ml_service.py          # Disease inference, SHAP attribution & LIME rules
│   │   └── pdf_service.py         # Clinical report PDF generation via ReportLab
│   └── ml_models/                 # Machine Learning Artifacts & Training
│       ├── saved_models/          # Pickled models (model.pkl, scaler.pkl, etc.)
│       ├── train_model.py         # Model training pipeline
│       └── data/                  # Synthetic training datasets
│
├── frontend/                      # Client-Side UI Assets
│   ├── templates/                 # Jinja2 HTML Templates
│   │   ├── base.html              # Core navigation, responsive navbar & theme picker
│   │   ├── landing.html           # Welcome & system introduction page (/)
│   │   ├── login.html             # User login portal (/login)
│   │   ├── register.html          # New account registration (/register)
│   │   ├── dashboard.html         # Clinical dashboard with historical patient cases
│   │   ├── predict.html           # Diagnostic patient intake form (/predict)
│   │   ├── results.html           # AI diagnosis, SHAP/LIME explainability charts
│   │   ├── forgot_password.html   # Password reset request (/forgot-password)
│   │   └── reset_password.html    # OTP verification & password update (/reset-password)
│   └── static/                    # Static Assets & Generated Outputs
│       ├── css/style.css          # Design system & dark/light theme styles
│       ├── js/main.js             # Client interactivity, AJAX APIs & form handling
│       ├── shap/                  # Generated SHAP feature importance plots
│       ├── lime/                  # Generated LIME local decision rule plots
│       └── reports/               # Generated clinical PDF reports & uploaded files
│
├── tests/                         # Automated Test Suite (Pytest)
│   ├── test_app.py                # UI routes & authentication endpoint tests
│   └── test_password_recovery.py  # OTP password reset & SMTP delivery tests
│
├── .env                           # Environment configuration (secrets, DB, mail)
├── .env.example                   # Environment configuration template
├── check_db.py                    # Database diagnostic inspection tool
├── mock_db.json                   # Offline database backup & mock persistence
├── requirements.txt               # Project dependencies
└── run.py                         # Single command to launch the full application
```

---

## Features

* **Machine Learning Prediction Engine**: Predicts probabilities for diseases (Diabetes, Heart Disease, Respiratory Infection, Liver Disease, Kidney Disease, Breast Cancer, Metabolic Syndrome) from clinical vitals and symptoms.
* **Explainable AI (XAI)**:
  * **SHAP (SHapley Additive exPlanations)**: Calculates game-theoretic feature attribution.
  * **LIME (Local Interpretable Model-agnostic Explanations)**: Identifies local patient decision thresholds.
* **Clean REST API**: Well-structured endpoints under `/api/auth` and `/api/predictions`.
* **Database Resiliency**: Connects to MongoDB Atlas when online, with an automatic fallback to a local persistent mock database (`mock_db.json`) if network or TLS errors occur.
* **Clinical PDF Reports**: Automatically compiles diagnosis, patient vitals, clinical observations, and SHAP/LIME charts into a downloadable PDF report.
* **Secure Authentication & Recovery**: Flask-Login session management, Bcrypt password hashing, and email OTP-based password recovery.

---

## Setup & Running

### 1. Install Dependencies
Ensure you have Python 3.8+ installed:
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment (`.env`)
Create or edit `.env` in the root folder:
```env
SECRET_KEY=your_secret_key_here
MONGO_URI=mongodb+srv://<username>:<password>@cluster0.mongodb.net/disease_prediction?retryWrites=true&w=majority
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_16_char_google_app_password
```
*(If `MONGO_URI` is omitted or unreachable, the system automatically uses the local mock database with existing accounts).*

### 3. Check Database Connection & Users
Inspect registered users and recent prediction records anytime:
```bash
python check_db.py
```

### 4. Run the Application
Launch the server:
```bash
python run.py
```
Or alternatively:
```bash
python app.py
```
Open **`http://localhost:5000`** in your browser.

### 5. Run Automated Tests
```bash
pytest tests/ -v
```
All 11 test suites validate pages, API validation, session security, and OTP password recovery.
