from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email as django_validate_email
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from dj_core_utils.db.models import CoreBaseModel

from dj_appointments.application.constants.enums.weekday import Weekday
from dj_appointments.application.constants.enums.appointment_status import (
    AppointmentStatus
)
from dj_appointments.application.constants.messages.validation_messages import (
    ValidationMessages
)
from .managers import (
    AvailabilitySlotManager,
    AppointmentManager,
    DynamicFormManager,
)


class AvailabilitySlot(CoreBaseModel):
    """
    Represents a day availability slot for a user.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name=_('Usuario'),
        related_name='availability_slots'
    )
    weekday = models.IntegerField(
        choices=Weekday.choices(),
        help_text=_('Día de la semana (0=Lunes, 6=Domingo).')
    )
    start_time = models.TimeField(
        help_text=_('Hora de inicio del slot de disponibilidad.')
    )
    end_time = models.TimeField(
        help_text=_('Hora de fin del slot de disponibilidad.')
    )

    objects = AvailabilitySlotManager()

    class Meta:
        unique_together = ('user', 'weekday', 'start_time', 'end_time')
        verbose_name = _('Slot de Disponibilidad')
        verbose_name_plural = _('Slots de Disponibilidad')
        ordering = ['user', 'weekday', 'start_time']

    def __str__(self):
        return _(
            '%(username)s: Disponibilidad el día %(day)s de %(start)s a %(end)s'
        ) % {
            'username': self.user.username,
            'day': Weekday(self.weekday).get_display_name(),
            'start': self.start_time.strftime('%H:%M'),
            'end': self.end_time.strftime('%H:%M'),
        }

    def clean(self):
        super().clean()
        if self.start_time and self.end_time:
            if self.start_time >= self.end_time:
                error_message = (
                    ValidationMessages.Common.END_TIME_SHOULD_BE_GREATER_THAN_START
                )
                raise ValidationError(
                    {
                        'end_time': error_message
                    }
                )


class SpecialAvailability(CoreBaseModel):
    """
    Represents a specific, one-time availability or unavailability slot for a user.
    This overrides the regular weekly availability.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='special_availabilities',
        verbose_name=_('Usuario'),
        help_text=_('Usuario al que aplica esta disponibilidad especial.')
    )
    date = models.DateField(
        verbose_name=_('Fecha'),
        help_text=_('Fecha específica para esta disponibilidad/indisponibilidad.')
    )
    start_time = models.TimeField(
        verbose_name=_('Hora de Inicio'),
        help_text=_('Hora en que comienza el slot especial.')
    )
    end_time = models.TimeField(
        verbose_name=_('Hora de Fin'),
        help_text=_('Hora en que termina el slot especial.')
    )
    is_available = models.BooleanField(
        default=True,
        verbose_name=_('Disponible'),
        help_text=_(
            'Indica si el usuario está disponible (True) o no (False) '
            'en este slot especial.'
        )
    )

    objects = models.Manager()  # Default manager for SpecialAvailability

    class Meta:
        unique_together = ('user', 'date', 'start_time', 'end_time')
        verbose_name = _('Disponibilidad Especial')
        verbose_name_plural = _('Disponibilidades Especiales')
        ordering = ['user', 'date', 'start_time']

    def __str__(self):
        status_text = _('disponible') if self.is_available else _('NO disponible')
        return _('%(username)s: %(status)s el %(date)s de %(start_time)s a %(end_time)s') % {
            'username': self.user.username,
            'status': status_text,
            'date': self.date.strftime('%Y-%m-%d'),
            'start_time': self.start_time.strftime('%H:%M'),
            'end_time': self.end_time.strftime('%H:%M')
        }

    def clean(self):
        super().clean()
        if self.start_time and self.end_time:
            if self.start_time >= self.end_time:
                raise ValidationError(
                    {
                        'end_time': ValidationMessages.Common.END_TIME_SHOULD_BE_GREATER_THAN_START
                    }
                )


