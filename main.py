from patient import add_patient, get_all_patients, get_patient_by_id

print("Patient Management System")

patients = get_all_patients()

for patient in patients:
    print(patient)


print("\nSearch Patient by ID")

patient = get_patient_by_id(30001)

print(patient)

print("\nAdd New Patient")

add_patient(
    "Male",
    "2000-05-20",
    "Espoo",
    "0401234567",
    "O+"
)