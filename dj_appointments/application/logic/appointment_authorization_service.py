# ======================================================================
# APPOINTMENT AUTHORIZATION SERVICE
# ======================================================================
from typing import Any
from django.db.models import QuerySet
from django.db import models

from dj_appointments.infrastructure.models import Appointment


class AppointmentAuthorizationService:
    """Service for handling appointment authorization logic."""

    @staticmethod
    def filter_appointments_by_user(queryset: QuerySet, user: Any) -> QuerySet:
        """Filter appointments based on user permissions."""
        if user.is_staff:
            return queryset

        # Users can see appointments where they are either provider or client
        return queryset.filter(
            models.Q(provider=user) | models.Q(client=user)
        )

    @staticmethod
    def filter_dynamic_forms_by_user(queryset: QuerySet, user: Any) -> QuerySet:
        """Filter dynamic forms based on user permissions."""
        if user.is_staff:
            return queryset

        # Users can see global forms OR forms they created
        return queryset.filter(
            models.Q(created_by=None) | models.Q(created_by=user)
        )

    @staticmethod
    def filter_form_responses_by_user(queryset: QuerySet, user: Any) -> QuerySet:
        """Filter form responses based on user permissions."""
        if user.is_staff:
            return queryset

        # Users can see form responses for appointments they are involved in
        return queryset.filter(
            models.Q(appointment__provider=user) | models.Q(appointment__client=user)
        )

    @staticmethod
    def validate_form_creation_permission(form_type: str, user: Any) -> bool:
        """Validate if user can create forms of given type."""
        if form_type == 'global':
            return user.is_staff
        return True  # Users can create private forms

    @staticmethod
    def can_access_appointment(appointment: Appointment, user: Any) -> bool:
        """Check if user can access specific appointment."""
        if user.is_staff:
            return True
        return appointment.provider == user or appointment.client == user
