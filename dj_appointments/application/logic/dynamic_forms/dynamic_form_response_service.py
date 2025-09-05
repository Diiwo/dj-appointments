# ======================================================================
# DYNAMIC FORM RESPONSE SERVICE
# ======================================================================
"""
Dynamic Form Response Service
Handles form response creation, validation, and management.
"""
from typing import Dict, List, Any
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

# from dj_core_utils.db.mixins import UniversalState
from dj_appointments.application.logic.dynamic_forms.dynamic_form_validator import (
    DynamicFormValidator
)
from dj_appointments.application.constants.messages.response_messages import (
    ResponseMessages
)
from dj_appointments.application.logic.appointment_authorization_service import (
    AppointmentAuthorizationService
)
from dj_appointments.infrastructure.models import FormResponse, DynamicForm, Appointment


class DynamicFormResponseService:
    """Service for managing dynamic form responses."""

    @staticmethod
    def create_form_response(appointment, form, responses: Dict[str, Any]) -> FormResponse:
        """
        Create a form response with validation.

        Args:
            appointment: Appointment instance
            form: DynamicForm instance
            responses: Dictionary of field responses

        Returns:
            Created FormResponse instance

        Raises:
            ValidationError: If validation fails
        """
        # Validate responses against form fields
        validated_responses = DynamicFormValidator.validate_responses(form, responses)

        # Create form response
        form_response = FormResponse.objects.create(
            appointment=appointment,
            form=form,
            responses=validated_responses
        )

        return form_response

    @staticmethod
    def create_form_response_with_validation(
        appointment,
        form,
        responses: Dict[str, Any]
    ) -> FormResponse:
        """
        Create form response with proper error handling for API.

        Args:
            appointment: Appointment instance
            form: DynamicForm instance
            responses: Dictionary of field responses

        Returns:
            Created FormResponse instance

        Raises:
            serializers.ValidationError: If validation fails (for API responses)
        """
        try:
            # Use existing service method
            return DynamicFormResponseService.create_form_response(appointment, form, responses)
        except DjangoValidationError as e:
            # Convert Django validation errors to DRF validation errors
            if hasattr(e, 'message_dict'):
                raise serializers.ValidationError(e.message_dict)
            else:
                raise serializers.ValidationError({'non_field_errors': [str(e)]})
        except Exception as e:
            # Handle any other unexpected errors
            raise serializers.ValidationError(
                {'non_field_errors': [f'Error creating form response: {str(e)}']}
            )

    @staticmethod
    def get_appointment_completed_forms(appointment) -> List[Dict[str, Any]]:
        """
        Get completed forms for an appointment.

        Args:
            appointment: Appointment instance

        Returns:
            List of completed form data
        """
        responses = appointment.form_responses.all()
        return [
            {
                'form_id': response.form.id,
                'form_title': response.form.title,
                'response_id': response.id,
                'responses': response.responses,
                'created_at': response.created_at
            }
            for response in responses
        ]

    @staticmethod
    def get_form_responses_by_appointment(appointment_id: int, user) -> List[FormResponse]:
        """
        Get form responses for a specific appointment.

        Args:
            appointment_id: ID of appointment
            user: User requesting responses

        Returns:
            List of FormResponse instances

        Raises:
            ValidationError: If user lacks permission
        """
        # Get appointment and check access
        try:
            appointment = Appointment.objects.get(id=appointment_id)
        except Appointment.DoesNotExist:
            raise DjangoValidationError(ResponseMessages.PublicAppointment.APPOINTMENT_NOT_FOUND)

        # Check if user can access this appointment
        if not AppointmentAuthorizationService.can_access_appointment(appointment, user):
            raise DjangoValidationError(
                ResponseMessages.DynamicFormResponse.NO_PERMISSION_ACCESS_APPOINTMENT
            )

        # Get form responses
        return FormResponse.objects.filter(appointment=appointment)

    @staticmethod
    def update_form_response(response_id: int, responses: Dict[str, Any], user) -> FormResponse:
        """
        Update a form response if user has permission.

        Args:
            response_id: ID of FormResponse to update
            responses: Updated response data
            user: User requesting update

        Returns:
            Updated FormResponse instance

        Raises:
            ValidationError: If user lacks permission or validation fails
        """
        # Get form response
        try:
            form_response = FormResponse.objects.get(id=response_id)
        except FormResponse.DoesNotExist:
            raise DjangoValidationError(
                ResponseMessages.DynamicFormResponse.FORM_RESPONSE_NOT_FOUND
            )

        # Check if user can access this appointment
        if not AppointmentAuthorizationService.can_access_appointment(
                    form_response.appointment,
                    user):
            raise DjangoValidationError(
                ResponseMessages.DynamicFormResponse.NO_PERMISSION_ACCESS_APPOINTMENT
            )

        # Validate new responses
        validated_responses = DynamicFormValidator.validate_responses(form_response.form, responses)

        # Update response
        form_response.responses = validated_responses
        form_response.save()

        return form_response

    @staticmethod
    def delete_form_response(response_id: int, user) -> bool:
        """
        Delete a form response if user has permission.

        Args:
            response_id: ID of FormResponse to delete
            user: User requesting deletion

        Returns:
            True if deleted successfully

        Raises:
            ValidationError: If user lacks permission
        """
        # Get form response
        try:
            form_response = FormResponse.objects.get(id=response_id)
        except FormResponse.DoesNotExist:
            raise DjangoValidationError(
                ResponseMessages.DynamicFormResponse.FORM_RESPONSE_NOT_FOUND
            )

        # Check if user can access this appointment
        if not AppointmentAuthorizationService.can_access_appointment(
                form_response.appointment, user):
            raise DjangoValidationError(
                ResponseMessages.DynamicFormResponse.NO_PERMISSION_ACCESS_APPOINTMENT
            )

        # Delete response
        form_response.delete()
        return True

    @staticmethod
    def get_form_response_summary(response_id: int, user) -> Dict[str, Any]:
        """
        Get summary of a form response.

        Args:
            response_id: ID of FormResponse
            user: User requesting summary

        Returns:
            Dictionary with response summary

        Raises:
            ValidationError: If user lacks permission
        """
        # Get form response
        try:
            form_response = FormResponse.objects.get(id=response_id)
        except FormResponse.DoesNotExist:
            raise DjangoValidationError(
                ResponseMessages.DynamicFormResponse.FORM_RESPONSE_NOT_FOUND
            )

        # Check if user can access this appointment
        if not AppointmentAuthorizationService.can_access_appointment(
                form_response.appointment, user):
            raise DjangoValidationError(
                ResponseMessages.DynamicFormResponse.NO_PERMISSION_ACCESS_APPOINTMENT
            )

        return {
            'id': form_response.id,
            'form_title': form_response.form.title,
            'appointment_id': form_response.appointment.id,
            'appointment_date': form_response.appointment.start_datetime,
            'response_count': len(form_response.responses),
            'completed_at': form_response.created_at,
            'last_updated': form_response.updated_at
        }

    @staticmethod
    def validate_form_response_data(form, responses: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate form response data without creating the response.

        Args:
            form: DynamicForm instance
            responses: Dictionary of field responses

        Returns:
            Dictionary with validation results
        """
        try:
            validated_responses = DynamicFormValidator.validate_responses(form, responses)
            return {
                'valid': True,
                'validated_responses': validated_responses,
                'errors': {}
            }
        except DjangoValidationError as e:
            return {
                'valid': False,
                'validated_responses': {},
                'errors': getattr(e, 'message_dict', {'non_field_errors': [str(e)]})
            }

    @staticmethod
    def get_response_statistics(form_id: int, user) -> Dict[str, Any]:
        """
        Get statistics for responses to a specific form.

        Args:
            form_id: ID of DynamicForm
            user: User requesting statistics

        Returns:
            Dictionary with response statistics
        """
        # Get form and check access
        try:
            form = DynamicForm.objects.get(id=form_id)
        except DynamicForm.DoesNotExist:
            raise DjangoValidationError(ResponseMessages.DynamicFormResponse.FORM_NOT_FOUND)

        # Check if user can access this form
        accessible_forms = AppointmentAuthorizationService.filter_dynamic_forms_by_user(
            DynamicForm.objects.filter(id=form_id), user
        )

        if not accessible_forms.exists():
            raise DjangoValidationError(
                ResponseMessages.DynamicFormResponse.NO_PERMISSION_ACCESS_FORM
            )

        # Get responses
        responses = FormResponse.objects.filter(form=form)

        last_response = responses.order_by('-created_at').first() if responses.exists() else None
        response_rate = DynamicFormResponseService._calculate_response_rate(form, responses)
        avg_time = DynamicFormResponseService._calculate_average_completion_time(responses)
        return {
            'form_id': form_id,
            'form_title': form.title,
            'total_responses': responses.count(),
            'response_rate': response_rate,
            'average_completion_time': avg_time,
            'last_response_date': last_response.created_at if last_response else None
        }

    @staticmethod
    def _calculate_response_rate(form, responses) -> float:
        """Calculate response rate for a form."""
        # This would need to be implemented based on specific requirements
        # For now, return a placeholder
        return 0.0

    @staticmethod
    def _calculate_average_completion_time(responses) -> float:
        """Calculate average completion time for responses."""
        # This would need to be implemented based on specific requirements
        # For now, return a placeholder
        return 0.0
