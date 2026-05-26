from flask import Flask, render_template, request, jsonify
import mysql.connector
import joblib
import os
app = Flask(__name__)

DB = {
    "host": "localhost",
    "user": "root",
    "password": "43964396",
    "database": "student_tracker"
}

model = joblib.load("model.pkl") if os.path.exists("model.pkl") else None

# Database Connection
def db():
    return mysql.connector.connect(**DB)

# Prediction Function
def predict_score(hours):
    if model:
        return round(float(model.predict([[hours]])[0]), 2)
    return round(min(100, hours * 9 + 10), 2)

# Home Route
# =========================
@app.route("/")
def index():

    con = db()
    cur = con.cursor(dictionary=True)

    # Students
    cur.execute("""
        SELECT student_id, student_name
        FROM Students
        ORDER BY student_name
    """)
    students = cur.fetchall()

    # Dashboard Records
    cur.execute("""
        SELECT
            s.student_name,
            r.study_hours,
            r.predicted_score,
            r.recorded_at
        FROM StudyRecords r
        JOIN Students s
        ON s.student_id = r.student_id
        ORDER BY r.recorded_at DESC
    """)
    records = cur.fetchall()

    cur.close()
    con.close()

    return render_template(
        "index.html",
        students=students,
        records=records,
        active_tab="register"
    )

# =========================
# Register Student API
# =========================
@app.route("/register", methods=["POST"])
def register():

    name = request.form.get("student_name", "").strip()
    email = request.form.get("email", "").strip()

    # Validation
    if not name or not email:
        return jsonify({
            "status": "error",
            "message": "Name and Email required"
        })
    try:
        con = db()
        cur = con.cursor()

        cur.execute("""
            INSERT INTO Students (student_name, email)
            VALUES (%s, %s)
        """, (name, email))
        con.commit()
        student_id = cur.lastrowid

        cur.close()
        con.close()

        return jsonify({
            "status": "success",
            "message": f"{name} successfully registered 🎉",
            "student_id": student_id,
            "student_name": name,
            "email": email
        })

    except mysql.connector.IntegrityError:

        return jsonify({
            "status": "error",
            "message": "This email is already registered!"
        })

# Predict Score API
# =========================
@app.route("/predict", methods=["POST"])
def predict_route():

    student_id = request.form.get("student_id")
    hours = request.form.get("study_hours", "").strip()

    # Validation
    if not student_id or not hours:
        return jsonify({
            "status": "error",
            "message": "Student aur study hours required hai!"
        })

    try:
        hours = float(hours)

        if hours < 0 or hours > 24:
            return jsonify({
                "status": "error",
                "message": "Study hours 0-24 ke beech hone chahiye!"
            })

        # ML Prediction
        predicted_score = predict_score(hours)

        # Save in Database
        con = db()
        cur = con.cursor()

        cur.execute("""
            INSERT INTO StudyRecords (student_id, study_hours, predicted_score)
            VALUES (%s, %s, %s)
        """, (student_id, hours, predicted_score))

        con.commit()
        record_id = cur.lastrowid
        cur.close()
        con.close()

        return jsonify({
            "status": "success",
            "message": "Prediction saved successfully 📚",
            "record_id": record_id,
            "study_hours": hours,
            "predicted_score": predicted_score
        })

    except ValueError:

        return jsonify({
            "status": "error",
            "message": "Invalid study hours!"
        })

# Run Flask App
# =========================
if __name__ == "__main__":
    app.run(debug=True)