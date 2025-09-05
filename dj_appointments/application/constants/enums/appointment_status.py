from enum import Enum


class AppointmentStatus(Enum):
    PENDING = 'PENDING'
    CONFIRMED = 'CONFIRMED'
    CANCELED = 'CANCELED'
    COMPLETED = 'COMPLETED'
    IN_PROGRESS = 'IN_PROGRESS'
    SCHEDULED = 'SCHEDULED'
    NO_SHOW = 'NO_SHOW'

    @property
    def label(self):
        if self == AppointmentStatus.SCHEDULED:
            return 'Agendada'
        if self == AppointmentStatus.PENDING:
            return 'Pendiente'
        elif self == AppointmentStatus.CONFIRMED:
            return 'Confirmada'
        elif self == AppointmentStatus.IN_PROGRESS:
            return 'Progreso'
        elif self == AppointmentStatus.CANCELED:
            return 'Cancelada'
        elif self == AppointmentStatus.COMPLETED:
            return 'Completada'
        elif self == AppointmentStatus.NO_SHOW:
            return 'No presentada'
        return self.name.replace('_', ' ').title()

    @classmethod
    def choices(cls):
        return [(member.value, member.label) for member in cls]

    def __str__(self):
        return self.value

    def __repr__(self):
        return f"<AppointmentStatus.{self.name}: '{self.value}'>"
