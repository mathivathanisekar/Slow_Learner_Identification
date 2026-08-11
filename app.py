from flask import Flask, render_template, request, redirect, session
import pandas as pd
import json
from model import train_model

app = Flask(__name__)
app.secret_key = "secret"

model = train_model()

# ---------------- LOAD DATA ----------------
def load_data():
    df = pd.read_csv("dataset.csv")

    # Ensure required columns exist
    for col in ['topic', 'week', 'subject', 'unit']:
        if col not in df.columns:
            df[col] = "N/A"

    return df

# ---------------- AUTO USERS FROM CSV ----------------
# ---------------- AUTO USERS FROM CSV ----------------
def get_all_students():
    df = pd.read_csv("dataset.csv")
    df['name'] = df['name'].astype(str).str.strip()
    return df['name'].unique()

users = {
    "faculty": {"password": "123", "role": "faculty"}
}

# Add students safely
for student in get_all_students():
    users[student] = {"password": "123", "role": "student"}

print("USERS:", users)  # DEBUG

# ---------------- SYLLABUS ----------------
syllabus = {
    "Unit I": "Problem Solving, Search Algorithms, Heuristic Search, CSP",
    "Unit II": "Probabilistic Reasoning, Bayesian Networks",
    "Unit III": "Regression, SVM, Decision Trees",
    "Unit IV": "K-Means, KNN, Ensemble Learning",
    "Unit V": "Neural Networks, Backpropagation, Deep Learning"
}

# ---------------- PREDICTION ----------------
def apply_prediction(df):
    pred = model.predict(df[['attendance', 'marks', 'assignments']])
    df['Prediction'] = pd.Series(pred).map({1: 'Slow Learner', 0: 'Normal'})
    return df

# ---------------- RECOMMENDATION ----------------
def add_recommendation(df):
    recs = []

    for _, row in df.iterrows():
        r = []

        if row['attendance'] < 60:
            r.append("Improve attendance")

        if row['marks'] < 50:
            r.append(f"Revise {row['topic']}")

        if row['Prediction'] == 'Slow Learner':
            r.append(f"Practice more in {row['topic']}")

        recs.append(", ".join(r))

    df['Recommendation'] = recs
    return df

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template('login.html')

# ---------------- STUDENT LOGIN ----------------
@app.route('/login/student', methods=['POST'])
def student_login():
    u = request.form['username'].strip().lower()
    p = request.form['password'].strip()

    for user, info in users.items():
        if user.lower() == u and info['password'] == p and info['role'] == "student":
            session['user'] = user
            session['role'] = "student"
            return redirect('/student')

    return "Invalid Student Login"

# ---------------- FACULTY LOGIN ----------------
@app.route('/login/faculty', methods=['POST'])
def faculty_login():
    u = request.form['username'].strip().lower()
    p = request.form['password'].strip()

    for user, info in users.items():
        if user.lower() == u and info['password'] == p and info['role'] == "faculty":
            session['user'] = user
            session['role'] = "faculty"
            return redirect('/faculty')

    return "Invalid Faculty Login"

# ---------------- STUDENT DASHBOARD ----------------
@app.route('/student')
def student():
    if session.get('role') != "student":
        return redirect('/')

    df = load_data()
    df = apply_prediction(df)
    df = add_recommendation(df)

    # Show only logged-in student data
    student_df = df[df['name'].str.lower() == session['user'].lower()]
    data = student_df.to_dict(orient='records')

    return render_template(
        'student_dashboard.html',
        data=data,
        syllabus=syllabus
    )

# ---------------- FACULTY DASHBOARD ----------------
@app.route('/faculty')
def faculty():
    if session.get('role') != "faculty":
        return redirect('/')

    df = load_data()
    df = apply_prediction(df)
    df = add_recommendation(df)

    students = df.to_dict(orient='records')

    chart = {
        "names": list(df['name']),
        "marks": list(df['marks'])
    }

    return render_template(
        "faculty_dashboard.html",
        students=students,
        chart_data=json.dumps(chart),
        syllabus=syllabus
    )

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)