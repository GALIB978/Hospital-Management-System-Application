
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from doctor import (
    add_doctor,
    get_doctor_by_id,
    get_all_doctors,
    update_doctor,
    delete_doctor
)


def test_doctor_mysql_integration():

    doctor_id = None

    try:
        # CREATE
        doctor_id = add_doctor(
            employee_id=12,
            specialization="Integration Testing",
            qualification="MBBS",
            experience_years=5
        )

        assert doctor_id is not None

        # READ BY ID
        doctor = get_doctor_by_id(doctor_id)

        assert doctor is not None
        assert doctor[0] == doctor_id
        assert doctor[2] == "Integration Testing"

        # READ ALL
        doctors = get_all_doctors()

        assert any(d[0] == doctor_id for d in doctors)

        # UPDATE
        updated = update_doctor(
            doctor_id,
            specialization="Updated Testing",
            experience_years=7
        )

        assert updated is True

        updated_doctor = get_doctor_by_id(doctor_id)

        assert updated_doctor[2] == "Updated Testing"
        assert updated_doctor[4] == 7

    finally:
        # DELETE ONLY THE TEST RECORD
        if doctor_id is not None:
            deleted = delete_doctor(doctor_id)
            assert deleted is True

    # VERIFY DELETION
    assert get_doctor_by_id(doctor_id) is None
