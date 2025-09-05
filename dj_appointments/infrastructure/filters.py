# ======================================================================
# APPOINTMENT FILTERS
# ======================================================================
"""
Django filters for appointment models.
"""
import django_filters

from dj_appointments.infrastructure.models import Appointment


class AppointmentFilter(django_filters.FilterSet):
    """Custom filter for appointments with date range and multiple status support."""
    # Date filters
    date_from = django_filters.DateFilter(field_name='start_datetime__date', lookup_expr='gte')
    date_to = django_filters.DateFilter(field_name='start_datetime__date', lookup_expr='lte')
    start_date = django_filters.DateFilter(field_name='start_datetime__date', lookup_expr='gte')
    end_date = django_filters.DateFilter(field_name='start_datetime__date', lookup_expr='lte')

    # Status filters - support comma-separated values
    status = django_filters.CharFilter(method='filter_status')

    class Meta:
        model = Appointment
        fields = ['provider', 'client', 'appointment_type']

    def filter_status(self, queryset, name, value):
        """Handle comma-separated status values."""
        if not value:
            return queryset

        # Split comma-separated values and filter
        status_values = [s.strip() for s in value.split(',')]
        return queryset.filter(status__in=status_values)
