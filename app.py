import json
from pathlib import Path
from datetime import datetime
import streamlit as st

DATA_FILE = Path("hospital_data.json")
DEFAULT_DOCTORS = [
    {"id": 1, "name": "Dr. Asha", "specialty": "Emergency Medicine", "available": True},
    {"id": 2, "name": "Dr. Ravi", "specialty": "General Medicine", "available": True},
    {"id": 3, "name": "Dr. Meera", "specialty": "Cardiology", "available": True},
    {"id": 4, "name": "Dr. Kiran", "specialty": "Orthopedics", "available": True},
    {"id": 5, "name": "Dr. Neha", "specialty": "Pediatrics", "available": True},
]

def fresh_data():
    return {
        "patients": [],
        "doctors": DEFAULT_DOCTORS.copy(),
        "total_beds": 20,
        "activities": ["Prototype started."],
        "next_patient_id": 101,
    }

def load_data():
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            base = fresh_data()
            base.update(data)
            return base
        except (json.JSONDecodeError, OSError):
            pass
    return fresh_data()

def save_data():
    DATA_FILE.write_text(json.dumps(st.session_state.data, indent=2), encoding="utf-8")

def log_activity(message):
    stamp = datetime.now().strftime("%d-%m-%Y %H:%M")
    st.session_state.data["activities"].insert(0, f"{stamp} — {message}")
    st.session_state.data["activities"] = st.session_state.data["activities"][:100]
    save_data()

if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data
patients = data["patients"]
doctors = data["doctors"]
occupied_beds = sum(1 for p in patients if p.get("bed_assigned", False))
available_beds = max(0, data["total_beds"] - occupied_beds)

st.set_page_config(page_title="Hospital Emergency Management", page_icon="🏥", layout="wide")

st.markdown("""
<style>
    .main {background-color: #f6f8fc;}
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    .hero {padding: 1.2rem 1.4rem; border-radius: 16px; background: linear-gradient(110deg,#123b69,#1976a8); color: white; margin-bottom: 1rem;}
    .hero h1 {color:white; margin:0; font-size:2rem;}
    .hero p {color:#eaf4ff; margin:.35rem 0 0 0;}
    .small-note {color:#64748b; font-size:.9rem;}
    div[data-testid="stMetric"] {background:white; border:1px solid #e6ebf2; padding:14px; border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🏥 Hospital Emergency Management System</h1>
  <p>Student prototype • Patient registration • Emergency triage • Doctors • Beds • Activity tracking</p>
</div>
""", unsafe_allow_html=True)

st.warning("Educational demo only. Use fictional data; this prototype is not intended for real patient care or clinical decisions.")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Register Patient", "Patient Records", "Doctor Management", "Bed Management", "Recent Activities"]
)
st.sidebar.markdown("---")
st.sidebar.caption("Prototype data is saved locally in hospital_data.json on the computer running this app.")

if page == "Dashboard":
    st.subheader("Hospital Dashboard")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registered patients", len(patients))
    c2.metric("Critical patients", sum(p["priority"] == "Critical" for p in patients))
    c3.metric("Available doctors", sum(d["available"] for d in doctors))
    c4.metric("Available beds", available_beds)
    st.markdown("### Emergency waiting list")
    waiting = [p for p in patients if p.get("status") != "Discharged"]
    priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    waiting.sort(key=lambda p: (priority_order.get(p["priority"], 4), p["created_at"]))
    if waiting:
        rows = [{
            "Patient ID": p["id"], "Name": p["name"], "Age": p["age"],
            "Symptoms": p["symptoms"], "Priority": p["priority"],
            "Status": p["status"], "Doctor": p.get("doctor") or "Not assigned"
        } for p in waiting]
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.info("No patients registered yet. Use Register Patient to add a demo record.")
    st.markdown("### Bed summary")
    st.progress(min(occupied_beds / max(data["total_beds"], 1), 1.0))
    st.write(f"**{occupied_beds} occupied** out of **{data['total_beds']}** beds · **{available_beds} available**")

