"""Update patient information based on age and clinic preferences."""

import logging

from helpers.app_context import app_context
from processes.application_handler import get_app

logger = logging.getLogger(__name__)


def update_patient_info(is_patient_under_16):
    """
    Update the patient's status, primary clinic, and primary dentist based on age.
    Returns the template name and discharge document filename.
    """
    # Get the application instance
    solteq_app = get_app()

    if solteq_app is None:
        raise ValueError("Could not get application instance.")

    # Set values based on the patient's age.
    if is_patient_under_16:
        status = "Frit valg 0-15 år"
        discharge_document_filename = "Udskrivning til privat praksis 0-15 år"
    else:
        status = "Frit valg fra 16 år"
        discharge_document_filename = "Udskrivning til privat praksis fra 16 år"

    # Change status if needed.
    patient_status = app_context.primary_clinic_and_patient_data[0]["patientStatus"]
    if patient_status is None:
        raise ValueError("Patient status is None, cannot proceed with update.")

    logger.info("Checking if the patient status needs to be updated to '%s'.", status)
    if patient_status != status:
        logger.info("Patient status is '%s', updating to '%s'.", patient_status, status)
        solteq_app.change_status(status=status)
    else:
        logger.info("Patient status is already '%s', no update needed.", status)

    # Change primary clinic if not already set.
    logger.info("Checking if the primary clinic needs to be updated.")

    primary_clinic = app_context.primary_clinic_and_patient_data[0][
        "preferredDentalClinicName"
    ]
    is_field_locked = app_context.primary_clinic_and_patient_data[0][
        "isPreferredDentalClinicLocked"
    ]
    default_clinic_name = "Tandplejen Aarhus"

    if primary_clinic != default_clinic_name:
        logger.info(
            "Primary clinic is '%s', updating to '%s'.",
            primary_clinic,
            default_clinic_name,
        )
        solteq_app.change_primary_clinic(
            current_primary_clinic=primary_clinic, is_field_locked=is_field_locked
        )
    else:
        logger.info(
            "Primary clinic is already '%s', no update needed.", default_clinic_name
        )

    # Change primary dentist if not already set.
    logger.info("Checking if the primary dentist needs to be updated.")

    default_clinician_name = " Frit valg"
    clinician_name = app_context.primary_clinic_and_patient_data[0]["clinicianName"]

    if clinician_name != default_clinician_name:
        logger.info(
            "Primary dentist is '%s', updating to '%s'.",
            clinician_name,
            default_clinician_name,
        )
        solteq_app.change_primary_patient_dentist(new_value=default_clinician_name)
    else:
        logger.info(
            "Primary dentist is already '%s', no update needed.", default_clinician_name
        )

    return discharge_document_filename
