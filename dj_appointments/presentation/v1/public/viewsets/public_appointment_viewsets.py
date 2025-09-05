# ======================================================================
# PUBLIC APPOINTMENT VIEWSETS
# ======================================================================
"""
ViewSets for public appointment management (anonymous appointments).
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.core.exceptions import ValidationError

from dj_appointments.application.logic.public_appointment_service import PublicAppointmentService
from dj_appointments.presentation.v1.public.serializers import (
    PublicAppointmentCreateSerializer,
    PublicAppointmentStatusSerializer,
)


class PublicAppointmentViewSet(viewsets.GenericViewSet):
    """
    Public viewset for anonymous appointment management.
    No authentication required.
    """
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.action == 'create':
            return PublicAppointmentCreateSerializer
        elif self.action == 'status':
            return PublicAppointmentStatusSerializer
        return PublicAppointmentCreateSerializer

    def create(self, request):
        """Create an anonymous appointment using agenda token."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Extract agenda token and appointment data
        validated_data = serializer.validated_data
        agenda_token = validated_data.pop('agenda_token')

        try:
            # Use service to create appointment with business logic
            appointment = PublicAppointmentService.create_anonymous_appointment(
                agenda_token, validated_data
            )

            # Return created appointment data
            response_serializer = PublicAppointmentStatusSerializer(appointment)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)

        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['get'], url_path='status/(?P<appointment_id>[0-9]+)')
    def status(self, request, appointment_id=None):
        """Get status of an anonymous appointment."""
        try:
            appointment = PublicAppointmentService.get_anonymous_appointment_status(
                int(appointment_id)
            )
            serializer = self.get_serializer(appointment)
            return Response(serializer.data)
        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
