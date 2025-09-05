from enum import IntEnum
from django.utils.translation import gettext_lazy as _


class Weekday(IntEnum):
    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6

    @classmethod
    def choices(cls):
        return [(day.value, day.get_display_name()) for day in cls]

    def get_display_name(self):
        return {
            Weekday.MONDAY: _('Lunes'),
            Weekday.TUESDAY: _('Martes'),
            Weekday.WEDNESDAY: _('Miércoles'),
            Weekday.THURSDAY: _('Jueves'),
            Weekday.FRIDAY: _('Viernes'),
            Weekday.SATURDAY: _('Sábado'),
            Weekday.SUNDAY: _('Domingo'),
        }.get(self, self.name.title())
