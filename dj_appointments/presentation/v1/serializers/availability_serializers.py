# ======================================================================
# AVAILABILITY SERIALIZERS
# ======================================================================
"""
Serializers for availability slots and special availability.
"""
from rest_framework import serializers

from dj_appointments.infrastructure.models import (
    AvailabilitySlot,
    SpecialAvailability,
)


class AvailabilitySlotSerializer(serializers.ModelSerializer):
    weekday_display = serializers.CharField(source='get_weekday_display', read_only=True)
    universal_state_display = serializers.CharField(
        source='get_universal_state_display',
        read_only=True
    )

    class Meta:
        model = AvailabilitySlot
        fields = [
            'id', 'user', 'weekday', 'weekday_display',
            'start_time', 'end_time',
            'universal_state', 'universal_state_display',
            'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
        ]


class SpecialAvailabilitySerializer(serializers.ModelSerializer):
    universal_state_display = serializers.CharField(
        source='get_universal_state_display',
        read_only=True
    )

    class Meta:
        model = SpecialAvailability
        fields = [
            'id', 'user', 'date', 'start_time', 'end_time',
            'is_available',
            'universal_state', 'universal_state_display',
            'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
