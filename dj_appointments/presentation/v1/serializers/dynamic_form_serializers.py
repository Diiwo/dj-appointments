# ======================================================================
# DYNAMIC FORM SERIALIZERS
# ======================================================================
"""
Serializers for dynamic forms, form fields, and form responses.
"""
from rest_framework import serializers

from dj_appointments.infrastructure.models import (
    DynamicForm,
    FormField,
    FormResponse
)


class FormFieldSerializer(serializers.ModelSerializer):
    field_type_display = serializers.CharField(
        source='get_field_type_display', read_only=True
    )
    universal_state_display = serializers.CharField(
        source='get_universal_state_display',
        read_only=True
    )

    class Meta:
        model = FormField
        fields = [
            'id', 'name', 'field_type', 'field_type_display',
            'label', 'help_text', 'is_required', 'order',
            'placeholder', 'options', 'min_length', 'max_length',
            'min_value', 'max_value', 'regex_pattern',
            'universal_state', 'universal_state_display',
            'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
        ]


class DynamicFormSerializer(serializers.ModelSerializer):
    fields = FormFieldSerializer(many=True, read_only=True)
    appointment_type_name = serializers.CharField(
        source='appointment_type.name', read_only=True
    )
    form_type_display = serializers.CharField(source='get_form_type_display', read_only=True)
    universal_state_display = serializers.CharField(
        source='get_universal_state_display',
        read_only=True
    )
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    original_form_name = serializers.CharField(source='original_form.title', read_only=True)

    class Meta:
        model = DynamicForm
        fields = [
            'id', 'title', 'description', 'appointment_type',
            'appointment_type_name', 'form_type', 'form_type_display',
            'created_by', 'created_by_name', 'original_form', 'original_form_name',
            'is_active', 'order', 'fields',
            'universal_state', 'universal_state_display',
            'created_at', 'updated_at', 'updated_by'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'updated_by'
        ]


class FormResponseCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating form responses."""

    class Meta:
        model = FormResponse
        fields = ['appointment', 'form', 'responses']

    def validate(self, attrs):
        """Basic validation - business logic moved to DynamicFormService."""
        return attrs


class FormResponseSerializer(serializers.ModelSerializer):
    form_title = serializers.CharField(source='form.title', read_only=True)
    appointment_info = serializers.CharField(source='appointment.__str__', read_only=True)
    universal_state_display = serializers.CharField(
        source='get_universal_state_display',
        read_only=True
    )

    class Meta:
        model = FormResponse
        fields = [
            'id', 'appointment', 'appointment_info',
            'form', 'form_title', 'responses',
            'universal_state', 'universal_state_display',
            'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
