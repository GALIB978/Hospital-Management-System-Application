
import sys
from pathlib import Path
from datetime import date, timedelta

import pytest

# Add project root directory to Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from patient import PatientManager


@pytest.fixture
def patient_manager():
    return PatientManager()


# TEST 1: Valid patient data
def test_valid_patient_data(patient_manager):

    data = {
        "gender": "Male",
        "date_of_birth": "2000-05-15",
        "blood_group": "B+",
        "city": "Helsinki",
        "contact_number": "0401234567"
    }

    result = patient_manager._validate_data(data)

    assert result["gender"] == "Male"
    assert result["city"] == "Helsinki"
    assert result["blood_group"] == "B+"


# TEST 2: Empty gender
def test_empty_gender(patient_manager):

    data = {
        "gender": " ",
        "date_of_birth": "2000-05-15",
        "city": "Helsinki",
        "contact_number": "0401234567"
    }

    with pytest.raises(ValueError):
        patient_manager._validate_data(data)


# TEST 3: Invalid date format
def test_invalid_date_format(patient_manager):

    data = {
        "date_of_birth": "15-05-2000"
    }

    with pytest.raises(ValueError):
        patient_manager._validate_data(data)


# TEST 4: Future date of birth
def test_future_date_of_birth(patient_manager):

    future_date = (date.today() + timedelta(days=1)).isoformat()

    data = {
        "date_of_birth": future_date
    }

    with pytest.raises(ValueError):
        patient_manager._validate_data(data)


# TEST 5: Optional blood group
def test_optional_blood_group(patient_manager):

    data = {
        "blood_group": None
    }

    result = patient_manager._validate_data(data)

    assert result["blood_group"] is None


# TEST 6: Invalid patient ID
@pytest.mark.parametrize("patient_id", [0, -1, "100", None, True])
def test_invalid_patient_id(patient_manager, patient_id):

    with pytest.raises(ValueError):
        patient_manager._validate_patient_id(patient_id)


# TEST 7: Valid patient ID
def test_valid_patient_id(patient_manager):

    patient_manager._validate_patient_id(30004)


# TEST 8: Missing required fields
def test_missing_required_fields(patient_manager):

    with pytest.raises(ValueError):
        patient_manager.add_patient(
            gender=None,
            date_of_birth="2000-05-15",
            city="Helsinki",
            contact_number="0401234567"
        )
