# ======================================================================
# PUBLIC VIEWSETS (UNIFIED)
# ======================================================================
"""
Public ViewSets - Unified Interface

This module provides a unified interface to all public viewsets
while maintaining backward compatibility with existing code.
"""

from .public.viewsets.public_appointment_viewsets import (
    PublicAppointmentViewSet,
)

# PublicDoctorViewSet eliminated - use dj_users endpoints for doctor info

# Maintain backward compatibility
__all__ = [
    # Public Appointment ViewSets
    'PublicAppointmentViewSet',
]