class Appointment(CoreBaseModel):
    """
    Represents a scheduled appointment between a provider and a client
    (authenticated or anonymous).
    """
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='appointments_received',
        verbose_name=_('Proveedor'),
        help_text=_('Usuario que proporciona el servicio (ej. Doctor, Enfermera).')
    )

    appointment_type = models.ForeignKey(
        'dj_catalogs.AppointmentType',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name=_('Tipo de Cita'),
        help_text=_('Tipo de cita a realizar.')
    )

    procedure = models.ForeignKey(
        'dj_catalogs.Procedure',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name=_('Procedimiento'),
        help_text=_('Procedimiento médico a realizar (opcional).')
    )

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='appointments_made',
        null=True,
        blank=True,
        verbose_name=_('Cliente Autenticado'),
        help_text=_('Cliente autenticado que ha reservado la cita (opcional).')
    )

    # Datos del cliente anónimo
    anonymous_name = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('Nombre Anónimo'),
        help_text=_('Nombre del cliente si no está autenticado.')
    )
    anonymous_email = models.EmailField(
        blank=True,
        verbose_name=_('Email Anónimo'),
        help_text=_('Email del cliente si no está autenticado.')
    )
    anonymous_phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name=_('Teléfono Anónimo'),
        help_text=_('Número de teléfono del cliente si no está autenticado.')
    )

    start_datetime = models.DateTimeField(
        verbose_name=_('Fecha y Hora de Inicio'),
        help_text=_('Fecha y hora en que comienza la cita.')
    )
    end_datetime = models.DateTimeField(
        verbose_name=_('Fecha y Hora de Fin'),
        help_text=_('Fecha y hora en que termina la cita.')
    )
    notes = models.TextField(
        blank=True,
        verbose_name=_('Notas'),
        help_text=_('Notas adicionales sobre la cita.')
    )

    status = models.CharField(
        max_length=15,
        choices=AppointmentStatus.choices,
        default=AppointmentStatus.PENDING,
        verbose_name=_('Estado de la Cita'),
        help_text=_('Estado actual de la cita (ej. Pendiente, Confirmada).')
    )

    objects = AppointmentManager()

    class Meta:
        unique_together = ('provider', 'start_datetime', 'end_datetime')
        verbose_name = _('Cita')
        verbose_name_plural = _('Citas')
        ordering = ['-start_datetime']
        app_label = 'dj_appointments'

    def __str__(self):
        client_identifier = ''

        if self.client:
            client_identifier = self.client.username
        else:
            anonymous_parts = []
            if self.anonymous_name:
                anonymous_parts.append(self.anonymous_name)
            if self.anonymous_phone:
                anonymous_parts.append(f'({self.anonymous_phone})')
            if self.anonymous_email:
                anonymous_parts.append(f'<{self.anonymous_email}>')

            if anonymous_parts:
                client_identifier = ' '.join(anonymous_parts)
            else:
                client_identifier = _('Cliente Anónimo (sin info)')

        format_msg = (
            'Cita con %(provider)s para %(client_id)s '
            'el %(start_date)s de %(start_time)s a %(end_time)s'
        )
        return _(format_msg) % {
            'provider': self.provider.username,
            'client_id': client_identifier,
            'start_date': self.start_datetime.strftime('%Y-%m-%d'),
            'start_time': self.start_datetime.strftime('%H:%M'),
            'end_time': self.end_datetime.strftime('%H:%M'),
        }

    def clean(self):
        super().clean()
        if self.start_datetime and self.end_datetime:
            if self.start_datetime >= self.end_datetime:
                raise ValidationError(
                    {
                        'end_datetime': (
                            ValidationMessages.Appointment.END_DATETIME_MUST_BE_AFTER_START
                        )
                    }
                )

        has_authenticated_client = bool(self.client)
        has_required_anonymous_info = (
            bool(self.anonymous_name) and
            bool(self.anonymous_phone)
        )

        if not has_authenticated_client and not has_required_anonymous_info:
            raise ValidationError(
                ValidationMessages.Appointment.MUST_PROVIDE_CLIENT_OR_ANONYMOUS
            )

        if has_authenticated_client and has_required_anonymous_info:
            raise ValidationError(
                ValidationMessages.Appointment.CANNOT_PROVIDE_BOTH_CLIENT_TYPES
            )

        if self.anonymous_email:
            try:
                django_validate_email(self.anonymous_email)
            except ValidationError:
                raise ValidationError(
                    {
                        'anonymous_email': ValidationMessages.Common.INVALID_EMAIL_FORMAT
                    }
                )

        # Validación: no programar citas en el pasado
        if self.start_datetime and self.start_datetime < timezone.now():
            raise ValidationError(
                {
                    'start_datetime': ValidationMessages.Common.CANNOT_SCHEDULE_IN_PAST
                }
            )


