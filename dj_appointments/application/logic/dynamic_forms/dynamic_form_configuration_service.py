# ======================================================================
# DYNAMIC FORM CONFIGURATION SERVICE
# ======================================================================
"""
Dynamic Form Configuration Service
Handles form configuration generation for frontend clients.
"""
from typing import Dict, List, Any


class DynamicFormConfigurationService:
    """Service for generating form configurations for frontend clients."""

    @staticmethod
    def get_form_config_for_angular(form) -> Dict[str, Any]:
        """
        Generate form configuration for Angular frontend.

        Args:
            form: DynamicForm instance

        Returns:
            Dictionary with form configuration
        """
        return {
            'form_id': form.id,
            'title': form.title,
            'description': form.description,
            'fields': DynamicFormConfigurationService._get_fields_config(form)
        }

    @staticmethod
    def _get_fields_config(form) -> List[Dict[str, Any]]:
        """
        Get fields configuration for form.

        Args:
            form: DynamicForm instance

        Returns:
            List of field configurations
        """
        fields_config = []

        for field in form.fields.all():
            field_config = DynamicFormConfigurationService._get_field_config(field)
            fields_config.append(field_config)

        return fields_config

    @staticmethod
    def _get_field_config(field) -> Dict[str, Any]:
        """
        Get configuration for a single field.

        Args:
            field: FormField instance

        Returns:
            Dictionary with field configuration
        """
        config = {
            'name': field.name,
            'label': field.label,
            'type': field.field_type,
            'required': field.is_required,
            'order': field.order,
            'placeholder': field.placeholder,
            'help_text': field.help_text,
        }

        # Add validation rules
        validators = []

        if field.is_required:
            validators.append({'type': 'required'})

        if field.min_length:
            validators.append({'type': 'minlength', 'value': field.min_length})

        if field.max_length:
            validators.append({'type': 'maxlength', 'value': field.max_length})

        if field.min_value:
            validators.append({'type': 'min', 'value': float(field.min_value)})

        if field.max_value:
            validators.append({'type': 'max', 'value': float(field.max_value)})

        if field.regex_pattern:
            validators.append({'type': 'pattern', 'value': field.regex_pattern})

        if field.field_type == 'email':
            validators.append({'type': 'email'})

        config['validators'] = validators

        # Add options for select fields
        if field.options and field.field_type in ['select', 'multiselect', 'radio']:
            config['options'] = field.options

        return config

    @staticmethod
    def get_form_config_for_react(form) -> Dict[str, Any]:
        """
        Generate form configuration for React frontend.

        Args:
            form: DynamicForm instance

        Returns:
            Dictionary with form configuration optimized for React
        """
        return {
            'formId': form.id,
            'title': form.title,
            'description': form.description,
            'fields': DynamicFormConfigurationService._get_react_fields_config(form)
        }

    @staticmethod
    def _get_react_fields_config(form) -> List[Dict[str, Any]]:
        """
        Get fields configuration optimized for React.

        Args:
            form: DynamicForm instance

        Returns:
            List of field configurations for React
        """
        fields_config = []

        for field in form.fields.all():
            field_config = DynamicFormConfigurationService._get_react_field_config(field)
            fields_config.append(field_config)

        return fields_config

    @staticmethod
    def _get_react_field_config(field) -> Dict[str, Any]:
        """
        Get configuration for a single field optimized for React.

        Args:
            field: FormField instance

        Returns:
            Dictionary with field configuration for React
        """
        config = {
            'name': field.name,
            'label': field.label,
            'type': DynamicFormConfigurationService._map_field_type_for_react(field.field_type),
            'required': field.is_required,
            'order': field.order,
            'placeholder': field.placeholder,
            'helpText': field.help_text,
        }

        # Add validation rules for React
        validation = {}

        if field.is_required:
            validation['required'] = True

        if field.min_length:
            validation['minLength'] = field.min_length

        if field.max_length:
            validation['maxLength'] = field.max_length

        if field.min_value:
            validation['min'] = float(field.min_value)

        if field.max_value:
            validation['max'] = float(field.max_value)

        if field.regex_pattern:
            validation['pattern'] = field.regex_pattern

        config['validation'] = validation

        # Add options for select fields
        if field.options and field.field_type in ['select', 'multiselect', 'radio']:
            config['options'] = field.options

        return config

    @staticmethod
    def _map_field_type_for_react(field_type: str) -> str:
        """
        Map backend field types to React-friendly types.

        Args:
            field_type: Backend field type

        Returns:
            React-friendly field type
        """
        type_mapping = {
            'text': 'text',
            'number': 'number',
            'email': 'email',
            'phone': 'tel',
            'select': 'select',
            'multiselect': 'multiselect',
            'checkbox': 'checkbox',
            'radio': 'radio',
            'textarea': 'textarea',
            'date': 'date',
            'time': 'time',
            'datetime': 'datetime-local',
            'scale': 'range'
        }

        return type_mapping.get(field_type, 'text')

    @staticmethod
    def get_form_summary(form) -> Dict[str, Any]:
        """
        Get form summary for display purposes.

        Args:
            form: DynamicForm instance

        Returns:
            Dictionary with form summary
        """
        return {
            'id': form.id,
            'title': form.title,
            'description': form.description,
            'form_type': form.form_type,
            'field_count': form.fields.count(),
            'created_at': form.created_at,
            'updated_at': form.updated_at,
            'created_by': form.created_by.get_full_name() if form.created_by else None,
        }
