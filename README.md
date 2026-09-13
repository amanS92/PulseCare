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
