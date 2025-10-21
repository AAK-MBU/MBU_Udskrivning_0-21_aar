"""Create reminders for booking appointments based on patient age."""

import logging

from processes.application_handler import get_app
from processes.subprocesses.helper_functions import future_dates

logger = logging.getLogger(__name__)


def create_booking_reminders(
    queue_element_data,
    solteq_tand_db_object,
    is_patient_under_16,
):
    """
    Set booking reminders based on the patient's age.
    """

    # Get the application instance
    solteq_app = get_app()

    if solteq_app is None:
        raise ValueError("Could not get application instance.")

    booking_reminder_data = {
        "comboBoxBookingType": "Husk",
        "comboBoxDentist": " Frit valg",
        "comboBoxChair": "Frit valg",
        "dateTimePickerStartTime": "07:45",
        "textBoxDuration": "5",
        "comboBoxStatus": "Behovsaftale",
    }

    reminders = []
    logger.info("Finding future dates for booking reminders.")
    future_dates_values = future_dates(queue_element_data["patient_cpr"])
    future_dates_modified = [
        dt.replace(hour=7, minute=45) for dt in future_dates_values
    ]

    if is_patient_under_16:
        reminders.append(
            {
                **booking_reminder_data,
                "textBoxBookingText": "Frit valg fra 16 år",
                "futureDate": future_dates_values[0].strftime("%d-%m-%Y"),
                "futureDateTime": future_dates_modified[0].strftime(
                    "%Y-%m-%d %H:%M:%S.%f"
                )[:-3],
            }
        )
        reminders.append(
            {
                **booking_reminder_data,
                "textBoxBookingText": "Arkiveres 22 år",
                "futureDate": future_dates_values[1].strftime("%d-%m-%Y"),
                "futureDateTime": future_dates_modified[1].strftime(
                    "%Y-%m-%d %H:%M:%S.%f"
                )[:-3],
            }
        )
    else:
        reminders.append(
            {
                **booking_reminder_data,
                "textBoxBookingText": "Arkiveres 22 år",
                "futureDate": future_dates_values[1].strftime("%d-%m-%Y"),
                "futureDateTime": future_dates_modified[1].strftime(
                    "%Y-%m-%d %H:%M:%S.%f"
                )[:-3],
            }
        )

    # Check if the booking reminder is already set, else create booking reminders.
    logger.info("Checking for existing booking reminders.")
    for reminder in reminders:
        existing_reminders = solteq_tand_db_object.get_list_of_bookings(
            filters={
                "p.cpr": queue_element_data["patient_cpr"],
                "bt.Description": "Husk",
                "CONVERT(datetime2(0), b.StartTime)": reminder["futureDateTime"],
            }
        )
        if not existing_reminders:
            logger.info("Creating booking reminder for %s", reminder["futureDate"])
            solteq_app.create_booking_reminder(reminder)
            logger.info(
                "Booking reminder for %s created successfully.", reminder["futureDate"]
            )
        else:
            logger.info(
                "Booking reminder for %s already exists, skipping creation.",
                reminder["futureDate"],
            )
