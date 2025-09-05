# ======================================================================
# PUBLIC SERIALIZERS (UNIFIED)
# ======================================================================
"""
Public Serializers - Unified Interface

This module provides a unified interface to all public serializers
while maintaining backward compatibility with existing code.
"""

from .public.serializers.public_appointment_serializers import (
    PublicAppointmentCreateSerializer,
    PublicAppointmentStatusSerializer,
)

from .public.serializers.public_availability_serializers import (
    PublicAvailabilitySlotSerializer,
    PublicSpecialAvailabilitySerializer,
)

# Maintain backward compatibility
__all__ = [
    # Public Appointment Serializers
    'PublicAppointmentCreateSerializer',
    'PublicAppointmentStatusSerializer',

    # Public Availability Serializers
    'PublicAvailabilitySlotSerializer',
    'PublicSpecialAvailabilitySerializer',
]
