# ======================================================================
# RESPONSE MESSAGES
# ======================================================================
from django.utils.translation import gettext_lazy as _


class DynamicFormResponseMessages:
    APPOINTMENT_TYPE_ID_REQUIRED = _(
        "El parámetro appointment_type_id es obligatorio."
    )
    APPOINTMENT_TYPE_ID_MUST_BE_INTEGER = _(
        "El parámetro appointment_type_id debe ser un número entero."
    )
    GLOBAL_FORM_CREATION_RESTRICTED = _(
        "Solo los administradores pueden crear formularios globales."
    )


class FormResponseResponseMessages:
    APPOINTMENT_ID_REQUIRED = _(
        "El parámetro appointment_id es obligatorio."
    )
    APPOINTMENT_ID_MUST_BE_INTEGER = _(
        "El parámetro appointment_id debe ser un número entero."
    )


class AppointmentTypeFormConfigResponseMessages:
    APPOINTMENT_TYPE_ID_REQUIRED = _(
        "El parámetro appointment_type_id es obligatorio."
    )
    APPOINTMENT_TYPE_ID_MUST_BE_INTEGER = _(
        "El parámetro appointment_type_id debe ser un número entero."
    )


class PublicAppointmentResponseMessages:
    INVALID_AGENDA_TOKEN = _(
        "Token de agenda inválido o el doctor no está activo."
    )
    APPOINTMENT_NOT_FOUND = _(
        "Cita no encontrada."
    )


class DynamicFormManagementResponseMessages:
    NO_PERMISSION_DELETE_FORM = _(
        "No tienes permisos para eliminar este formulario."
    )
    NO_PERMISSION_UPDATE_FORM = _(
        "No tienes permisos para actualizar este formulario."
    )
    FORM_COPY_SUFFIX = _(
        " (Copia)"
    )


class DynamicFormResponseResponseMessages:
    NO_PERMISSION_ACCESS_APPOINTMENT = _(
        "No tienes permisos para acceder a esta cita."
    )
    FORM_RESPONSE_NOT_FOUND = _(
        "Respuesta del formulario no encontrada."
    )
    FORM_NOT_FOUND = _(
        "Formulario no encontrado."
    )
    NO_PERMISSION_ACCESS_FORM = _(
        "No tienes permisos para acceder a este formulario."
    )


class ResponseMessages:
    DynamicForm = DynamicFormResponseMessages
    FormResponse = FormResponseResponseMessages
    AppointmentTypeFormConfig = AppointmentTypeFormConfigResponseMessages
    PublicAppointment = PublicAppointmentResponseMessages
    DynamicFormManagement = DynamicFormManagementResponseMessages
    DynamicFormResponse = DynamicFormResponseResponseMessages
