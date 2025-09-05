# ======================================================================
# SERIALIZERS MODULE
# ======================================================================
"""
Serializers Module

This module contains all serializers for the appointments application:
- Availability serializers
- Appointment serializers
- Dynamic form serializers
"""

from .availability_serializers import (
    AvailabilitySlotSerializer,
    SpecialAvailabilitySerializer,
)

from .appointment_serializers import (
    AppointmentListSerializer,
    AppointmentDetailSerializer,
    AppointmentWithFormsSerializer,
)

from .dynamic_form_serializers import (
    FormFieldSerializer,
    DynamicFormSerializer,
    FormResponseCreateSerializer,
    FormResponseSerializer,
)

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