
from datetime import date
import mysql.connector
from db import get_connection


class PatientManager:

    ALLOWED_FIELDS = {
        "gender": 10,
        "blood_group": 5,
        "city": 100,
        "contact_number": 30
    }

    REQUIRED_FIELDS = {
        "gender",
        "date_of_birth",
        "city",
        "contact_number"
    }

    # Validate patient data
    def _validate_data(self, data):

        validated = {}

        for field, value in data.items():

            if field not in self.ALLOWED_FIELDS and field != "date_of_birth":
                raise ValueError(f"Invalid field: {field}")

            # Blood group is optional
            if value is None:
                if field == "blood_group":
                    validated[field] = None
                    continue

                raise ValueError(f"{field} is required.")

            if field == "date_of_birth":

                if isinstance(value, str):
                    try:
                        value = date.fromisoformat(value)
                    except ValueError:
                        raise ValueError(
                            "Date must use YYYY-MM-DD format."
                        )

                if not isinstance(value, date):
                    raise ValueError("Invalid date of birth.")

                if value > date.today():
                    raise ValueError("Date cannot be in the future.")

            else:

                if not isinstance(value, str):
                    raise ValueError(f"{field} must be a string.")

                value = value.strip()

                if not value:
                    raise ValueError(f"{field} cannot be empty.")

                if len(value) > self.ALLOWED_FIELDS[field]:
                    raise ValueError(f"{field} is too long.")

            validated[field] = value

        return validated

    # Validate patient ID
    @staticmethod
    def _validate_patient_id(patient_id):

        if (
            isinstance(patient_id, bool)
            or not isinstance(patient_id, int)
            or patient_id <= 0
        ):
            raise ValueError("Patient ID must be a positive integer.")

    # Safely execute database queries
    @staticmethod
    def _execute(query, values=(), fetch=None):

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(query, values)

            if fetch == "all":
                return cursor.fetchall()

            if fetch == "one":
                return cursor.fetchone()

            connection.commit()

            if query.strip().upper().startswith("INSERT"):
                return cursor.lastrowid

            return cursor.rowcount > 0

        except Exception:
            if connection is not None:
                connection.rollback()
            raise

        finally:
            try:
                if cursor is not None:
                    cursor.close()
            finally:
                if connection is not None:
                    connection.close()

    # CREATE
    def add_patient(
        self,
        gender,
        date_of_birth,
        city,
        contact_number,
        blood_group=None
    ):

        data = {
            "gender": gender,
            "date_of_birth": date_of_birth,
            "blood_group": blood_group,
            "city": city,
            "contact_number": contact_number
        }

        missing_fields = self.REQUIRED_FIELDS - {
            field for field, value in data.items() if value is not None
        }

        if missing_fields:
            raise ValueError(
                f"Required fields are missing: {', '.join(sorted(missing_fields))}"
            )

        data = self._validate_data(data)

        query = """
            INSERT INTO patient
            (gender, date_of_birth, blood_group, city, contact_number)
            VALUES (%s, %s, %s, %s, %s)
        """

        return self._execute(query, tuple(data.values()))

    # READ ALL
    def get_all_patients(self):

        return self._execute(
            "SELECT * FROM patient ORDER BY patient_id",
            fetch="all"
        )

    # READ BY ID
    def get_patient_by_id(self, patient_id):

        self._validate_patient_id(patient_id)

        return self._execute(
            "SELECT * FROM patient WHERE patient_id = %s",
            (patient_id,),
            fetch="one"
        )

    # UPDATE
    def update_patient(self, patient_id, **updates):

        self._validate_patient_id(patient_id)

        if not updates:
            raise ValueError("Provide at least one field to update.")

        data = self._validate_data(updates)

        fields = ", ".join(
            f"{field} = %s" for field in data
        )

        query = f"""
            UPDATE patient
            SET {fields}
            WHERE patient_id = %s
        """

        values = tuple(data.values()) + (patient_id,)

        return self._execute(query, values)

    # DELETE
    def delete_patient(self, patient_id):

        self._validate_patient_id(patient_id)

        try:
            return self._execute(
                "DELETE FROM patient WHERE patient_id = %s",
                (patient_id,)
            )

        except mysql.connector.IntegrityError:
            raise ValueError(
                "Cannot delete patient because other records "
                "reference this patient."
            )


# Shared PatientManager object
patient_manager = PatientManager()


# Functions for other project files

def add_patient(
    gender,
    date_of_birth,
    city,
    contact_number,
    blood_group=None
):

    return patient_manager.add_patient(
        gender,
        date_of_birth,
        city,
        contact_number,
        blood_group
    )


def get_all_patients():
    return patient_manager.get_all_patients()


def get_patient_by_id(patient_id):
    return patient_manager.get_patient_by_id(patient_id)


def update_patient(patient_id, **updates):
    return patient_manager.update_patient(patient_id, **updates)


def delete_patient(patient_id):
    return patient_manager.delete_patient(patient_id)
