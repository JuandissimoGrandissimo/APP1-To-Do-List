import json
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MEDS_FILE = os.path.join(DATA_DIR, "medications.json")
SCHEDULE_FILE = os.path.join(DATA_DIR, "schedule.json")
PROFILE_FILE = os.path.join(DATA_DIR, "profile.json")


# ---------- JSON helpers ----------
def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def read_json(path, default):
    ensure_data_dir()
    if not os.path.exists(path):
        write_json(path, default)
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        # if file got corrupted, don't crash the app
        return default

def write_json(path, data):
    ensure_data_dir()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def now_iso():
    return datetime.utcnow().isoformat() + "Z"


# ---------- Routes ----------
@app.route("/")
def index():
    meds = read_json(MEDS_FILE, [])
    schedule = read_json(SCHEDULE_FILE, [])
    profile = read_json(PROFILE_FILE, {})

    # Quick dashboard view: show newest schedule entries first
    schedule_sorted = sorted(schedule, key=lambda x: x.get("consumption_datetime", ""), reverse=True)[:10]

    return render_template(
        "index.html",
        meds=meds,
        schedule=schedule_sorted,
        profile=profile
    )


@app.route("/medications", methods=["GET", "POST"])
def medications():
    meds = read_json(MEDS_FILE, [])

    if request.method == "POST":
        # Basic medication info
        title = request.form.get("title", "").strip()
        dosage = request.form.get("dosage", "").strip()
        times_per_day = request.form.get("times_per_day", "").strip()
        time_of_day = request.form.get("time_of_day", "").strip()
        rx_number = request.form.get("rx_number", "").strip()
        pills_in_prescription = request.form.get("pills_in_prescription", "").strip()
        provider_instructions = request.form.get("provider_instructions", "").strip()

        if not title:
            flash("Medication title is required.", "danger")
            return redirect(url_for("medications"))

        med = {
            "id": f"med_{int(datetime.utcnow().timestamp())}",
            "title": title,
            "dosage": dosage,
            "times_per_day": times_per_day,
            "time_of_day": time_of_day,
            "rx_number": rx_number,
            "pills_in_prescription": pills_in_prescription,
            "provider_instructions": provider_instructions,
            "created_at": now_iso()
        }

        meds.append(med)
        write_json(MEDS_FILE, meds)
        flash("Medication added.", "success")
        return redirect(url_for("medications"))

    return render_template("medications.html", meds=meds)


@app.route("/medications/delete/<med_id>", methods=["POST"])
def delete_medication(med_id):
    meds = read_json(MEDS_FILE, [])
    meds = [m for m in meds if m.get("id") != med_id]
    write_json(MEDS_FILE, meds)
    flash("Medication removed.", "warning")
    return redirect(url_for("medications"))


@app.route("/schedule", methods=["GET", "POST"])
def schedule():
    meds = read_json(MEDS_FILE, [])
    schedule_entries = read_json(SCHEDULE_FILE, [])

    if request.method == "POST":
        medication_id = request.form.get("medication_id", "").strip()
        medication_title = request.form.get("medication_title", "").strip()

        # HTML5 datetime-local returns "YYYY-MM-DDTHH:MM"
        consumption_datetime = request.form.get("consumption_datetime", "").strip()

        status = request.form.get("status", "").strip()  # Taken / Skipped / Missed
        notes = request.form.get("notes", "").strip()

        if not consumption_datetime or not status:
            flash("Consumption date/time and status are required.", "danger")
            return redirect(url_for("schedule"))

        # In case user typed title instead of selecting
        if not medication_title and medication_id:
            found = next((m for m in meds if m.get("id") == medication_id), None)
            medication_title = found.get("title") if found else ""

        entry = {
            "id": f"sch_{int(datetime.utcnow().timestamp())}",
            "medication_id": medication_id,
            "medication_title": medication_title,
            "consumption_datetime": consumption_datetime,
            "status": status,
            "notes": notes,
            "created_at": now_iso()
        }

        schedule_entries.append(entry)
        write_json(SCHEDULE_FILE, schedule_entries)
        flash("Schedule entry saved.", "success")
        return redirect(url_for("schedule"))

    # show newest first
    schedule_sorted = sorted(schedule_entries, key=lambda x: x.get("consumption_datetime", ""), reverse=True)
    return render_template("schedule.html", meds=meds, schedule=schedule_sorted)


@app.route("/schedule/delete/<entry_id>", methods=["POST"])
def delete_schedule_entry(entry_id):
    schedule_entries = read_json(SCHEDULE_FILE, [])
    schedule_entries = [e for e in schedule_entries if e.get("id") != entry_id]
    write_json(SCHEDULE_FILE, schedule_entries)
    flash("Schedule entry removed.", "warning")
    return redirect(url_for("schedule"))


@app.route("/profile", methods=["POST"])
def save_profile():
    profile = {
        "provider_name": request.form.get("provider_name", "").strip(),
        "healthcare_org": request.form.get("healthcare_org", "").strip(),
        "insurance_plan": request.form.get("insurance_plan", "").strip(),
        "insurance_number": request.form.get("insurance_number", "").strip(),
        "phone_number": request.form.get("phone_number", "").strip(),
        "office_address": request.form.get("office_address", "").strip(),
        "updated_at": now_iso()
    }
    write_json(PROFILE_FILE, profile)
    flash("Medical profile saved.", "success")
    return redirect(url_for("index"))


@app.route("/connections")
def connections():
    # Placeholder page for integrating APP2 calculator later
    return render_template("connections.html")


# ---------- Simple APIs for future APP integration ----------
@app.route("/api/medications")
def api_medications():
    return jsonify(read_json(MEDS_FILE, []))

@app.route("/api/schedule")
def api_schedule():
    return jsonify(read_json(SCHEDULE_FILE, []))

@app.route("/api/profile")
def api_profile():
    return jsonify(read_json(PROFILE_FILE, {}))


if __name__ == "__main__":
    # Local dev only. Render uses gunicorn.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
