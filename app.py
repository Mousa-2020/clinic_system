from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(name)
app.secret_key = "clinic_secret_key"

# -----------------------
#   Doctors Data
# -----------------------
doctors = [
    {
        "name": "Ali",
        "days": ["sun", "mon", "tues"],
        "start": 8.0,
        "end": 14.0
    },
    {
        "name": "Sara",
        "days": ["mon", "wed", "thu"],
        "start": 9.0,
        "end": 15.0
    }
]

# -----------------------
#   Appointment Storage
# -----------------------
appointments = []


# -----------------------
#   Routes
# -----------------------
@app.route("/")
def home():
    return render_template("home.html", doctors=doctors)


@app.route("/book", methods=["GET", "POST"])
def book():
    if request.method == "POST":
        patient = request.form["patient"]
        phone = request.form["phone"]
        doctor = request.form["doctor"]
        day = request.form["day"].lower()
        time = float(request.form["time"])

        # Find doctor
        doc = next((d for d in doctors if d["name"] == doctor), None)
        if not doc:
            flash("Doctor not found", "error")
            return redirect(url_for("book"))

        # Validate day
        if day not in doc["days"]:
            flash("Doctor does not work on this day", "error")
            return redirect(url_for("book"))

        # Validate time
        if not (doc["start"] <= time <= doc["end"]):
            flash("Time is outside working hours", "error")
            return redirect(url_for("book"))

        # Save appointment
        appt_id = len(appointments) + 1
        appointments.append({
            "id": appt_id,
            "patient": patient,
            "phone": phone,
            "doctor": doctor,
            "day": day,
            "time": time
        })

        flash("Appointment booked successfully!", "success")
        return redirect(url_for("book"))

    return render_template("book.html", doctors=doctors)


@app.route("/doctor")
def doctor_dashboard():
    doctor = request.args.get("doctor", "")
    day = request.args.get("day", "")
    hide = request.args.get("hide", "no")

    filtered = appointments
    if doctor:
        filtered = [a for a in filtered if a["doctor"] == doctor]
    if day:
        filtered = [a for a in filtered if a["day"] == day]

    return render_template("doctor.html",
                           doctors=doctors,
                           filtered=filtered,
                           selected_doctor=doctor,
                           selected_day=day,
                           hide_names=hide)


@app.route("/delete/<int:appt_id>")
def delete_appointment(appt_id):
    global appointments
    appointments = [a for a in appointments if a["id"] != appt_id]
    flash("Appointment deleted", "success")
    return redirect(url_for("doctor_dashboard"))


# -----------------------
#   Run App
# -----------------------
if name == "main":
    app.run(debug=True)