# ======================================================================
# PUBLIC VIEWSETS MODULE
# ======================================================================
"""
Public ViewSets Module

This module contains all public viewsets for anonymous/public access:
- Public appointment viewsets
- Public doctor viewsets
"""

from .public_appointment_viewsets import (
    PublicAppointmentViewSet,
)

# PublicDoctorViewSet eliminated - use dj_users endpoints for doctor info

__all__ = [
    # Public Appointment ViewSets
    'PublicAppointmentViewSet',
]