# ======================================================================
# VALIDATION MESSAGES
# ======================================================================
from django.utils.translation import gettext_lazy as _


class CommonValidationMessages:
    END_TIME_SHOULD_BE_GREATER_THAN_START = _(
        "La hora de fin debe ser posterior a la hora de inicio."
    )
    CANNOT_SCHEDULE_IN_PAST = _(
        "No se puede programar una cita en el pasado."
    )
    INVALID_EMAIL_FORMAT = _(
        "El formato del email anónimo no es válido."
    )


class AppointmentValidationMessages:
    MUST_PROVIDE_CLIENT_OR_ANONYMOUS = _(
        "Debe proporcionar un cliente autenticado o el nombre y el teléfono del cliente anónimo."
    )
    CANNOT_PROVIDE_BOTH_CLIENT_TYPES = _(
        "No se pueden proporcionar datos de cliente autenticado y anónimo simultáneamente."
    )
    END_DATETIME_MUST_BE_AFTER_START = _(
        "La fecha y hora de fin debe ser posterior a la de inicio."
    )


class DynamicFormValidationMessages:
    FIELD_REQUIRED = _(
        "El campo '{field_name}' es obligatorio."
    )
    INVALID_EMAIL_FORMAT = _(
        "El formato de email no es válido."
    )
    VALUE_MUST_BE_NUMBER = _(
        "El valor debe ser un número."
    )
    VALUE_MUST_BE_GREATER_EQUAL = _(
        "El valor debe ser mayor o igual a {min_value}."
    )
    VALUE_MUST_BE_LESS_EQUAL = _(
        "El valor debe ser menor o igual a {max_value}."
    )
    TEXT_MIN_LENGTH = _(
        "El texto debe tener al menos {min_length} caracteres."
    )
    TEXT_MAX_LENGTH = _(
        "El texto no puede tener más de {max_length} caracteres."
    )
    INVALID_TEXT_FORMAT = _(
        "El formato del texto no es válido."
    )
    INVALID_OPTION_SELECTED = _(
        "Seleccione una opción válida."
    )
    VALUE_MUST_BE_ARRAY = _(
        "El valor debe ser una lista."
    )
    INVALID_OPTIONS_IN_SELECTION = _(
        "Una o más opciones seleccionadas no son válidas."
    )
    VALUE_MUST_BE_INTEGER = _(
        "El valor debe ser un número entero."
    )
    VALUE_MUST_BE_BETWEEN = _(
        "El valor debe estar entre {min_value} y {max_value}."
    )
    VALUE_MUST_BE_BOOLEAN = _(
        "El valor debe ser verdadero o falso."
    )
    PRIVATE_FORM_REQUIRES_CREATOR = _(
        "Los formularios privados deben tener un usuario creador."
    )
    GLOBAL_FORM_NO_CREATOR = _(
        "Los formularios globales no deben tener un usuario creador específico."
    )
    CANNOT_CLONE_NON_GLOBAL_FORM = _(
        "Solo se pueden clonar formularios globales."
    )
    FORM_ALREADY_CLONED = _(
        "Ya tienes una copia de este formulario."
    )
    FIELD_MUST_BE_STRING = _(
        "El campo debe ser un texto."
    )
    FIELD_TOO_SHORT = _(
        "El texto debe tener al menos {min_length} caracteres."
    )
    FIELD_TOO_LONG = _(
        "El texto no puede tener más de {max_length} caracteres."
    )
    FIELD_INVALID_FORMAT = _(
        "El formato del texto no es válido."
    )
    FIELD_MUST_BE_NUMBER = _(
        "El campo debe ser un número."
    )
    FIELD_TOO_SMALL = _(
        "El valor debe ser mayor o igual a {min_value}."
    )
    FIELD_TOO_LARGE = _(
        "El valor debe ser menor o igual a {max_value}."
    )
    FIELD_INVALID_EMAIL = _(
        "El formato de email no es válido."
    )
    FIELD_INVALID_PHONE = _(
        "El formato de teléfono no es válido."
    )
    FIELD_INVALID_CHOICE = _(
        "Seleccione una opción válida."
    )
    FIELD_MUST_BE_LIST = _(
        "El valor debe ser una lista."
    )
    FIELD_MUST_BE_BOOLEAN = _(
        "El valor debe ser verdadero o falso."
    )
    FIELD_MUST_BE_INTEGER = _(
        "El valor debe ser un número entero."
    )
    FIELD_SCALE_RANGE = _(
        "El valor debe estar entre {min_value} y {max_value}."
    )
    FIELD_NOT_EXISTS = _(
        "El campo '{field_name}' no existe en el formulario."
    )
    GLOBAL_FORM_CREATION_RESTRICTED = _(
        "Solo los administradores pueden crear formularios globales."
    )


class ValidationMessages:
    Common = CommonValidationMessages
    Appointment = AppointmentValidationMessages
    DynamicForm = DynamicFormValidationMessages
