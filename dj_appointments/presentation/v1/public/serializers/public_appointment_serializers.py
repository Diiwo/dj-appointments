# ======================================================================
# PUBLIC APPOINTMENT SERIALIZERS
# ======================================================================
"""
Serializers for public appointment management (anonymous appointments).
"""
from rest_framework import serializers

from dj_appointments.infrastructure.models import Appointment
from dj_appointments.application.constants.messages.validation_messages import ValidationMessages
from dj_appointments.application.constants.messages.response_messages import ResponseMessages
from dj_appointments.application.logic.public_appointment_service import PublicAppointmentService


class PublicAppointmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating anonymous appointments via agenda token."""
    agenda_token = serializers.UUIDField(write_only=True)
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    appointment_type_name = serializers.CharField(source='appointment_type.name', read_only=True)
    procedure_name = serializers.CharField(source='procedure.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'id', 'agenda_token', 'provider_name',
            'anonymous_name', 'anonymous_email', 'anonymous_phone',
            'start_datetime', 'end_datetime', 'notes',
            'appointment_type', 'appointment_type_name',
            'procedure', 'procedure_name',
            'status', 'status_display',
            'created_at'
        ]
        read_only_fields = ['id', 'status', 'created_at']

    def validate_agenda_token(self, value):
        """Validate that agenda token exists and belongs to an active doctor."""
        if not PublicAppointmentService.validate_agenda_token(value):
            raise serializers.ValidationError(
                ResponseMessages.PublicAppointment.INVALID_AGENDA_TOKEN
            )
        return value

    def validate(self, attrs):
        """Custom validation for anonymous appointment data."""
        # Validate required anonymous fields
        if not attrs.get('anonymous_name'):
            raise serializers.ValidationError({
                'anonymous_name': ValidationMessages.Appointment.MUST_PROVIDE_CLIENT_OR_ANONYMOUS
            })

        if not attrs.get('anonymous_phone'):
            raise serializers.ValidationError({
                'anonymous_phone': ValidationMessages.Appointment.MUST_PROVIDE_CLIENT_OR_ANONYMOUS
            })

        # Validate appointment times
        start_datetime = attrs.get('start_datetime')
        end_datetime = attrs.get('end_datetime')

        if end_datetime and start_datetime and end_datetime <= start_datetime:
            raise serializers.ValidationError({
                'end_datetime': ValidationMessages.Appointment.END_DATETIME_MUST_BE_AFTER_START
            })

        return attrs


class PublicAppointmentStatusSerializer(serializers.ModelSerializer):
    """Serializer for checking anonymous appointment status."""
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    appointment_type_name = serializers.CharField(source='appointment_type.name', read_only=True)
    procedure_name = serializers.CharField(source='procedure.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'id', 'provider_name',
            'start_datetime', 'end_datetime',
            'appointment_type_name', 'procedure_name',
            'status', 'status_display',
            'notes', 'created_at'
        ]
        read_only_fields = ['__all__']
