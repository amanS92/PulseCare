from flask import Flask, render_template, request, redirect, url_for, session, flash
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
import hmac, os, pickle, secrets, sqlite3, numpy as np
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=os.environ.get('APP_ENV') == 'production',
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = Path(os.environ.get('DATABASE_PATH', BASE_DIR / 'database.db'))

# Load models
with open(BASE_DIR / 'model' / 'health_model.pkl', 'rb') as f:
    health_model = pickle.load(f)
with open(BASE_DIR / 'model' / 'disease_model.pkl', 'rb') as f:
    disease_model = pickle.load(f)

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as conn:
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT
            );
            CREATE TABLE IF NOT EXISTS health_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                age REAL,
                heart_rate REAL,
                bp REAL,
                glucose REAL,
                bmi REAL,
                risk TEXT,
                timestamp TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS disease_predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                symptoms TEXT,
                predicted_disease TEXT,
                timestamp TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
        ''')

init_db()

# -------------------------
# Authentication
# -------------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/signup', methods=['GET','POST'])
def signup():
    if request.method=='POST':
        username=request.form.get('username', '').strip()
        password=request.form.get('password', '')
        if len(username) < 3 or len(password) < 8:
            flash('Use a username with at least 3 characters and a password with at least 8 characters.', 'error')
            return render_template('signup.html'), 400
        conn=get_db_connection()
        try:
            conn.execute(
                "INSERT INTO users(username,password) VALUES(?,?)",
                (username, generate_password_hash(password)),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.rollback()
            flash('That username is already in use. Choose another one.', 'error')
            return render_template('signup.html'), 409
        finally:
            conn.close()
        flash('Your account is ready. Sign in to continue.', 'success')
        return redirect(url_for('index'))
    return render_template('signup.html')

@app.route('/login', methods=['POST'])
def login():
    username=request.form.get('username', '').strip()
    password=request.form.get('password', '')
    conn=get_db_connection()
    user=conn.execute("SELECT * FROM users WHERE username=?",(username,)).fetchone()
    if user:
        stored_password = user['password']
        try:
            password_matches = check_password_hash(stored_password, password)
        except (TypeError, ValueError):
            password_matches = False
        if not password_matches and hmac.compare_digest(
            stored_password.encode('utf-8'), password.encode('utf-8')
        ):
            password_matches = True
            conn.execute(
                "UPDATE users SET password=? WHERE id=?",
                (generate_password_hash(password), user['id']),
            )
            conn.commit()
        conn.close()
        if password_matches:
            session['user_id']=user['id']
            session['username']=user['username']
            return redirect(url_for('dashboard'))
    else:
        conn.close()
    flash('Username or password not recognised. Please try again.', 'error')
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# -------------------------
# Dashboard
# -------------------------
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    conn=get_db_connection()
    records=conn.execute("SELECT * FROM health_records WHERE user_id=?",(session['user_id'],)).fetchall()
    conn.close()
    return render_template('dashboard.html', records=records)

# -------------------------
# Health Risk Prediction
# -------------------------
@app.route('/predict_health', methods=['POST'])
def predict_health():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    age=float(request.form['age'])
    heart_rate=float(request.form['heart_rate'])
    bp=float(request.form['bp'])
    glucose=float(request.form['glucose'])
    bmi=float(request.form['bmi'])
    input_data=np.array([[age,heart_rate,bp,glucose,bmi]])
    prediction=health_model.predict(input_data)[0]
    risk="High Risk" if prediction==1 else "Low Risk"
    if hasattr(health_model, 'predict_proba'):
        risk_probability=round(float(health_model.predict_proba(input_data)[0][1]) * 100)
    else:
        risk_probability=100 if prediction == 1 else 0
    metric_bars=[
        {'label': 'Age', 'value': age, 'unit': 'years', 'width': min(round(age / 120 * 100), 100)},
        {'label': 'Heart rate', 'value': heart_rate, 'unit': 'bpm', 'width': min(round(heart_rate / 220 * 100), 100)},
        {'label': 'Blood pressure', 'value': bp, 'unit': 'mmHg', 'width': min(round(bp / 250 * 100), 100)},
        {'label': 'Glucose', 'value': glucose, 'unit': 'mg/dL', 'width': min(round(glucose / 600 * 100), 100)},
        {'label': 'BMI', 'value': bmi, 'unit': 'BMI', 'width': min(round(bmi / 50 * 100), 100)},
    ]

    conn=get_db_connection()
    conn.execute(
        "INSERT INTO health_records(user_id,age,heart_rate,bp,glucose,bmi,risk,timestamp) VALUES(?,?,?,?,?,?,?,?)",
        (session['user_id'], age, heart_rate, bp, glucose, bmi, risk, datetime.now())
    )
    conn.commit()
    conn.close()
    return render_template('report.html', risk=risk, risk_probability=risk_probability, metric_bars=metric_bars)

# -------------------------
# Disease Prediction
# -------------------------
@app.route('/predict_disease', methods=['POST'])
def predict_disease():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    selected_symptoms = request.form.getlist('symptoms')
    custom_symptoms = request.form.get('custom_symptoms', '').strip()
    if custom_symptoms:
        selected_symptoms.append(custom_symptoms)
    symptoms = ', '.join(selected_symptoms)
    if not symptoms:
        flash('Select at least one symptom before continuing.', 'error')
        return redirect(url_for('dashboard'))
    predicted_disease = "Flu"  # Simulated prediction
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO disease_predictions(user_id,symptoms,predicted_disease,timestamp) VALUES(?,?,?,?)",
        (session['user_id'], symptoms, predicted_disease, datetime.now())
    )
    conn.commit()
    conn.close()
    return render_template('disease.html', predicted_disease=predicted_disease)

# -------------------------
# User History
# -------------------------
@app.route('/history')
def history():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    conn=get_db_connection()
    health = conn.execute("SELECT * FROM health_records WHERE user_id=?",(session['user_id'],)).fetchall()
    disease = conn.execute("SELECT * FROM disease_predictions WHERE user_id=?",(session['user_id'],)).fetchall()
    conn.close()
    return render_template('history.html', health=health, disease=disease)

# -------------------------
# Chatbot
# -------------------------
@app.route('/chatbot')
def chatbot():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('chatbot.html')

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '5000')), debug=False)
