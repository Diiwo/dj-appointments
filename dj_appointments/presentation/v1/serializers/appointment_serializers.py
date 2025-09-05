# ======================================================================
# APPOINTMENT SERIALIZERS
# ======================================================================
"""
Serializers for appointments and appointment-related operations.
"""
from rest_framework import serializers

from dj_appointments.infrastructure.models import Appointment


class AppointmentListSerializer(serializers.ModelSerializer):
    """Simplified serializer for listing appointments."""
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    universal_state_display = serializers.CharField(
        source='get_universal_state_display',
        read_only=True
    )

    class Meta:
        model = Appointment
        fields = [
            'id', 'provider', 'provider_name', 'client', 'client_name',
            'anonymous_name', 'anonymous_email', 'anonymous_phone',
            'start_datetime', 'end_datetime', 'status', 'status_display',
            'appointment_type', 'procedure',
            'universal_state', 'universal_state_display',
            'created_at', 'updated_at'
        ]


class AppointmentDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for appointment CRUD operations."""
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    universal_state_display = serializers.CharField(
        source='get_universal_state_display',
        read_only=True
    )
    appointment_type_name = serializers.CharField(
        source='appointment_type.name', read_only=True
    )
    procedure_name = serializers.CharField(source='procedure.name', read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'id', 'provider', 'provider_name', 'client', 'client_name',
            'anonymous_name', 'anonymous_email', 'anonymous_phone',
            'start_datetime', 'end_datetime', 'notes', 'status', 'status_display',
            'appointment_type', 'appointment_type_name',
            'procedure', 'procedure_name',
            'universal_state', 'universal_state_display',
            'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
        ]


class AppointmentWithFormsSerializer(serializers.ModelSerializer):
    """Appointment with associated dynamic forms."""
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    universal_state_display = serializers.CharField(
        source='get_universal_state_display',
        read_only=True
    )
    appointment_type_name = serializers.CharField(
        source='appointment_type.name', read_only=True
    )
    procedure_name = serializers.CharField(source='procedure.name', read_only=True)
    completed_forms = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = [
            'id', 'provider', 'provider_name', 'client', 'client_name',
            'anonymous_name', 'anonymous_email', 'anonymous_phone',
            'start_datetime', 'end_datetime', 'notes', 'status', 'status_display',
            'appointment_type', 'appointment_type_name',
            'procedure', 'procedure_name',
            'completed_forms',
            'universal_state', 'universal_state_display',
            'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
        ]

    def get_completed_forms(self, obj):
        """Get completed form responses for this appointment."""
        from dj_appointments.application.logic.dynamic_form_service import DynamicFormService
        return DynamicFormService.get_appointment_completed_forms(obj)
