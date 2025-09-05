from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .infrastructure.models import (
    AvailabilitySlot,
    SpecialAvailability,
    Appointment,
    DynamicForm,
    FormField,
    FormResponse
)


@admin.register(AvailabilitySlot)
class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'weekday_display', 'start_time', 'end_time',
        'universal_state', 'created_at', 'created_by'
    ]
    list_filter = ['weekday', 'universal_state', 'created_at', 'created_by']
    search_fields = [
        'user__username', 'user__first_name', 'user__last_name',
        'created_by__username'
    ]
    ordering = ['user', 'weekday', 'start_time']
    readonly_fields = ['created_at', 'updated_at', 'created_by', 'updated_by']

    def weekday_display(self, obj):
        return obj.get_weekday_display()
    weekday_display.short_description = _('Día de la semana')


@admin.register(SpecialAvailability)
class SpecialAvailabilityAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'date', 'start_time', 'end_time', 'is_available',
        'universal_state', 'created_at', 'created_by'
    ]
    list_filter = ['is_available', 'universal_state', 'date', 'created_at', 'created_by']
    search_fields = [
        'user__username', 'user__first_name', 'user__last_name',
        'created_by__username'
    ]
    ordering = ['user', 'date', 'start_time']
    readonly_fields = ['created_at', 'updated_at', 'created_by', 'updated_by']
    date_hierarchy = 'date'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'provider', 'client_or_anonymous', 'appointment_type',
        'start_datetime', 'status', 'universal_state', 'created_at', 'created_by'
    ]
    list_filter = [
        'status', 'universal_state', 'appointment_type', 'procedure',
        'created_at', 'start_datetime', 'created_by'
    ]
    search_fields = [
        'provider__username', 'provider__first_name', 'provider__last_name',
        'client__username', 'client__first_name', 'client__last_name',
        'anonymous_name', 'anonymous_email', 'anonymous_phone',
        'created_by__username'
    ]
    ordering = ['-start_datetime']
    readonly_fields = ['created_at', 'updated_at', 'created_by', 'updated_by']
    date_hierarchy = 'start_datetime'

    fieldsets = (
        (_('Información básica'), {
            'fields': ('provider', 'appointment_type', 'procedure', 'status')
        }),
        (_('Cliente autenticado'), {
            'fields': ('client',)
        }),
        (_('Cliente anónimo'), {
            'fields': ('anonymous_name', 'anonymous_email', 'anonymous_phone'),
            'classes': ('collapse',)
        }),
        (_('Fechas y horarios'), {
            'fields': ('start_datetime', 'end_datetime')
        }),
        (_('Información adicional'), {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        (_('Estado y control'), {
            'fields': ('universal_state',),
            'classes': ('collapse',)
        }),
        (_('Auditoría'), {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        }),
    )

    def client_or_anonymous(self, obj):
        if obj.client:
            return f'{obj.client.get_full_name() or obj.client.username}'
        elif obj.anonymous_name:
            return f'{obj.anonymous_name} (anónimo)'
        else:
            return _('Cliente anónimo (sin info)')
    client_or_anonymous.short_description = _('Cliente')


class FormFieldInline(admin.TabularInline):
    model = FormField
    extra = 1
    ordering = ['order', 'field_name']
    fields = [
        'field_name', 'field_type', 'label', 'is_required',
        'order', 'options', 'help_text'
    ]


@admin.register(DynamicForm)
class DynamicFormAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'appointment_type', 'form_type', 'created_by',
        'is_active', 'universal_state', 'order', 'fields_count'
    ]
    list_filter = [
        'appointment_type', 'form_type', 'is_active', 'universal_state',
        'created_by', 'created_at'
    ]
    search_fields = [
        'name', 'description', 'appointment_type__name',
        'created_by__username', 'created_by__first_name', 'created_by__last_name'
    ]
    ordering = ['appointment_type', 'form_type', 'order', 'name']
    readonly_fields = ['created_at', 'updated_at', 'updated_by']
    inlines = [FormFieldInline]

    fieldsets = (
        (_('Información básica'), {
            'fields': ('name', 'description', 'appointment_type')
        }),
        (_('Tipo y propietario'), {
            'fields': ('form_type', 'created_by', 'cloned_from')
        }),
        (_('Configuración'), {
            'fields': ('is_active', 'order')
        }),
        (_('Estado y control'), {
            'fields': ('universal_state',),
            'classes': ('collapse',)
        }),
        (_('Auditoría'), {
            'fields': ('created_at', 'updated_at', 'updated_by'),
            'classes': ('collapse',)
        }),
    )

    def fields_count(self, obj):
        return obj.fields.count()
    fields_count.short_description = _('Número de campos')


@admin.register(FormField)
class FormFieldAdmin(admin.ModelAdmin):
    list_display = [
        'field_name', 'form', 'field_type', 'is_required', 'order'
    ]
    list_filter = ['field_type', 'is_required', 'form__appointment_type']
    search_fields = ['field_name', 'label', 'form__name']
    ordering = ['form', 'order', 'field_name']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        (_('Información básica'), {
            'fields': ('form', 'field_name', 'field_type', 'label')
        }),
        (_('Configuración'), {
            'fields': ('is_required', 'order', 'help_text')
        }),
        (_('Opciones y validaciones'), {
            'fields': (
                'options', 'min_length', 'max_length',
                'min_value', 'max_value', 'regex_pattern'
            ),
            'classes': ('collapse',)
        }),
        (_('Metadatos'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(FormResponse)
class FormResponseAdmin(admin.ModelAdmin):
    list_display = ['form', 'appointment', 'completed_at']
    list_filter = ['form', 'form__appointment_type', 'completed_at']
    search_fields = [
        'appointment__provider__username',
        'appointment__client__username',
        'appointment__anonymous_name',
        'form__name'
    ]
    ordering = ['-completed_at']
    readonly_fields = ['completed_at', 'created_at', 'updated_at']

    fieldsets = (
        (_('Información básica'), {
            'fields': ('appointment', 'form')
        }),
        (_('Respuestas'), {
            'fields': ('responses',),
            'classes': ('wide',)
        }),
        (_('Metadatos'), {
            'fields': ('completed_at', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
