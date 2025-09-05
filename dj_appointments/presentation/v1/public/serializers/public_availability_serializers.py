# ======================================================================
# PUBLIC AVAILABILITY SERIALIZERS
# ======================================================================
"""
Serializers for public availability slots and special availability.
"""
from rest_framework import serializers

from dj_appointments.infrastructure.models import (
    AvailabilitySlot,
    SpecialAvailability
)


class PublicAvailabilitySlotSerializer(serializers.ModelSerializer):
    """Serializer for public availability slot information."""

    weekday_display = serializers.CharField(source='get_weekday_display', read_only=True)

    class Meta:
        model = AvailabilitySlot
        fields = [
            'id', 'weekday', 'weekday_display',
            'start_time', 'end_time'
        ]


class PublicSpecialAvailabilitySerializer(serializers.ModelSerializer):
    """Serializer for public special availability information."""

    class Meta:
        model = SpecialAvailability
        fields = [
            'id', 'date', 'start_time', 'end_time', 'is_available'
        ]