elif page == "Register Patient":
    st.subheader("Register a Patient")
    with st.form("patient_form", clear_on_submit=True):
        a, b = st.columns(2)
        with a:
            name = st.text_input("Patient name")
            age = st.number_input("Age", min_value=0, max_value=120, value=18, step=1)
            gender = st.selectbox("Gender", ["Female", "Male", "Other", "Prefer not to say"])
        with b:
            symptoms = st.text_area("Symptoms / reason for visit", height=95)
            priority = st.selectbox("Emergency priority", ["Critical", "High", "Medium", "Low"], index=2)
            assign_bed = st.checkbox("Assign a bed now", value=False)
        available_doctors = [d for d in doctors if d["available"]]
        doctor_options = ["Not assigned"] + [f'{d["name"]} — {d["specialty"]}' for d in available_doctors]
        selected_doctor = st.selectbox("Assign doctor (optional)", doctor_options)
        submitted = st.form_submit_button("Register Patient", type="primary")
    if submitted:
        if not name.strip() or not symptoms.strip():
            st.error("Please enter the patient's name and symptoms.")
        elif assign_bed and available_beds <= 0:
            st.error("No beds are currently available. Uncheck 'Assign a bed now' or increase bed capacity.")
        else:
            doctor_name = selected_doctor.split(" — ")[0] if selected_doctor != "Not assigned" else ""
            patient = {
                "id": data["next_patient_id"],
                "name": name.strip(),
                "age": int(age),
                "gender": gender,
                "symptoms": symptoms.strip(),
                "priority": priority,
                "doctor": doctor_name,
                "bed_assigned": bool(assign_bed),
                "status": "Admitted" if assign_bed else "Waiting",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            patients.append(patient)
            data["next_patient_id"] += 1
            save_data()
            log_activity(f'Patient {patient["id"]} ({patient["name"]}) registered — {priority} priority.')
            st.success(f'Patient registered successfully. Patient ID: {patient["id"]}')
            st.info("Keep the patient ID to search for this record.")

elif page == "Patient Records":
    st.subheader("Patient Records & Search")
    search = st.text_input("Search by patient ID or name")
    filtered = patients
    if search.strip():
        q = search.strip().lower()
        filtered = [p for p in patients if q in str(p["id"]).lower() or q in p["name"].lower()]
    if filtered:
        st.dataframe([{
            "ID": p["id"], "Name": p["name"], "Age": p["age"], "Gender": p["gender"],
            "Symptoms": p["symptoms"], "Priority": p["priority"], "Doctor": p.get("doctor") or "Not assigned",
            "Bed": "Assigned" if p.get("bed_assigned") else "No",
            "Status": p["status"]
        } for p in filtered], use_container_width=True, hide_index=True)
        st.markdown("### Update a patient")
        patient_ids = [p["id"] for p in filtered]
        selected_id = st.selectbox("Choose patient ID", patient_ids)
        selected = next(p for p in patients if p["id"] == selected_id)
        x, y, z = st.columns(3)
        with x:
            new_priority = st.selectbox("Priority", ["Critical", "High", "Medium", "Low"], index=["Critical", "High", "Medium", "Low"].index(selected["priority"]), key="edit_priority")
        with y:
            new_status = st.selectbox("Status", ["Waiting", "Admitted", "Under treatment", "Discharged"], index=["Waiting", "Admitted", "Under treatment", "Discharged"].index(selected["status"]), key="edit_status")
        with z:
            doctor_names = ["Not assigned"] + [d["name"] for d in doctors]
            current_doctor = selected.get("doctor") or "Not assigned"
            new_doctor = st.selectbox("Doctor", doctor_names, index=doctor_names.index(current_doctor) if current_doctor in doctor_names else 0, key="edit_doctor")
        if st.button("Save Patient Update", type="primary"):
            selected["priority"] = new_priority
            selected["status"] = new_status
            selected["doctor"] = "" if new_doctor == "Not assigned" else new_doctor
            if new_status == "Discharged":
                selected["bed_assigned"] = False
            elif new_status == "Admitted" and not selected.get("bed_assigned") and available_beds > 0:
                selected["bed_assigned"] = True
            save_data()
            log_activity(f'Patient {selected_id} record updated.')
            st.success("Patient record updated.")
    else:
        st.info("No matching patient records found." if search else "No patient records yet.")

elif page == "Doctor Management":
    st.subheader("Doctor Management")
    st.dataframe([{"ID": d["id"], "Doctor": d["name"], "Specialty": d["specialty"], "Availability": "Available" if d["available"] else "Unavailable"} for d in doctors], use_container_width=True, hide_index=True)
    st.markdown("### Update doctor availability")
    doc_id = st.selectbox("Select doctor", [d["id"] for d in doctors], format_func=lambda i: next(d["name"] for d in doctors if d["id"] == i))
    doctor = next(d for d in doctors if d["id"] == doc_id)
    availability = st.selectbox("Availability", ["Available", "Unavailable"], index=0 if doctor["available"] else 1)
    if st.button("Update Doctor", type="primary"):
        doctor["available"] = availability == "Available"
        save_data()
        log_activity(f'{doctor["name"]} availability set to {availability}.')
        st.success("Doctor availability updated.")

elif page == "Bed Management":
    st.subheader("Hospital Bed Management")
    st.metric("Total beds", data["total_beds"])
    st.metric("Occupied beds", occupied_beds)
    st.metric("Available beds", available_beds)
    st.progress(min(occupied_beds / max(data["total_beds"], 1), 1.0))
    new_total = st.number_input("Set total bed capacity", min_value=max(1, occupied_beds), max_value=10000, value=max(data["total_beds"], occupied_beds), step=1)
    if st.button("Update Bed Capacity", type="primary"):
        data["total_beds"] = int(new_total)
        save_data()
        log_activity(f"Hospital bed capacity changed to {new_total}.")
        st.success(f"Bed capacity updated to {new_total}.")

elif page == "Recent Activities":
    st.subheader("Recent Activities")
    if data["activities"]:
        for item in data["activities"]:
            st.write("• " + item)
    else:
        st.info("No activity recorded yet.")

st.markdown("---")
st.markdown('<p class="small-note">Hospital Emergency Management System · Student project prototype</p>', unsafe_allow_html=True)
