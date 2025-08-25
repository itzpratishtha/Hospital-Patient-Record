from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# ------------------ DATA STORAGE ------------------ #
patients = []
doctors = []
appointments = []
prescriptions = []

patient_id_counter = 1
doctor_id_counter = 1
appointment_id_counter = 1
prescription_id_counter = 1


# ------------------ HOME PAGE ------------------ #
@app.route("/")
def home():
    return render_template("index.html")


# ------------------ PATIENTS ------------------ #
@app.route('/patients')
def patient_page():
    return render_template("patients.html", patients=patients)

@app.route('/add_patient', methods=['POST'])
def add_patient():
    global patient_id_counter
    name = request.form['name']
    age = request.form['age']
    gender = request.form['gender']
    contact = request.form['contact']
    address = request.form['address']

    patients.append({
        "patient_id": patient_id_counter,
        "name": name,
        "age": age,
        "gender": gender,
        "contact": contact,
        "address": address
    })
    patient_id_counter += 1
    return redirect(url_for('patient_page'))

@app.route('/search_patient')
def search_patient():
    query = request.args.get("query", "").lower()
    results = [p for p in patients if query in str(p["patient_id"]) or query in p["name"].lower()]
    return render_template("patients.html", patients=results)


# ------------------ DOCTORS ------------------ #
@app.route('/doctors')
def doctor_page():
    return render_template("doctors.html", doctors=doctors)

@app.route('/add_doctor', methods=['POST'])
def add_doctor():
    global doctor_id_counter
    doctors.append({
        "doctor_id": doctor_id_counter,
        "name": request.form['name'],
        "specialization": request.form['specialization'],
        "contact": request.form['contact']
    })
    doctor_id_counter += 1
    return redirect(url_for('doctor_page'))

@app.route('/search_doctor')
def search_doctor():
    query = request.args.get("query", "").lower()
    results = [d for d in doctors if query in str(d["doctor_id"]) or query in d["name"].lower()]
    return render_template("doctors.html", doctors=results)


# ----------------- APPOINTMENTS -----------------
@app.route("/appointments")
def appointment_page():
    return render_template("appointments.html", appointments=appointments, patients=patients, doctors=doctors)

@app.route("/add_appointment", methods=["POST"])
def add_appointment():
    global appointment_id_counter
    patient_id = request.form.get("patient")
    doctor_id = request.form.get("doctor")
    date = request.form.get("date")
    time = request.form.get("time")

    if not patient_id or not doctor_id or not date or not time:
        return "⚠️ Please fill all fields", 400

    appointment = {
        "appointment_id": appointment_id_counter,
        "patient": next((p["name"] for p in patients if str(p["patient_id"]) == patient_id), "Unknown"),
        "doctor": next((d["name"] for d in doctors if str(d["doctor_id"]) == doctor_id), "Unknown"),
        "appointment_date": date,
        "appointment_time": time
    }
    appointments.append(appointment)
    appointment_id_counter += 1

    return redirect(url_for("appointment_page"))

@app.route("/search_appointment")
def search_appointment():
    date = request.args.get("date", "")
    results = [a for a in appointments if a["appointment_date"] == date]
    return render_template("appointments.html", appointments=results, patients=patients, doctors=doctors)


# ----------------- PRESCRIPTIONS -----------------
@app.route('/prescriptions')
def prescription_page():
    return render_template(
        "prescriptions.html",
        prescriptions=prescriptions,
        appointments=appointments,   # ✅ Pass appointments also
        patients=patients,
        doctors=doctors
    )

@app.route('/add_prescription', methods=['POST'])
def add_prescription():
    global prescription_id_counter
    appointment_id = request.form.get("appointment_id")
    medicine = request.form.get("medicine")
    dosage = request.form.get("dosage")

    # Find appointment
    appointment = next((a for a in appointments if str(a["appointment_id"]) == appointment_id), None)

    if not appointment:
        return "⚠️ Invalid appointment selected", 400

    prescriptions.append({
        "prescription_id": prescription_id_counter,
        "appointment_id": appointment["appointment_id"],
        "patient": appointment["patient"],   # get from appointment
        "doctor": appointment["doctor"],     # get from appointment
        "date": appointment["appointment_date"],
        "time": appointment["appointment_time"],
        "medicine": medicine,
        "dosage": dosage
    })
    prescription_id_counter += 1

    return redirect(url_for('prescription_page'))

@app.route('/search_prescription')
def search_prescription():
    query = request.args.get("query", "").lower()
    results = [
        pr for pr in prescriptions 
        if query in str(pr["prescription_id"]) 
        or query in pr["patient"].lower()
        or query in pr["doctor"].lower()
    ]
    return render_template(
        "prescriptions.html",
        prescriptions=results,
        appointments=appointments,
        patients=patients,
        doctors=doctors
    )


# ------------------ MAIN ------------------ #
if __name__ == "__main__":
    app.run(debug=True)
