
import mysql.connector
from db import get_connection


class DoctorManager:

    ALLOWED_FIELDS = {
        "employee_id",
        "specialization",
        "qualification",
        "experience_years"
    }

    STRING_FIELDS = {
        "specialization": 100,
        "qualification": 100
    }

    # Validate doctor data
    def _validate_data(self, data):

        validated = {}

        for field, value in data.items():

            if field not in self.ALLOWED_FIELDS:
                raise ValueError(f"Invalid field: {field}")

            # Employee ID can be NULL
            if value is None:
                if field == "employee_id":
                    validated[field] = None
                    continue

                raise ValueError(f"{field} is required.")

            if field == "employee_id":

                if (
                    isinstance(value, bool)
                    or not isinstance(value, int)
                    or value <= 0
                ):
                    raise ValueError(
                        "Employee ID must be a positive integer."
                    )

            elif field == "experience_years":

                if (
                    isinstance(value, bool)
                    or not isinstance(value, int)
                    or value < 0
                ):
                    raise ValueError(
                        "Experience years must be a non-negative integer."
                    )

            else:

                if not isinstance(value, str):
                    raise ValueError(f"{field} must be a string.")

                value = value.strip()

                if not value:
                    raise ValueError(f"{field} cannot be empty.")

                if len(value) > self.STRING_FIELDS[field]:
                    raise ValueError(f"{field} is too long.")

            validated[field] = value

        return validated

    # Validate doctor ID
    @staticmethod
    def _validate_doctor_id(doctor_id):

        if (
            isinstance(doctor_id, bool)
            or not isinstance(doctor_id, int)
            or doctor_id <= 0
        ):
            raise ValueError(
                "Doctor ID must be a positive integer."
            )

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

            if query.strip().upper().startswith("INSERT"):
                generated_id = cursor.lastrowid
                connection.commit()
                return generated_id

            connection.commit()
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
    def add_doctor(
        self,
        employee_id,
        specialization,
        qualification,
        experience_years
    ):

        data = {
            "employee_id": employee_id,
            "specialization": specialization,
            "qualification": qualification,
            "experience_years": experience_years
        }

        data = self._validate_data(data)

        query = """
            INSERT INTO doctor
            (
                employee_id,
                specialization,
                qualification,
                experience_years
            )
            VALUES (%s, %s, %s, %s)
        """

        values = (
            data["employee_id"],
            data["specialization"],
            data["qualification"],
            data["experience_years"]
        )

        try:
            return self._execute(query, values)

        except mysql.connector.IntegrityError as error:
            raise ValueError(
                "Employee ID does not exist or the data violates "
                "a database constraint."
            ) from error

    # READ ALL
    def get_all_doctors(self):

        return self._execute(
            "SELECT * FROM doctor ORDER BY doctor_id",
            fetch="all"
        )

    # READ BY ID
    def get_doctor_by_id(self, doctor_id):

        self._validate_doctor_id(doctor_id)

        return self._execute(
            "SELECT * FROM doctor WHERE doctor_id = %s",
            (doctor_id,),
            fetch="one"
        )

    # UPDATE
    def update_doctor(self, doctor_id, **updates):

        self._validate_doctor_id(doctor_id)

        if not updates:
            raise ValueError(
                "Provide at least one field to update."
            )

        data = self._validate_data(updates)

        fields = ", ".join(
            f"{field} = %s" for field in data
        )

        query = f"""
            UPDATE doctor
            SET {fields}
            WHERE doctor_id = %s
        """

        values = tuple(data.values()) + (doctor_id,)

        try:
            return self._execute(query, values)

        except mysql.connector.IntegrityError as error:
            raise ValueError(
                "The update violates a database relationship or constraint."
            ) from error

    # DELETE
    def delete_doctor(self, doctor_id):

        self._validate_doctor_id(doctor_id)

        try:
            return self._execute(
                "DELETE FROM doctor WHERE doctor_id = %s",
                (doctor_id,)
            )

        except mysql.connector.IntegrityError as error:
            raise ValueError(
                "Cannot delete doctor because other records reference this doctor."
            ) from error


# Shared DoctorManager object
doctor_manager = DoctorManager()


# Functions for other project files

def add_doctor(
    employee_id,
    specialization,
    qualification,
    experience_years
):

    return doctor_manager.add_doctor(
        employee_id,
        specialization,
        qualification,
        experience_years
    )


def get_all_doctors():
    return doctor_manager.get_all_doctors()


def get_doctor_by_id(doctor_id):
    return doctor_manager.get_doctor_by_id(doctor_id)


def update_doctor(doctor_id, **updates):
    return doctor_manager.update_doctor(doctor_id, **updates)


def delete_doctor(doctor_id):
    return doctor_manager.delete_doctor(doctor_id)
