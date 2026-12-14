
import sys
from pathlib import Path

import pytest

# Add project root directory to Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from doctor import DoctorManager


@pytest.fixture
def doctor_manager():
    return DoctorManager()


# TEST 1: Valid doctor data
def test_valid_doctor_data(doctor_manager):

    data = {
        "employee_id": 12,
        "specialization": "Cardiology",
        "qualification": "MBBS",
        "experience_years": 5
    }

    result = doctor_manager._validate_data(data)

    assert result["employee_id"] == 12
    assert result["specialization"] == "Cardiology"
    assert result["qualification"] == "MBBS"
    assert result["experience_years"] == 5


# TEST 2: Invalid employee ID
@pytest.mark.parametrize("employee_id", [0, -1, "12", True])
def test_invalid_employee_id(doctor_manager, employee_id):

    data = {
        "employee_id": employee_id
    }

    with pytest.raises(ValueError):
        doctor_manager._validate_data(data)


# TEST 3: Empty specialization
def test_empty_specialization(doctor_manager):

    data = {
        "specialization": " "
    }

    with pytest.raises(ValueError):
        doctor_manager._validate_data(data)


# TEST 4: Empty qualification
def test_empty_qualification(doctor_manager):

    data = {
        "qualification": " "
    }

    with pytest.raises(ValueError):
        doctor_manager._validate_data(data)


# TEST 5: Negative experience years
def test_negative_experience_years(doctor_manager):

    data = {
        "experience_years": -1
    }

    with pytest.raises(ValueError):
        doctor_manager._validate_data(data)


# TEST 6: Invalid experience years
@pytest.mark.parametrize("experience", ["five", 2.5, None, True])
def test_invalid_experience_years(doctor_manager, experience):

    data = {
        "experience_years": experience
    }

    with pytest.raises(ValueError):
        doctor_manager._validate_data(data)


# TEST 7: Valid doctor ID
def test_valid_doctor_id(doctor_manager):

    doctor_manager._validate_doctor_id(102)


# TEST 8: Invalid doctor ID
@pytest.mark.parametrize("doctor_id", [0, -1, "102", None, True])
def test_invalid_doctor_id(doctor_manager, doctor_id):

    with pytest.raises(ValueError):
        doctor_manager._validate_doctor_id(doctor_id)


# TEST 9: Invalid field name
def test_invalid_field_name(doctor_manager):

    data = {
        "invalid_field": "Test"
    }

    with pytest.raises(ValueError):
        doctor_manager._validate_data(data)


# TEST 10: Specialization too long
def test_specialization_too_long(doctor_manager):

    data = {
        "specialization": "A" * 101
    }

    with pytest.raises(ValueError):
        doctor_manager._validate_data(data)


# TEST 11: Optional employee ID
def test_optional_employee_id(doctor_manager):

    data = {
        "employee_id": None
    }

    result = doctor_manager._validate_data(data)

    assert result["employee_id"] is None
