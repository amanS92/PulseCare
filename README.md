# PulseCare

PulseCare is a Flask-based health support application that combines health prediction, disease prediction, health reports, history tracking, and a chatbot-style interface.

## Features

- User signup and login
- Health risk prediction
- Disease prediction from symptoms
- Generated health reports
- Prediction history
- Chatbot interface
- SQLite-backed local data storage

## Tech Stack

- Python
- Flask
- SQLite
- NumPy, pandas, scikit-learn, matplotlib, and seaborn
- HTML, CSS, and JavaScript

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/amanS92/PulseCare.git
cd PulseCare
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the application

```bash
python app.py
```

Open http://127.0.0.1:5000 in a browser.

## Deployment

Run the app on a Python WSGI host with these commands:

```text
Build: pip install -r requirements.txt
Start: gunicorn app:app
```

Set `APP_ENV` to `production` and configure `SECRET_KEY` to a unique, randomly generated value in the host's environment settings. The app creates its SQLite tables on startup. Set `DATABASE_PATH` to a file on persistent storage (for example, `/var/data/database.db` with a disk mounted at `/var/data`); an ephemeral filesystem can erase accounts and health records when the service restarts or redeploys.

This project is an educational demo, not a clinically validated service. Do not use real patient information unless the deployment has appropriate privacy, security, and regulatory controls.

## Project Structure

```text
PulseCare/
├── app.py
├── model/
│   ├── disease_model.pkl
│   ├── health_model.pkl
│   └── train_*.py
├── static/
├── templates/
├── requirements.txt
└── README.md
```

## Notes

- The application uses `database.db` for local SQLite data. It is intentionally ignored by Git.
- Model files are loaded from the `model/` directory at startup.
- This project is for educational and informational use and is not a substitute for professional medical advice.
