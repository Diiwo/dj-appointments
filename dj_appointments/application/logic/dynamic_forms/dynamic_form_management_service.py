# ======================================================================
# DYNAMIC FORM MANAGEMENT SERVICE
# ======================================================================
"""
Dynamic Form Management Service
Handles CRUD operations for dynamic forms.
"""
from typing import Dict, List, Any
from django.core.exceptions import ValidationError

from dj_core_utils.db.mixins import UniversalState
from dj_appointments.application.constants.messages.validation_messages import (
    ValidationMessages
)
from dj_appointments.application.constants.messages.response_messages import (
    ResponseMessages
)
from dj_appointments.application.logic.appointment_authorization_service import (
    AppointmentAuthorizationService
)
from dj_appointments.infrastructure.models import DynamicForm
from dj_appointments.infrastructure.models import FormField


class DynamicFormManagementService:
    """Service for managing dynamic forms lifecycle."""

    @staticmethod
    def create_dynamic_form(form_data: Dict[str, Any], user) -> DynamicForm:
        """
        Create a dynamic form with proper authorization validation.

        Args:
            form_data: Dictionary with form data
            user: User creating the form

        Returns:
            Created DynamicForm instance

        Raises:
            ValidationError: If user lacks permission or data is invalid
        """
        # Extract form type from data
        form_type = form_data.get('form_type', 'global')

        # Validate permissions
        if not AppointmentAuthorizationService.validate_form_creation_permission(form_type, user):
            raise ValidationError(
                ValidationMessages.DynamicForm.GLOBAL_FORM_CREATION_RESTRICTED
            )

        # Set created_by based on form type
        if form_type == 'private':
            form_data['created_by'] = user
        else:
            form_data['created_by'] = None

        # Create form
        form = DynamicForm.objects.create(**form_data)
        return form

    @staticmethod
    def clone_dynamic_form(original_form, user, new_title: str = None) -> DynamicForm:
        """
        Clone a dynamic form for a user.

        Args:
            original_form: DynamicForm instance to clone
            user: User who will own the cloned form
            new_title: Optional new title for cloned form

        Returns:
            Cloned DynamicForm instance

        Raises:
            ValidationError: If form cannot be cloned
        """
        # Only global forms can be cloned
        if original_form.form_type != 'global':
            raise ValidationError(
                ValidationMessages.DynamicForm.CANNOT_CLONE_NON_GLOBAL_FORM
            )

        # Check if user already has a copy
        existing_copy = DynamicForm.objects.filter(
            created_by=user,
            original_form=original_form
        ).first()

        if existing_copy:
            raise ValidationError(
                ValidationMessages.DynamicForm.FORM_ALREADY_CLONED
            )

        # Create cloned form
        cloned_title = (
             new_title or f"{original_form.title}"
             f"{ResponseMessages.DynamicFormManagement.FORM_COPY_SUFFIX}"
        )

        cloned_form = DynamicForm.objects.create(
            title=cloned_title,
            description=original_form.description,
            form_type='private',
            created_by=user,
            original_form=original_form
        )

        # Clone form fields
        DynamicFormManagementService._clone_form_fields(original_form, cloned_form)

        return cloned_form

    @staticmethod
    def _clone_form_fields(original_form, cloned_form):
        """
        Clone form fields from original form to cloned form.

        Args:
            original_form: Original DynamicForm instance
            cloned_form: Cloned DynamicForm instance
        """
        original_fields = original_form.fields.all()

        for field in original_fields:
            FormField.objects.create(
                form=cloned_form,
                name=field.name,
                label=field.label,
                field_type=field.field_type,
                is_required=field.is_required,
                order=field.order,
                placeholder=field.placeholder,
                help_text=field.help_text,
                min_length=field.min_length,
                max_length=field.max_length,
                min_value=field.min_value,
                max_value=field.max_value,
                regex_pattern=field.regex_pattern,
                options=field.options
            )

    @staticmethod
    def get_forms_by_appointment_type(appointment_type_id: int, user) -> List[DynamicForm]:
        """
        Get forms filtered by appointment type.

        Args:
            appointment_type_id: ID of appointment type
            user: User requesting forms

        Returns:
            List of DynamicForm instances
        """
        # Get forms that user can access
        base_queryset = AppointmentAuthorizationService.filter_dynamic_forms_by_user(
            DynamicForm.objects.all(), user
        )

        # Filter by appointment type
        # Note: This assumes there's a relationship between forms and appointment types
        # This might need to be implemented based on your specific requirements
        return base_queryset.filter(
            appointment_types__id=appointment_type_id
        ).distinct()

    @staticmethod
    def delete_dynamic_form(form, user) -> bool:
        """
        Delete a dynamic form if user has permission.

        Args:
            form: DynamicForm instance to delete
            user: User requesting deletion

        Returns:
            True if deleted successfully

        Raises:
            ValidationError: If user lacks permission
        """
        # Check if user can delete this form
        if not DynamicFormManagementService._can_delete_form(form, user):
            raise ValidationError(
                ResponseMessages.DynamicFormManagement.NO_PERMISSION_DELETE_FORM
            )

        # Soft delete (if using UniversalStateMixin)
        if hasattr(form, 'universal_state'):
            form.universal_state = UniversalState.TERMINATED
            form.save()
        else:
            # Hard delete
            form.delete()

        return True

    @staticmethod
    def _can_delete_form(form, user) -> bool:
        """
        Check if user can delete a form.

        Args:
            form: DynamicForm instance
            user: User requesting deletion

        Returns:
            True if user can delete form
        """
        # Staff can delete any form
        if user.is_staff:
            return True

        # Users can delete their own private forms
        if form.form_type == 'private' and form.created_by == user:
            return True

        return False

    @staticmethod
    def update_dynamic_form(form, form_data: Dict[str, Any], user) -> DynamicForm:
        """
        Update a dynamic form if user has permission.

        Args:
            form: DynamicForm instance to update
            form_data: Dictionary with updated form data
            user: User requesting update

        Returns:
            Updated DynamicForm instance

        Raises:
            ValidationError: If user lacks permission
        """
        # Check if user can update this form
        if not DynamicFormManagementService._can_update_form(form, user):
            raise ValidationError(
                ResponseMessages.DynamicFormManagement.NO_PERMISSION_UPDATE_FORM
            )

        # Update form fields
        for field, value in form_data.items():
            if hasattr(form, field):
                setattr(form, field, value)

        form.save()
        return form

    @staticmethod
    def _can_update_form(form, user) -> bool:
        """
        Check if user can update a form.

        Args:
            form: DynamicForm instance
            user: User requesting update

        Returns:
            True if user can update form
        """
        # Staff can update any form
        if user.is_staff:
            return True

        # Users can update their own private forms
        if form.form_type == 'private' and form.created_by == user:
            return True

        return False

    @staticmethod
    def get_user_forms_summary(user) -> Dict[str, Any]:
        """
        Get summary of forms accessible to user.

        Args:
            user: User requesting summary

        Returns:
            Dictionary with forms summary
        """
        # Get forms that user can access
        accessible_forms = AppointmentAuthorizationService.filter_dynamic_forms_by_user(
            DynamicForm.objects.all(), user
        )

        # Count by type
        global_forms_count = accessible_forms.filter(form_type='global').count()
        private_forms_count = accessible_forms.filter(form_type='private', created_by=user).count()

        return {
            'total_forms': accessible_forms.count(),
            'global_forms': global_forms_count,
            'private_forms': private_forms_count,
            'can_create_global': user.is_staff,
            'can_create_private': True
        }
