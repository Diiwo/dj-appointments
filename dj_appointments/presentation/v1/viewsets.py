# ======================================================================
# VIEWSETS (UNIFIED)
# ======================================================================
"""
ViewSets - Unified Interface

This module provides a unified interface to all viewsets
while maintaining backward compatibility with existing code.
"""

from .viewsets.availability_viewsets import (
    AvailabilitySlotViewSet,
    SpecialAvailabilityViewSet,
)

from .viewsets.appointment_viewsets import (
    AppointmentViewSet,
)

from .viewsets.dynamic_form_viewsets import (
    DynamicFormViewSet,
    FormFieldViewSet,
    AppointmentTypeFormConfigViewSet,
)

from .viewsets.dynamic_form_response_viewsets import (
    FormResponseViewSet,
)

# Maintain backward compatibility
__all__ = [
    # Availability ViewSets
    'AvailabilitySlotViewSet',
    'SpecialAvailabilityViewSet',

    # Appointment ViewSets
    'AppointmentViewSet',

    # Dynamic Form ViewSets
    'DynamicFormViewSet',
    'FormFieldViewSet',
    'AppointmentTypeFormConfigViewSet',

    # Form Response ViewSets
    'FormResponseViewSet',
]
