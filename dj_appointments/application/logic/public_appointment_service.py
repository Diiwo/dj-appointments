# ======================================================================
# PUBLIC APPOINTMENT SERVICE
# ======================================================================
from typing import Dict, Any
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from dj_core_utils.db.mixins import UniversalState
from dj_appointments.infrastructure.models import (
    Appointment,
    AvailabilitySlot,
    SpecialAvailability
)
from dj_appointments.application.constants.messages.response_messages import ResponseMessages
from dj_appointments.application.constants.enums.appointment_status import AppointmentStatus


# Constants
DOCTOR_USER_TYPE = 'doctor'


class PublicAppointmentService:
    """Service for public appointment operations."""

    @staticmethod
    def validate_agenda_token(agenda_token: str) -> bool:
        """Validate if agenda token exists and belongs to an active doctor."""
        User = get_user_model()
        return User.objects.filter(
            agenda_token=agenda_token,
            user_type=DOCTOR_USER_TYPE,
            is_active=True
        ).exists()

    @staticmethod
    def get_doctor_by_agenda_token(agenda_token: str):
        """Get doctor by agenda token."""
        User = get_user_model()
        try:
            return User.objects.get(
                agenda_token=agenda_token,
                user_type=DOCTOR_USER_TYPE,
                is_active=True,
                universal_state=UniversalState.ACTIVE
            )
        except User.DoesNotExist:
            raise ValidationError(ResponseMessages.PublicAppointment.INVALID_AGENDA_TOKEN)

    @staticmethod
    def get_doctor_availability(agenda_token: str) -> Dict[str, Any]:
        """Get doctor's availability information."""
        doctor = PublicAppointmentService.get_doctor_by_agenda_token(agenda_token)

        # Get availability slots
        availability_slots = AvailabilitySlot.objects.filter(
            provider=doctor,
            universal_state=UniversalState.ACTIVE
        )

        # Get special availability
        special_availability = SpecialAvailability.objects.filter(
            provider=doctor,
            universal_state=UniversalState.ACTIVE
        )

        return {
            'availability_slots': availability_slots,
            'special_availability': special_availability
        }

    @staticmethod
    def create_anonymous_appointment(agenda_token: str, appointment_data: Dict[str, Any]):
        """Create anonymous appointment using agenda token."""
        # Get provider from agenda token
        doctor = PublicAppointmentService.get_doctor_by_agenda_token(agenda_token)

        # Create appointment with provider and default status
        appointment = Appointment.objects.create(
            provider=doctor,
            client=None,  # Anonymous appointment
            status=AppointmentStatus.PENDING,
            **appointment_data
        )

        return appointment

    @staticmethod
    def get_anonymous_appointment_status(appointment_id: int):
        """Get status of an anonymous appointment."""
        try:
            return Appointment.objects.get(
                id=appointment_id,
                client=None  # Only anonymous appointments
            )
        except Appointment.DoesNotExist:
            raise ValidationError(ResponseMessages.PublicAppointment.APPOINTMENT_NOT_FOUND)
