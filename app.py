import streamlit as st
import pandas as pd
from datetime import date, datetime

from patient import (
    add_patient, get_all_patients, get_patient_by_id,
    update_patient, delete_patient
)
from doctor import (
    add_doctor, get_all_doctors, get_doctor_by_id,
    update_doctor, delete_doctor
)


# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Hospital Management System",
    page_icon="🏥",
    layout="wide"
)


# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
.stApp {
    background-color: #f4f9fa;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #006b68, #009688);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.main-title {
    background: linear-gradient(110deg, #dff8f1, #e1f1ff);
    padding: 35px;
    border-radius: 18px;
    border: 1px solid #cce8e5;
    margin-bottom: 25px;
}

.main-title h1 {
    color: #075b59;
    font-size: 34px;
}

.main-title p {
    color: #526875;
    font-size: 16px;
}

h2, h3 {
    color: #075b59;
}

div[data-testid="stMetric"] {
    background: linear-gradient(110deg, #e0f7f1, #e2f1ff);
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #cce8e5;
}

div.stButton > button {
    background-color: #009688;
    color: white;
    border-radius: 25px;
    border: none;
    padding: 10px 22px;
}

div.stButton > button:hover {
    background-color: #006b68;
    color: white;
}

.footer {
    text-align: center;
    color: #71838a;
    padding: 25px;
    border-top: 1px solid #d5e2e2;
    margin-top: 35px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HELPER FUNCTIONS ----------------

def change_page(selected_page):
    st.session_state["page"] = selected_page


def load_patients():
    try:
        return get_all_patients()
    except Exception as error:
        st.error(f"Database error: {error}")
        return None


def load_doctors():
    try:
        return get_all_doctors()
    except Exception as error:
        st.error(f"Database error: {error}")
        return None


def convert_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


# ---------------- SIDEBAR ----------------

pages = ["Home", "Patient Management", "Doctor Management"]

if "page" not in st.session_state:
    st.session_state["page"] = "Home"

with st.sidebar:
    st.markdown("## 🏥 Hospital")
    st.markdown("### Management System")
    st.divider()

    st.markdown("### Navigation")

    st.radio(
        "Select Page",
        pages,
        key="page",
        label_visibility="collapsed"
    )

    st.divider()
    st.caption("ICT Robotics Project")


page = st.session_state["page"]


# ---------------- HOME PAGE ----------------

if page == "Home":

    st.markdown("""
    <div class="main-title">
        <h1>🏥 Hospital Management System</h1>
        <p>Manage patient and doctor information through a simple database application.</p>
    </div>
    """, unsafe_allow_html=True)

    patients = load_patients()
    doctors = load_doctors()

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "👥 Total Patients",
            f"{len(patients):,}" if patients is not None else "N/A"
        )

    with col2:
        st.metric(
            "🩺 Total Doctors",
            f"{len(doctors):,}" if doctors is not None else "N/A"
        )

    st.markdown("### 📚 Management Sections")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.subheader("👥 Patient Management")
            st.write("Add, view, search, update and delete patient records.")

            st.button(
                "Open Patient Management →",
                use_container_width=True,
                on_click=change_page,
                args=("Patient Management",)
            )

    with col2:
        with st.container(border=True):
            st.subheader("🩺 Doctor Management")
            st.write("Add, view, search, update and delete doctor records.")

            st.button(
                "Open Doctor Management →",
                use_container_width=True,
                on_click=change_page,
                args=("Doctor Management",)
            )

    st.markdown("""
    <div class="footer">
        🏥 Hospital Management System | ICT Robotics Project
    </div>
    """, unsafe_allow_html=True)


# ---------------- PATIENT MANAGEMENT ----------------

elif page == "Patient Management":

    st.title("👥 Patient Management")
    st.write("Manage patient information.")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["➕ Add Patient", "📋 View / Search", "✏️ Update", "🗑️ Delete"]
    )

    # ADD
    with tab1:
        with st.form("patient_add_form"):
            col1, col2 = st.columns(2)

            with col1:
                gender = st.selectbox("Gender", ["Male", "Female", "Other"])
                dob = st.date_input(
                    "Date of Birth",
                    value=date(2000, 1, 1),
                    max_value=date.today()
                )
                city = st.text_input("City")

            with col2:
                blood_group = st.selectbox(
                    "Blood Group",
                    ["Not specified", "A+", "A-", "B+", "B-",
                     "AB+", "AB-", "O+", "O-"]
                )
                contact = st.text_input("Contact Number")

            submitted = st.form_submit_button(
                "Add Patient", use_container_width=True
            )

            if submitted:
                try:
                    new_id = add_patient(
                        gender, dob, city, contact,
                        None if blood_group == "Not specified" else blood_group
                    )
                    st.success(f"Patient added successfully! ID: {new_id}")
                    
                except Exception as error:
                    st.error(str(error))

    # VIEW AND SEARCH
    with tab2:
        patients = load_patients()

        if patients is not None:
            search_id = st.number_input(
                "Search by Patient ID",
                min_value=0,
                step=1,
                key="patient_search"
            )

            if st.button("Search Patient"):
                if search_id > 0:
                    try:
                        record = get_patient_by_id(int(search_id))
                        if record:
                            st.dataframe(
                                pd.DataFrame([record], columns=[
                                    "Patient ID", "Gender", "Date of Birth",
                                    "Blood Group", "City", "Contact Number"
                                ]),
                                use_container_width=True,
                                hide_index=True
                            )
                        else:
                            st.warning("Patient not found.")
                    except Exception as error:
                        st.error(str(error))
                else:
                    st.warning("Enter a valid Patient ID.")

            st.divider()
            st.subheader("All Patient Records")

            if patients:
                st.dataframe(
                    pd.DataFrame(patients, columns=[
                        "Patient ID", "Gender", "Date of Birth",
                        "Blood Group", "City", "Contact Number"
                    ]),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No patient records found.")

    # UPDATE
    with tab3:
        patients = load_patients()

        if patients:
            patient_ids = [p[0] for p in patients]
            patient_id = st.selectbox(
                "Select Patient ID",
                patient_ids,
                key="patient_update_id"
            )

            patient = get_patient_by_id(patient_id)

            if patient:
                with st.form("patient_update_form"):
                    col1, col2 = st.columns(2)

                    with col1:
                        genders = ["Male", "Female", "Other"]
                        gender = st.selectbox(
                            "Gender",
                            genders,
                            index=genders.index(patient[1])
                            if patient[1] in genders else 0
                        )

                        dob = st.date_input(
                            "Date of Birth",
                            value=convert_date(patient[2]),
                            max_value=date.today()
                        )

                        groups = [
                            "", "A+", "A-", "B+", "B-",
                            "AB+", "AB-", "O+", "O-"
                        ]
                        current_group = patient[3] or ""

                        blood_group = st.selectbox(
                            "Blood Group",
                            groups,
                            index=groups.index(current_group)
                            if current_group in groups else 0
                        )

                    with col2:
                        city = st.text_input("City", value=patient[4] or "")
                        contact = st.text_input(
                            "Contact Number", value=patient[5] or ""
                        )

                    submitted = st.form_submit_button(
                        "Update Patient", use_container_width=True
                    )

                    if submitted:
                        try:
                            result = update_patient(
                                patient_id,
                                gender=gender,
                                date_of_birth=dob,
                                blood_group=blood_group or None,
                                city=city,
                                contact_number=contact
                            )

                            if result:
                                st.success("Patient updated successfully!")
                            else:
                                st.info("No changes were made.")
                            
                        except Exception as error:
                            st.error(str(error))
        elif patients == []:
            st.info("No patients available to update.")

    # DELETE
    with tab4:
        patients = load_patients()

        if patients:
            patient_id = st.selectbox(
                "Select Patient ID to Delete",
                [p[0] for p in patients],
                key="patient_delete_id"
            )

            confirm = st.checkbox(
                "I confirm that I want to delete this patient."
            )

            if st.button("Delete Patient", type="primary"):
                if confirm:
                    try:
                        result = delete_patient(patient_id)
                        if result:
                            st.success("Patient deleted successfully!")
                        else:
                            st.warning("Patient was not deleted.")
                        
                    except Exception as error:
                        st.error(str(error))
                else:
                    st.warning("Please confirm before deleting.")
        elif patients == []:
            st.info("No patients available to delete.")


# ---------------- DOCTOR MANAGEMENT ----------------

elif page == "Doctor Management":

    st.title("🩺 Doctor Management")
    st.write("Manage doctor information.")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["➕ Add Doctor", "📋 View / Search", "✏️ Update", "🗑️ Delete"]
    )

    # ADD
    with tab1:
        with st.form("doctor_add_form"):
            col1, col2 = st.columns(2)

            with col1:
                employee_id = st.text_input(
                    "Employee ID (Optional)",
                    placeholder="Leave blank if not available"
                )
                specialization = st.text_input("Specialization")

            with col2:
                qualification = st.text_input("Qualification")
                experience = st.number_input(
                    "Experience (Years)", min_value=0, step=1
                )

            submitted = st.form_submit_button(
                "Add Doctor", use_container_width=True
            )

            if submitted:
                try:
                    new_id = add_doctor(
                        int(employee_id) if employee_id.strip() else None,
                        specialization,
                        qualification,
                        int(experience)
                    )
                    st.success(f"Doctor added successfully! ID: {new_id}")
                
                except Exception as error:
                    st.error(str(error))

    # VIEW AND SEARCH
    with tab2:
        doctors = load_doctors()

        if doctors is not None:
            search_id = st.number_input(
                "Search by Doctor ID",
                min_value=0,
                step=1,
                key="doctor_search"
            )

            if st.button("Search Doctor"):
                if search_id > 0:
                    try:
                        record = get_doctor_by_id(int(search_id))
                        if record:
                            st.dataframe(
                                pd.DataFrame([record], columns=[
                                    "Doctor ID", "Employee ID",
                                    "Specialization", "Qualification",
                                    "Experience Years"
                                ]),
                                use_container_width=True,
                                hide_index=True
                            )
                        else:
                            st.warning("Doctor not found.")
                    except Exception as error:
                        st.error(str(error))
                else:
                    st.warning("Enter a valid Doctor ID.")

            st.divider()
            st.subheader("All Doctor Records")

            if doctors:
                st.dataframe(
                    pd.DataFrame(doctors, columns=[
                        "Doctor ID", "Employee ID", "Specialization",
                        "Qualification", "Experience Years"
                    ]),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No doctor records found.")

    # UPDATE
    with tab3:
        doctors = load_doctors()

        if doctors:
            doctor_id = st.selectbox(
                "Select Doctor ID",
                [d[0] for d in doctors],
                key="doctor_update_id"
            )

            doctor = get_doctor_by_id(doctor_id)

            if doctor:
                with st.form("doctor_update_form"):
                    col1, col2 = st.columns(2)

                    with col1:
                        employee_id = st.number_input(
                            "Employee ID",
                            min_value=1,
                            step=1,
                            value=max(1, int(doctor[1] or 1))
                        )
                        specialization = st.text_input(
                            "Specialization", value=doctor[2] or ""
                        )

                    with col2:
                        qualification = st.text_input(
                            "Qualification", value=doctor[3] or ""
                        )
                        experience = st.number_input(
                            "Experience (Years)",
                            min_value=0,
                            step=1,
                            value=max(0, int(doctor[4] or 0))
                        )

                    submitted = st.form_submit_button(
                        "Update Doctor", use_container_width=True
                    )

                    if submitted:
                        try:
                            result = update_doctor(
                                doctor_id,
                                employee_id=int(employee_id),
                                specialization=specialization,
                                qualification=qualification,
                                experience_years=int(experience)
                            )

                            if result:
                                st.success("Doctor updated successfully!")
                            else:
                                st.info("No changes were made.")
                            
                        except Exception as error:
                            st.error(str(error))
        elif doctors == []:
            st.info("No doctors available to update.")

    # DELETE
    with tab4:
        doctors = load_doctors()

        if doctors:
            doctor_id = st.selectbox(
                "Select Doctor ID to Delete",
                [d[0] for d in doctors],
                key="doctor_delete_id"
            )

            confirm = st.checkbox(
                "I confirm that I want to delete this doctor."
            )

            if st.button("Delete Doctor", type="primary"):
                if confirm:
                    try:
                        result = delete_doctor(doctor_id)
                        if result:
                            st.success("Doctor deleted successfully!")
                        else:
                            st.warning("Doctor was not deleted.")
                        
                    except Exception as error:
                        st.error(str(error))
                else:
                    st.warning("Please confirm before deleting.")


# ---------------- FOOTER ----------------

st.sidebar.divider()
st.sidebar.caption("Developed with Python, Streamlit and MySQL")