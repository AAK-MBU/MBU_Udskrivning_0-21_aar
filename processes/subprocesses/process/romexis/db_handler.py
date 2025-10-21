"""
Database handler for retrieving person and image data.
"""

import logging

from mbu_rpa_core.exceptions import ProcessError

logger = logging.getLogger(__name__)


def get_person_info(db_handler, ssn: str) -> tuple | None:
    """Retrieve and validate person data from the database."""
    try:
        person_data = db_handler.get_person_data(external_id=ssn)
    except ProcessError as e:
        logger.error("Error retrieving person data: %s", e)
        raise

    if not person_data:
        logger.info("No person data found for SSN.")
        return None

    person = person_data[0]

    if not person.get("person_id"):
        logger.info("Person ID not found for SSN.")
        return None

    person_id = person["person_id"]

    if not person.get("first_name") and not person.get("last_name"):
        logger.info("Person name not found for SSN.")
        return None

    person_name = " ".join(
        filter(
            None,
            [
                person.get("first_name"),
                person.get("second_name"),
                person.get("third_name"),
                person.get("last_name"),
            ],
        )
    )

    return person_id, person_name


def get_image_data(db_handler, person_id: str) -> list:
    """Retrieve image IDs and image data from the database."""
    image_ids = []
    images_data = []

    image_ids = db_handler.get_image_ids(patient_id=person_id)

    if image_ids:
        images_data = db_handler.get_image_data(image_ids=image_ids)

    return images_data
