# ======================================================================
# AVAILABILITY VIEWSETS
# ======================================================================
"""
ViewSets for managing availability slots and special availability.
"""
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from dj_core_utils.presentation.mixins import (
    ActionSerializerMixin,
    UniversalStateQuerysetMixin,
)

from dj_appointments.infrastructure.models import (
    AvailabilitySlot,
    SpecialAvailability,
)

from dj_appointments.presentation.v1.serializers import (
    AvailabilitySlotSerializer,
    SpecialAvailabilitySerializer,
)


class AvailabilitySlotViewSet(
    ActionSerializerMixin,
    UniversalStateQuerysetMixin,
    viewsets.ModelViewSet
):
    """ViewSet for managing availability slots."""
    queryset = AvailabilitySlot.objects.all()
    serializer_class = AvailabilitySlotSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'weekday']
    ordering_fields = ['weekday', 'start_time']
    ordering = ['weekday', 'start_time']

    def get_queryset(self):
        queryset = super().get_queryset()
        # Users can only see their own availability slots
        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)
        return queryset

    def perform_create(self, serializer):
        # Auto-assign the current user
        serializer.save(user=self.request.user)


class SpecialAvailabilityViewSet(
    ActionSerializerMixin,
    UniversalStateQuerysetMixin,
    viewsets.ModelViewSet
):
    """ViewSet for managing special availability."""
    queryset = SpecialAvailability.objects.all()
    serializer_class = SpecialAvailabilitySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'date', 'is_available']
    ordering_fields = ['date', 'start_time']
    ordering = ['date', 'start_time']

    def get_queryset(self):
        queryset = super().get_queryset()
        # Users can only see their own special availability
        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)
        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
