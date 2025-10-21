"""Create an event in Solteq Tand if it has not been created yet."""

import logging

from processes.application_handler import get_app

logger = logging.getLogger(__name__)


def create_event_if_not_created(queue_element_data, solteq_tand_db_object):
    """
    Check if the event 'Afgang til klinik 751' is already processed for the patient.
    If not, process the event.
    """
    # Get the application instance
    solteq_app = get_app()

    if solteq_app is None:
        raise ValueError("Could not get application instance.")

    logger.info(
        "Checking if the event 'Afgang til klinik 751' is already processed for the patient."
    )
    events = solteq_tand_db_object.get_list_of_events(
        filters={
            "p.cpr": queue_element_data["patient_cpr"],
            "e.currentStateText": "Afgang til klinik 751",
            "e.archived": 1,
        }
    )
    if not events:
        logger.info("Event 'Afgang til klinik 751' not found, proceeding to create it.")
        solteq_app.process_event()
        logger.info("Event 'Afgang til klinik 751' created successfully.")
    else:
        logger.info("Event 'Afgang til klinik 751' already exists, no action needed.")
