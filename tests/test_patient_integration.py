
"""
Patient MySQL Integration Test

Tests patient CRUD operations using the actual MySQL database.
"""

import sys
from pathlib import Path
from datetime import date

# Add project root to Python import path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from patient import (
    add_patient,
    get_patient_by_id,
    get_all_patients,
    update_patient,
    delete_patient
)


def test_patient_mysql_integration():

    patient_id = None

    try:
        # 1. CREATE: Add a test patient
        patient_id = add_patient(
            gender="Male",
            date_of_birth=date(2000, 1, 1),
            blood_group="O+",
            city="IntegrationTestCity",
            contact_number="TEST-INTEGRATION-001"
        )

        assert patient_id is not None
        print(f"\nPatient created successfully. ID: {patient_id}")

        # 2. READ: Retrieve patient by ID
        patient = get_patient_by_id(patient_id)

        assert patient is not None
        assert patient[0] == patient_id
        assert patient[4] == "IntegrationTestCity"

        print("Patient retrieved successfully.")

        # 3. READ: Check patient in all patients
        patients = get_all_patients()

        assert any(p[0] == patient_id for p in patients)

        print("Patient found in all patients list.")

        # 4. UPDATE: Update patient information
        updated = update_patient(
            patient_id,
            gender="Male",
            date_of_birth=date(2000, 1, 1),
            blood_group="O+",
            city="IntegrationTestUpdated",
            contact_number="TEST-INTEGRATION-002"
        )

        assert updated is True

        updated_patient = get_patient_by_id(patient_id)

        assert updated_patient is not None
        assert updated_patient[4] == "IntegrationTestUpdated"
        assert updated_patient[5] == "TEST-INTEGRATION-002"

        print("Patient update successful.")

    finally:
        # 5. CLEANUP: Delete test patient
        if patient_id is not None:
            deleted = delete_patient(patient_id)

            assert deleted is True
            print("Test patient deleted successfully.")

    # 6. VERIFY: Confirm patient was deleted
    assert get_patient_by_id(patient_id) is None

    print("Integration test completed successfully.")


# TEST 2: Delete non-existing patient
def test_delete_non_existing_patient():

    result = delete_patient(999999)

    assert result is False
