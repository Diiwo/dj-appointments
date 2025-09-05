# ======================================================================
# DYNAMIC FORM RESPONSE VIEWSETS
# ======================================================================
"""
ViewSets for managing dynamic form responses.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from dj_core_utils.presentation.mixins import (
    ActionSerializerMixin,
    UniversalStateQuerysetMixin,
)

from dj_appointments.infrastructure.models import FormResponse

from dj_appointments.presentation.v1.serializers import (
    FormResponseSerializer,
    FormResponseCreateSerializer,
)

from dj_appointments.application.logic.dynamic_form_service import (
    DynamicFormService
)
from dj_appointments.application.logic.appointment_authorization_service import (
    AppointmentAuthorizationService
)
from dj_appointments.application.constants.messages.response_messages import (
    ResponseMessages
)


class FormResponseViewSet(
    ActionSerializerMixin,
    UniversalStateQuerysetMixin,
    viewsets.ModelViewSet
):
    """ViewSet for managing form responses."""
    queryset = FormResponse.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['appointment', 'form']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    serializer_class = FormResponseSerializer
    action_serializer_classes = {
        'create': FormResponseCreateSerializer,
        'update': FormResponseCreateSerializer,
        'partial_update': FormResponseCreateSerializer,
    }

    def get_queryset(self):
        queryset = super().get_queryset()
        return AppointmentAuthorizationService.filter_form_responses_by_user(
            queryset, self.request.user
        )

    def perform_create(self, serializer):
        """Create form response using service."""
        appointment = serializer.validated_data['appointment']
        form = serializer.validated_data['form']
        responses = serializer.validated_data['responses']

        form_response = DynamicFormService.create_form_response_with_validation(
            appointment, form, responses
        )
        serializer.instance = form_response

    @action(detail=False, methods=['get'])
    def by_appointment(self, request):
        """Get form responses by appointment ID."""
        appointment_id = request.query_params.get('appointment_id')

        if not appointment_id:
            msg = ResponseMessages.FormResponse.APPOINTMENT_ID_REQUIRED
            return Response(
                {'error': msg}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            appointment_id = int(appointment_id)
        except ValueError:
            msg = ResponseMessages.FormResponse.APPOINTMENT_ID_MUST_BE_INTEGER
            return Response(
                {'error': msg}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            responses = DynamicFormService.get_form_responses_by_appointment(
                appointment_id, request.user
            )
            serializer = self.get_serializer(responses, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response(
                {'error': str(e)}, status=status.HTTP_400_BAD_REQUEST
            )
