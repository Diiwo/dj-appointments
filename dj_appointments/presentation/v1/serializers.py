# ======================================================================
# SERIALIZERS (UNIFIED)
# ======================================================================
"""
Serializers - Unified Interface

This module provides a unified interface to all serializers
while maintaining backward compatibility with existing code.
"""

from .serializers.availability_serializers import (
    AvailabilitySlotSerializer,
    SpecialAvailabilitySerializer,
)

from .serializers.appointment_serializers import (
    AppointmentListSerializer,
    AppointmentDetailSerializer,
    AppointmentWithFormsSerializer,
)

from .serializers.dynamic_form_serializers import (
    FormFieldSerializer,
    DynamicFormSerializer,
    FormResponseCreateSerializer,
    FormResponseSerializer,
)

# Maintain backward compatibility
__all__ = [
    # Availability Serializers
    'AvailabilitySlotSerializer',
    'SpecialAvailabilitySerializer',

    # Appointment Serializers
    'AppointmentListSerializer',
    'AppointmentDetailSerializer',
    'AppointmentWithFormsSerializer',

    # Dynamic Form Serializers
    'FormFieldSerializer',
    'DynamicFormSerializer',
    'FormResponseCreateSerializer',
    'FormResponseSerializer',
]
