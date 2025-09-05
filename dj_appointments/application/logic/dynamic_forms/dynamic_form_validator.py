# ======================================================================
# DYNAMIC FORM VALIDATOR
# ======================================================================
"""
Dynamic Form Validator
Validates dynamic form responses against field definitions.
"""
import re
from typing import Dict, Any
from django.core.exceptions import ValidationError

from dj_appointments.application.constants.messages.validation_messages import (
    ValidationMessages
)


class DynamicFormValidator:
    """Validates dynamic form responses."""

    @staticmethod
    def validate_responses(form, responses: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate form responses against form field definitions.

        Args:
            form: DynamicForm instance
            responses: Dictionary of field responses

        Returns:
            Dict of validated responses

        Raises:
            ValidationError: If validation fails
        """
        validated_responses = {}

        # Get all form fields
        form_fields = form.fields.all()

        # Validate each field
        for field in form_fields:
            field_name = field.name
            field_value = responses.get(field_name)

            # Skip validation if field is not required and not provided
            if not field.is_required and field_value is None:
                continue

            # Validate field
            try:
                validated_value = DynamicFormValidator._validate_field(field, field_value)
                validated_responses[field_name] = validated_value
            except ValidationError as e:
                # Re-raise with field context
                raise ValidationError({field_name: str(e)})

        return validated_responses

    @staticmethod
    def _validate_field(field, value):
        """Validate a single field value."""
        # Required field validation
        if field.is_required and (value is None or value == ''):
            raise ValidationError(
                ValidationMessages.DynamicForm.FIELD_REQUIRED.format(field_name=field.name)
            )

        # Skip further validation if value is empty and field is not required
        if value is None or value == '':
            return value

        # Type-specific validation
        if field.field_type == 'text':
            return DynamicFormValidator._validate_text_field(field, value)
        elif field.field_type == 'number':
            return DynamicFormValidator._validate_number_field(field, value)
        elif field.field_type == 'email':
            return DynamicFormValidator._validate_email_field(field, value)
        elif field.field_type == 'phone':
            return DynamicFormValidator._validate_phone_field(field, value)
        elif field.field_type == 'select':
            return DynamicFormValidator._validate_select_field(field, value)
        elif field.field_type == 'multiselect':
            return DynamicFormValidator._validate_multiselect_field(field, value)
        elif field.field_type == 'checkbox':
            return DynamicFormValidator._validate_checkbox_field(field, value)
        elif field.field_type == 'radio':
            return DynamicFormValidator._validate_radio_field(field, value)
        elif field.field_type == 'textarea':
            return DynamicFormValidator._validate_textarea_field(field, value)
        elif field.field_type == 'date':
            return DynamicFormValidator._validate_date_field(field, value)
        elif field.field_type == 'time':
            return DynamicFormValidator._validate_time_field(field, value)
        elif field.field_type == 'datetime':
            return DynamicFormValidator._validate_datetime_field(field, value)
        elif field.field_type == 'scale':
            return DynamicFormValidator._validate_scale_field(field, value)
        else:
            # Unknown field type, return as is
            return value

    # region Fields-Validation

    @staticmethod
    def _validate_text_field(field, value):
        """Validate text field."""
        if not isinstance(value, str):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_MUST_BE_STRING)

        # Length validation
        if field.min_length and len(value) < field.min_length:
            raise ValidationError(
                ValidationMessages.DynamicForm.FIELD_TOO_SHORT.format(min_length=field.min_length)
            )

        if field.max_length and len(value) > field.max_length:
            raise ValidationError(
                ValidationMessages.DynamicForm.FIELD_TOO_LONG.format(max_length=field.max_length)
            )

        # Regex validation
        if field.regex_pattern and not re.match(field.regex_pattern, value):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_INVALID_FORMAT)

        return value

    @staticmethod
    def _validate_number_field(field, value):
        """Validate number field."""
        try:
            numeric_value = float(value)
        except (TypeError, ValueError):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_MUST_BE_NUMBER)

        # Range validation
        if field.min_value is not None and numeric_value < field.min_value:
            raise ValidationError(
                ValidationMessages.DynamicForm.FIELD_TOO_SMALL.format(min_value=field.min_value)
            )

        if field.max_value is not None and numeric_value > field.max_value:
            raise ValidationError(
                ValidationMessages.DynamicForm.FIELD_TOO_LARGE.format(max_value=field.max_value)
            )

        return numeric_value

    @staticmethod
    def _validate_email_field(field, value):
        """Validate email field."""
        if not isinstance(value, str):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_MUST_BE_STRING)

        # Basic email validation
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, value):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_INVALID_EMAIL)

        return value

    @staticmethod
    def _validate_phone_field(field, value):
        """Validate phone field."""
        if not isinstance(value, str):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_MUST_BE_STRING)

        # Basic phone validation (can be customized)
        phone_pattern = r'^\+?[\d\s\-\(\)]{7,}$'
        if not re.match(phone_pattern, value):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_INVALID_PHONE)

        return value

    @staticmethod
    def _validate_select_field(field, value):
        """Validate select field."""
        if not field.options:
            return value

        valid_options = [opt.get('value') for opt in field.options if 'value' in opt]
        if value not in valid_options:
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_INVALID_CHOICE)

        return value

    @staticmethod
    def _validate_multiselect_field(field, value):
        """Validate multiselect field."""
        if not isinstance(value, list):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_MUST_BE_LIST)

        if not field.options:
            return value

        valid_options = [opt.get('value') for opt in field.options if 'value' in opt]
        for item in value:
            if item not in valid_options:
                raise ValidationError(ValidationMessages.DynamicForm.FIELD_INVALID_CHOICE)

        return value

    @staticmethod
    def _validate_checkbox_field(field, value):
        """Validate checkbox field."""
        if not isinstance(value, bool):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_MUST_BE_BOOLEAN)

        return value

    @staticmethod
    def _validate_radio_field(field, value):
        """Validate radio field."""
        return DynamicFormValidator._validate_select_field(field, value)

    @staticmethod
    def _validate_textarea_field(field, value):
        """Validate textarea field."""
        return DynamicFormValidator._validate_text_field(field, value)

    @staticmethod
    def _validate_date_field(field, value):
        """Validate date field."""
        # For now, assume date is passed as string in ISO format
        # Could be enhanced to parse different formats
        if not isinstance(value, str):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_MUST_BE_STRING)

        return value

    @staticmethod
    def _validate_time_field(field, value):
        """Validate time field."""
        if not isinstance(value, str):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_MUST_BE_STRING)

        return value

    @staticmethod
    def _validate_datetime_field(field, value):
        """Validate datetime field."""
        if not isinstance(value, str):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_MUST_BE_STRING)

        return value

    @staticmethod
    def _validate_scale_field(field, value):
        """Validate scale field (1-10, etc.)."""
        try:
            numeric_value = int(value)
        except (TypeError, ValueError):
            raise ValidationError(ValidationMessages.DynamicForm.FIELD_MUST_BE_INTEGER)

        # Default scale range if not specified
        min_val = field.min_value if field.min_value is not None else 1
        max_val = field.max_value if field.max_value is not None else 10

        if numeric_value < min_val or numeric_value > max_val:
            raise ValidationError(
                ValidationMessages.DynamicForm.FIELD_SCALE_RANGE.format(
                    min_value=min_val, max_value=max_val
                )
            )

        return numeric_value

    # endregion
