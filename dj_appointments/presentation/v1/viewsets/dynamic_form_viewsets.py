# ======================================================================
# DYNAMIC FORM VIEWSETS
# ======================================================================
"""
ViewSets for managing dynamic forms.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django.core.exceptions import ValidationError as DjangoValidationError

from dj_core_utils.presentation.mixins import (
    ActionSerializerMixin,
    UniversalStateQuerysetMixin,
)

from dj_appointments.infrastructure.models import DynamicForm, FormField
from dj_appointments.presentation.v1.serializers import DynamicFormSerializer, FormFieldSerializer
from dj_appointments.application.logic.dynamic_form_service import DynamicFormService
from dj_appointments.application.logic.appointment_authorization_service import (
    AppointmentAuthorizationService
)
from dj_appointments.application.constants.messages.response_messages import ResponseMessages


class DynamicFormViewSet(
    ActionSerializerMixin,
    UniversalStateQuerysetMixin,
    viewsets.ModelViewSet
):
    """ViewSet for managing dynamic forms."""
    queryset = DynamicForm.objects.all()
    serializer_class = DynamicFormSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['appointment_type', 'is_active', 'form_type', 'created_by']
    ordering_fields = ['order', 'name', 'form_type']
    ordering = ['appointment_type', 'form_type', 'order', 'name']

    action_serializer_classes = {
        'list': DynamicFormSerializer,
        'retrieve': DynamicFormSerializer,
    }

    def get_queryset(self):
        queryset = super().get_queryset()
        return AppointmentAuthorizationService.filter_dynamic_forms_by_user(
            queryset, self.request.user
        )

    def perform_create(self, serializer):
        """Create dynamic form using service."""
        form = DynamicFormService.create_dynamic_form(
            form_data=serializer.validated_data,
            user=self.request.user
        )
        serializer.instance = form

    @action(detail=True, methods=['get'])
    def config(self, request, pk=None):
        """Get form configuration for Angular frontend."""
        form = self.get_object()
        config = DynamicFormService.get_form_config_for_angular(form)
        return Response(config)

    @action(detail=False, methods=['get'])
    def by_appointment_type(self, request):
        """Get forms by appointment type ID."""
        appointment_type_id = request.query_params.get('appointment_type_id')

        if not appointment_type_id:
            return Response(
                {'error': ResponseMessages.DynamicForm.APPOINTMENT_TYPE_ID_REQUIRED},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            appointment_type_id = int(appointment_type_id)
        except ValueError:
            return Response(
                {'error': ResponseMessages.DynamicForm.APPOINTMENT_TYPE_ID_MUST_BE_INTEGER},
                status=status.HTTP_400_BAD_REQUEST
            )

        forms = DynamicFormService.get_forms_by_appointment_type(
            appointment_type_id, request.user
        )

        return Response({
            'appointment_type_id': appointment_type_id,
            'forms': [DynamicFormSerializer(form).data for form in forms]
        })

    @action(detail=False, methods=['get'])
    def my_forms(self, request):
        """Get all forms available for current user (global + private)."""
        forms_summary = DynamicFormService.get_user_forms_summary(request.user)
        return Response(forms_summary)

    @action(detail=False, methods=['get'])
    def cloneable(self, request):
        """Get global forms that user can clone."""
        from dj_appointments.infrastructure.models import DynamicForm

        # Get global forms that user hasn't already cloned
        cloneable_forms = DynamicForm.objects.filter(
            form_type='global',
        ).exclude(
            id__in=DynamicForm.objects.filter(
                created_by=request.user,
                original_form__isnull=False
            ).values_list('original_form_id', flat=True)
        )

        serializer = self.get_serializer(cloneable_forms, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def clone(self, request, pk=None):
        """Clone a global form to create a private version."""
        global_form = self.get_object()
        new_title = request.data.get('title')

        try:
            cloned_form = DynamicFormService.clone_dynamic_form(
                global_form, request.user, new_title
            )
            serializer = self.get_serializer(cloned_form)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except DjangoValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class FormFieldViewSet(
    ActionSerializerMixin,
    UniversalStateQuerysetMixin,
    viewsets.ModelViewSet
):
    """ViewSet for managing form fields."""
    queryset = FormField.objects.all()
    serializer_class = FormFieldSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['form', 'field_type', 'is_required']
    ordering_fields = ['order', 'name']
    ordering = ['form', 'order', 'name']


class AppointmentTypeFormConfigViewSet(viewsets.ViewSet):
    """ViewSet for getting form configurations by appointment type."""
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """Get form configuration for a specific appointment type."""
        appointment_type_id = request.query_params.get('appointment_type_id')

        if not appointment_type_id:
            msg = ResponseMessages.AppointmentTypeFormConfig.APPOINTMENT_TYPE_ID_REQUIRED
            return Response(
                {'error': msg}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            appointment_type_id = int(appointment_type_id)
        except ValueError:
            msg = ResponseMessages.AppointmentTypeFormConfig.APPOINTMENT_TYPE_ID_MUST_BE_INTEGER
            return Response({'error': msg}, status=status.HTTP_400_BAD_REQUEST)

        # Use business logic service to get form configuration
        forms = DynamicFormService.get_forms_by_appointment_type(
            appointment_type_id, request.user
        )
        return Response({
            'appointment_type_id': appointment_type_id,
            'forms': [DynamicFormSerializer(form).data for form in forms]
        })

    @action(detail=False, methods=['get'], url_path='(?P<appointment_type_id>[^/.]+)')
    def get_forms_by_type(self, request, appointment_type_id=None):
        """Get forms for a specific appointment type via URL parameter."""
        if not appointment_type_id:
            msg = ResponseMessages.AppointmentTypeFormConfig.APPOINTMENT_TYPE_ID_REQUIRED
            return Response(
                {'error': msg}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            appointment_type_id = int(appointment_type_id)
        except ValueError:
            msg = ResponseMessages.AppointmentTypeFormConfig.APPOINTMENT_TYPE_ID_MUST_BE_INTEGER
            return Response(
                {'error': msg}, status=status.HTTP_400_BAD_REQUEST
            )

        # Use business logic service to get form configuration
        forms = DynamicFormService.get_forms_by_appointment_type(
            appointment_type_id, request.user
        )
        return Response({
            'appointment_type_id': appointment_type_id,
            'forms': [DynamicFormSerializer(form).data for form in forms]
        })
