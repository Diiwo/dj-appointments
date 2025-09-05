from django.db import models
from django.utils import timezone
from django.db.models import Q

from dj_appointments.application.constants.enums.appointment_status import AppointmentStatus


class AvailabilitySlotManager(models.Manager):
    """Manager for AvailabilitySlot model."""

    def for_user(self, user):
        """Get availability slots for a specific user."""
        return self.filter(user=user)

    def for_weekday(self, weekday):
        """Get availability slots for a specific weekday."""
        return self.filter(weekday=weekday)


class AppointmentManager(models.Manager):
    """Manager for Appointment model."""

    def for_provider(self, user):
        """Get appointments for a specific provider."""
        return self.filter(provider=user)

    def for_client(self, user):
        """Get appointments for a specific client."""
        return self.filter(client=user)

    def upcoming(self):
        """Get upcoming appointments."""
        return self.filter(start_datetime__gte=timezone.now())

    def past(self):
        """Get past appointments."""
        return self.filter(start_datetime__lt=timezone.now())

    def by_status(self, status):
        """Get appointments by status."""
        return self.filter(status=status)

    def pending(self):
        """Get pending appointments."""
        return self.filter(status=AppointmentStatus.PENDING)

    def confirmed(self):
        """Get confirmed appointments."""
        return self.filter(status=AppointmentStatus.CONFIRMED)

    def for_date_range(self, start_date, end_date):
        """Get appointments within a date range."""
        return self.filter(
            start_datetime__date__gte=start_date,
            start_datetime__date__lte=end_date
        )

    def conflicting_with(self, provider, start_datetime, end_datetime, exclude_id=None):
        """Check for conflicting appointments."""
        queryset = self.filter(
            provider=provider,
            status__in=[AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED]
        ).filter(
            Q(start_datetime__lt=end_datetime) &
            Q(end_datetime__gt=start_datetime)
        )

        if exclude_id:
            queryset = queryset.exclude(id=exclude_id)

        return queryset


class DynamicFormManager(models.Manager):
    """Manager for DynamicForm model with hybrid form support."""

    def global_forms(self):
        """Get all global forms available to everyone."""
        return self.filter(form_type='global', is_active=True)

    def private_forms(self, user):
        """Get private forms created by a specific user."""
        return self.filter(form_type='private', created_by=user, is_active=True)

    def available_for_user(self, user):
        """Get all forms available for a specific user (global + their private forms)."""
        return self.filter(
            Q(form_type='global') | Q(form_type='private', created_by=user),
            is_active=True
        )

    def for_appointment_type(self, appointment_type_id):
        """Get forms for a specific appointment type (global only)."""
        return self.filter(
            appointment_type_id=appointment_type_id,
            form_type='global',
            is_active=True
        )

    def for_appointment_type_and_user(self, appointment_type_id, user):
        """Get forms for appointment type available to specific user (global + private)."""
        return self.filter(
            appointment_type_id=appointment_type_id,
            is_active=True
        ).filter(
            Q(form_type='global') | Q(form_type='private', created_by=user)
        )

    def cloneable_forms(self, user):
        """Get forms that a user can clone (global forms not already cloned by this user)."""
        # Get global forms that this user hasn't cloned yet
        cloned_form_ids = self.filter(
            created_by=user,
            cloned_from__isnull=False
        ).values_list('cloned_from_id', flat=True)

        return self.filter(
            form_type='global',
            is_active=True
        ).exclude(id__in=cloned_form_ids)
