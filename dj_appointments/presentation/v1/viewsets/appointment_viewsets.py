# ======================================================================
# APPOINTMENT VIEWSETS
# ======================================================================
"""
ViewSets for managing appointments.
"""
from rest_framework import viewsets
from rest_framework import status as http_status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from dj_core_utils.presentation.mixins import (
    ActionSerializerMixin,
    UniversalStateQuerysetMixin,
)

from dj_appointments.infrastructure.models import Appointment
from dj_appointments.infrastructure.filters import AppointmentFilter

from dj_appointments.presentation.v1.serializers import (
    AppointmentListSerializer,
    AppointmentDetailSerializer,
    AppointmentWithFormsSerializer,
)

from dj_appointments.application.logic.appointment_authorization_service import (
    AppointmentAuthorizationService
)
from dj_appointments.application.logic.appointment_stats_service import (
    AppointmentStatsService
)


class AppointmentViewSet(
    ActionSerializerMixin,
    UniversalStateQuerysetMixin,
    viewsets.ModelViewSet
):
    """ViewSet for managing appointments."""
    queryset = Appointment.objects.all()
    serializer_class = AppointmentListSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_class = AppointmentFilter
    ordering_fields = ['start_datetime', 'end_datetime', 'created_at']
    ordering = ['-start_datetime']
    search_fields = [
        'provider__user__first_name',
        'provider__user__last_name',
        'client__user__first_name',
        'client__user__last_name'
    ]

    action_serializers = {
        'list': AppointmentListSerializer,
        'retrieve': AppointmentDetailSerializer,
        'create': AppointmentDetailSerializer,
        'update': AppointmentDetailSerializer,
        'partial_update': AppointmentDetailSerializer,
        'with_forms': AppointmentWithFormsSerializer,
    }

    def get_queryset(self):
        queryset = super().get_queryset()
        return AppointmentAuthorizationService.filter_appointments_by_user(
            queryset, self.request.user
        )

    @action(detail=True, methods=['get'])
    def with_forms(self, request, pk=None):
        """Get appointment with dynamic forms configuration."""
        appointment = self.get_object()
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='stats', url_name='appointment_stats')
    def appointment_stats(self, request):
        """Get appointment statistics for authenticated user."""
        accessible_appointments = self.get_queryset()
        stats = AppointmentStatsService.get_user_appointment_stats(accessible_appointments)
        return Response(stats, status=http_status.HTTP_200_OK)
