# ======================================================================
# DYNAMIC FORM SERVICE (UNIFIED)
# ======================================================================
"""
Dynamic Form Service - Unified Interface

This module provides a unified interface to all dynamic form services
while maintaining backward compatibility with existing code.
"""

from .dynamic_forms.dynamic_form_validator import DynamicFormValidator
from .dynamic_forms.dynamic_form_configuration_service import DynamicFormConfigurationService
from .dynamic_forms.dynamic_form_management_service import DynamicFormManagementService
from .dynamic_forms.dynamic_form_response_service import DynamicFormResponseService


class DynamicFormService:
    """
    Unified service for dynamic form operations.

    This class delegates to specialized services while maintaining
    backward compatibility with existing code.
    """

    # Validator methods
    @staticmethod
    def validate_responses(form, responses):
        """Validate form responses against form field definitions."""
        return DynamicFormValidator.validate_responses(form, responses)

    # Configuration methods
    @staticmethod
    def get_form_config_for_angular(form):
        """Generate form configuration for Angular frontend."""
        return DynamicFormConfigurationService.get_form_config_for_angular(form)

    @staticmethod
    def get_form_config_for_react(form):
        """Generate form configuration for React frontend."""
        return DynamicFormConfigurationService.get_form_config_for_react(form)

    @staticmethod
    def get_form_summary(form):
        """Get form summary for display purposes."""
        return DynamicFormConfigurationService.get_form_summary(form)

    # Management methods
    @staticmethod
    def create_dynamic_form(form_data, user):
        """Create a dynamic form with proper authorization validation."""
        return DynamicFormManagementService.create_dynamic_form(form_data, user)

    @staticmethod
    def clone_dynamic_form(original_form, user, new_title=None):
        """Clone a dynamic form for a user."""
        return DynamicFormManagementService.clone_dynamic_form(original_form, user, new_title)

    @staticmethod
    def get_forms_by_appointment_type(appointment_type_id, user):
        """Get forms filtered by appointment type."""
        return DynamicFormManagementService.get_forms_by_appointment_type(appointment_type_id, user)

    @staticmethod
    def delete_dynamic_form(form, user):
        """Delete a dynamic form if user has permission."""
        return DynamicFormManagementService.delete_dynamic_form(form, user)

    @staticmethod
    def update_dynamic_form(form, form_data, user):
        """Update a dynamic form if user has permission."""
        return DynamicFormManagementService.update_dynamic_form(form, form_data, user)

    @staticmethod
    def get_user_forms_summary(user):
        """Get summary of forms accessible to user."""
        return DynamicFormManagementService.get_user_forms_summary(user)

    # Response methods
    @staticmethod
    def create_form_response(appointment, form, responses):
        """Create a form response with validation."""
        return DynamicFormResponseService.create_form_response(appointment, form, responses)

    @staticmethod
    def create_form_response_with_validation(appointment, form, responses):
        """Create form response with proper error handling for API."""
        return DynamicFormResponseService.create_form_response_with_validation(
            appointment, form, responses
        )

    @staticmethod
    def get_appointment_completed_forms(appointment):
        """Get completed forms for an appointment."""
        return DynamicFormResponseService.get_appointment_completed_forms(appointment)

    @staticmethod
    def get_form_responses_by_appointment(appointment_id, user):
        """Get form responses for a specific appointment."""
        return DynamicFormResponseService.get_form_responses_by_appointment(appointment_id, user)

    @staticmethod
    def update_form_response(response_id, responses, user):
        """Update a form response if user has permission."""
        return DynamicFormResponseService.update_form_response(response_id, responses, user)

    @staticmethod
    def delete_form_response(response_id, user):
        """Delete a form response if user has permission."""
        return DynamicFormResponseService.delete_form_response(response_id, user)

    @staticmethod
    def get_form_response_summary(response_id, user):
        """Get summary of a form response."""
        return DynamicFormResponseService.get_form_response_summary(response_id, user)

    @staticmethod
    def validate_form_response_data(form, responses):
        """Validate form response data without creating the response."""
        return DynamicFormResponseService.validate_form_response_data(form, responses)

    @staticmethod
    def get_response_statistics(form_id, user):
        """Get statistics for responses to a specific form."""
        return DynamicFormResponseService.get_response_statistics(form_id, user)


# Expose individual services for direct access if needed
__all__ = [
    'DynamicFormService',
    'DynamicFormValidator',
    'DynamicFormConfigurationService',
    'DynamicFormManagementService',
    'DynamicFormResponseService'
]
