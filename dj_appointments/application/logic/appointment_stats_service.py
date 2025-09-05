# ======================================================================
# APPOINTMENT STATISTICS SERVICE
# ======================================================================
from typing import Dict, Any
from datetime import date, timedelta
from django.db.models import Count, QuerySet

from dj_appointments.application.constants.enums.appointment_status import (
    AppointmentStatus
)


class AppointmentStatsService:
    """Service for handling appointment statistics logic."""

    @staticmethod
    def get_user_appointment_stats(queryset: QuerySet) -> Dict[str, Any]:
        """
        Calculate appointment statistics for a given queryset.

        Args:
            queryset: Filtered queryset of appointments

        Returns:
            Dictionary with appointment statistics
        """
        # Calculate date ranges
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        month_start = today.replace(day=1)

        # Basic statistics
        stats = {
            'total_appointments': queryset.count(),
            'today_appointments': queryset.filter(
                start_datetime__date=today
            ).count(),
            'this_week_appointments': queryset.filter(
                start_datetime__date__gte=week_start
            ).count(),
            'this_month_appointments': queryset.filter(
                start_datetime__date__gte=month_start
            ).count(),
        }

        # Status breakdown
        status_counts = queryset.values('status').annotate(
            count=Count('id')
        )

        for status_info in status_counts:
            status_name = status_info['status']
            stats[status_name] = status_info['count']

        # Ensure all status fields exist with default 0
        for status_enum in AppointmentStatus:
            if status_enum.value not in stats:
                stats[status_enum.value] = 0

        return stats