class DynamicForm(CoreBaseModel):
    """
    Represents a dynamic form template for appointment types.
    Supports both global (system-wide) and private (doctor-specific) forms.
    """
    FORM_TYPES = [
        ('global', _('Global del sistema')),
        ('private', _('Privado del doctor')),
    ]

    name = models.CharField(
        max_length=100,
        verbose_name=_('Nombre del formulario')
    )

    description = models.TextField(
        blank=True,
        verbose_name=_('Descripción')
    )

    appointment_type = models.ForeignKey(
        'dj_catalogs.AppointmentType',
        on_delete=models.CASCADE,
        related_name='dynamic_forms',
        verbose_name=_('Tipo de cita')
    )

    # Hybrid model fields
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='created_dynamic_forms',
        verbose_name=_('Creado por'),
        help_text=_('Si es null, es un formulario global del sistema')
    )

    form_type = models.CharField(
        max_length=10,
        choices=FORM_TYPES,
        default='global',
        verbose_name=_('Tipo de formulario'),
        help_text=_('Global: disponible para todos. Privado: solo para el doctor que lo creó')
    )

    # Optional: allow doctors to clone from global forms
    cloned_from = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Clonado de'),
        help_text=_('Formulario original del cual fue clonado este formulario')
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Activo')
    )

    order = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Orden')
    )

    objects = DynamicFormManager()

    class Meta:
        app_label = 'dj_appointments'
        verbose_name = _('Formulario dinámico')
        verbose_name_plural = _('Formularios dinámicos')
        ordering = ['appointment_type', 'order', 'name']

    def __str__(self):
        form_type_display = _('Global') if self.form_type == 'global' else _('Privado')
        base_str = _('%(name)s - %(appointment_type)s [%(form_type)s]') % {
            'name': self.name,
            'appointment_type': self.appointment_type.name,
            'form_type': form_type_display
        }

        if self.form_type == 'private' and self.created_by:
            base_str += f' - {self.created_by.username}'

        return base_str

    def clean(self):
        super().clean()
        # Validation: private forms must have a created_by user
        if self.form_type == 'private' and not self.created_by:
            raise ValidationError({
                'created_by': ValidationMessages.DynamicForm.PRIVATE_FORM_REQUIRES_CREATOR
            })

        # Validation: global forms should not have a created_by user
        if self.form_type == 'global' and self.created_by:
            raise ValidationError({
                'created_by': ValidationMessages.DynamicForm.GLOBAL_FORM_NO_CREATOR
            })


class FormField(CoreBaseModel):
    """
    Represents a field in a dynamic form.
    """

    FIELD_TYPES = [
        ('text', _('Texto')),
        ('textarea', _('Texto largo')),
        ('number', _('Número')),
        ('email', _('Email')),
        ('phone', _('Teléfono')),
        ('date', _('Fecha')),
        ('datetime', _('Fecha y hora')),
        ('select', _('Selección única')),
        ('multiselect', _('Selección múltiple')),
        ('radio', _('Radio button')),
        ('checkbox', _('Checkbox')),
        ('boolean', _('Sí/No')),
        ('file', _('Archivo')),
        ('scale', _('Escala (1-10)')),
    ]

    form = models.ForeignKey(
        DynamicForm,
        on_delete=models.CASCADE,
        related_name='fields',
        verbose_name=_('Formulario')
    )

    field_name = models.CharField(
        max_length=100,
        verbose_name=_('Nombre del campo')
    )

    field_type = models.CharField(
        max_length=20,
        choices=FIELD_TYPES,
        verbose_name=_('Tipo de campo')
    )

    label = models.CharField(
        max_length=200,
        verbose_name=_('Etiqueta')
    )

    help_text = models.TextField(
        blank=True,
        verbose_name=_('Texto de ayuda')
    )

    is_required = models.BooleanField(
        default=False,
        verbose_name=_('Obligatorio')
    )

    order = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Orden')
    )

    # Opciones para campos de selección (JSON)
    options = models.JSONField(
        null=True,
        blank=True,
        verbose_name=_('Opciones'),
        help_text=_(
            'Para campos select/radio: [{"value": "val", "label": "Label"}]'
        )
    )

    # Validaciones
    min_length = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name=_('Longitud mínima')
    )

    max_length = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name=_('Longitud máxima')
    )

    min_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_('Valor mínimo')
    )

    max_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_('Valor máximo')
    )

    regex_pattern = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('Patrón regex')
    )

    class Meta:
        app_label = 'dj_appointments'
        verbose_name = _('Campo de formulario')
        verbose_name_plural = _('Campos de formulario')
        ordering = ['form', 'order', 'field_name']
        unique_together = ['form', 'field_name']

    def __str__(self):
        return _('%(label)s (%(field_type)s)') % {
            'label': self.label,
            'field_type': self.get_field_type_display()
        }


class FormResponse(CoreBaseModel):
    """
    Stores responses to dynamic forms for appointments.
    """
    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name='form_responses',
        verbose_name=_('Cita')
    )

    form = models.ForeignKey(
        DynamicForm,
        on_delete=models.CASCADE,
        verbose_name=_('Formulario')
    )

    # Respuestas en formato JSON
    responses = models.JSONField(
        verbose_name=_('Respuestas'),
        help_text=_('Formato: {"field_name": "value", ...}')
    )

    completed_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Completado en')
    )

    class Meta:
        app_label = 'dj_appointments'
        verbose_name = _('Respuesta de formulario')
        verbose_name_plural = _('Respuestas de formulario')
        unique_together = ['appointment', 'form']

    def __str__(self):
        return _('Respuesta: %(form)s - %(appointment)s') % {
            'form': self.form.name,
            'appointment': str(self.appointment)[:50]
        }
