from django.urls import include, path
from rest_framework.routers import DefaultRouter

from dj_appointments.presentation.v1.viewsets import (
    AvailabilitySlotViewSet,
    SpecialAvailabilityViewSet,
    AppointmentViewSet,
    DynamicFormViewSet,
    FormFieldViewSet,
    FormResponseViewSet,
    AppointmentTypeFormConfigViewSet,
)
from dj_appointments.presentation.v1.public_viewsets import (
    PublicAppointmentViewSet,
)

# Authenticated endpoints router
router = DefaultRouter()
router.register(r'availability-slots', AvailabilitySlotViewSet)
router.register(r'special-availability', SpecialAvailabilityViewSet)
router.register(r'appointments', AppointmentViewSet)
router.register(r'dynamic-forms', DynamicFormViewSet)
router.register(r'form-fields', FormFieldViewSet)
router.register(r'form-responses', FormResponseViewSet)
router.register(
    r'appointment-type-forms',
    AppointmentTypeFormConfigViewSet,
    basename='appointment-type-forms'
)

# Public endpoints router (no authentication required)
public_router = DefaultRouter()
public_router.register(r'appointments', PublicAppointmentViewSet, basename='public-appointments')

urlpatterns = [
    path('api/v1/', include(router.urls)),
    path('api/v1/public/', include(public_router.urls)),
]
