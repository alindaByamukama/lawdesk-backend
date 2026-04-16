from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiParameter
from rest_framework import generics, permissions, filters, status
from rest_framework.response import Response
from rest_framework.exceptions import NotFound
from django.shortcuts import get_object_or_404
from .models import Client, CaseFile, Note
from .serializers import ClientSerializer, CaseListSerializer, CaseCreateSerializer, NoteSerializer


class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return getattr(obj, 'owner_id', None) == request.user.id


@extend_schema(tags=["Clients"], summary="List & create clients")
class ClientListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ClientSerializer
    search_fields = ['name', 'phone', 'email']
    ordering_fields = ['name', 'created_at']

    def get_queryset(self):
        return Client.objects.filter(owner=self.request.user).order_by('name')

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


@extend_schema(tags=["Clients"], summary="Retrieve, update or delete a client")
class ClientDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ClientSerializer

    def get_queryset(self):
        return Client.objects.filter(owner=self.request.user)


@extend_schema(
    tags=["Cases"],
    summary="List & create cases",
    description="List your cases (with search/filter/order) or create a new case.",
    parameters=[
        OpenApiParameter(name="search", description="Search client name or case number", required=False, type=str),
        OpenApiParameter(name="status", description="Filter by status (OPEN|ADJOURNED|CLOSED|PENDING)", required=False, type=str),
        OpenApiParameter(name="next_hearing_date__gte", description="Next hearing on/after YYYY-MM-DD", required=False, type=str),
        OpenApiParameter(name="next_hearing_date__lte", description="Next hearing on/before YYYY-MM-DD", required=False, type=str),
        OpenApiParameter(name="ordering", description="Sort by next_hearing_date or created_at", required=False, type=str),
        OpenApiParameter(name="page", description="Page number", required=False, type=int),
        OpenApiParameter(name="page_size", description="Items per page (max 100)", required=False, type=int),
    ],
    examples=[
        OpenApiExample(
            "Create Case",
            request_only=True,
            value={"client_id": 1, "case_number": "LD-002", "court": "Makindye",
                   "status": "OPEN", "next_hearing_date": "2026-10-01"},
        )
    ],
)
class CaseListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CaseListSerializer
    filterset_fields = {'status': ['exact'], 'next_hearing_date': ['gte', 'lte']}
    search_fields = ['client__name', 'case_number']
    ordering_fields = ['next_hearing_date', 'created_at']

    def get_queryset(self):
        return CaseFile.objects.filter(owner=self.request.user).order_by('-id')

    def get_serializer_class(self):
        return CaseCreateSerializer if self.request.method == 'POST' else CaseListSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


@extend_schema(tags=["Cases"], summary="Retrieve a case", responses=CaseListSerializer)
class CaseDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    queryset = CaseFile.objects.all()
    serializer_class = CaseListSerializer

    def get_object(self):
        obj = super().get_object()
        if obj.owner_id != self.request.user.id:
            raise NotFound("Case not found.")
        return obj


@extend_schema(tags=["Notes"], summary="Add a note to a case", request=NoteSerializer,
               responses=NoteSerializer,
               examples=[OpenApiExample("Add Note", request_only=True, value={"body": "Adjourned to 14/10"})])
class CaseNoteCreateView(generics.CreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = NoteSerializer

    def perform_create(self, serializer):
        case = get_object_or_404(CaseFile, pk=self.kwargs['pk'], owner=self.request.user)
        serializer.save(case=case, author=self.request.user)


@extend_schema(tags=["Notes"], summary="List notes for a case", responses=NoteSerializer)
class CaseNoteListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = NoteSerializer

    def get_queryset(self):
        return Note.objects.filter(
            case_id=self.kwargs['pk'],
            case__owner=self.request.user
        ).order_by('-created_at')


@extend_schema(
    tags=["Cases"],
    summary="Update case status",
    description="Patch just the status field. Allowed: OPEN, ADJOURNED, CLOSED, PENDING.",
    examples=[OpenApiExample("Close Case", request_only=True, value={"status": "CLOSED"})],
    responses={"200": {"type": "object", "properties": {"id": {"type": "integer"},
                                                         "status": {"type": "string"}}}},
)
class CaseStatusUpdateView(generics.UpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    queryset = CaseFile.objects.all()
    serializer_class = CaseListSerializer

    def patch(self, request, *args, **kwargs):
        case = self.get_object()
        new_status = request.data.get('status')
        if not new_status:
            return Response({"detail": "Missing status field."}, status=status.HTTP_400_BAD_REQUEST)
        case.status = new_status
        case.save()
        return Response({"id": case.id, "status": case.status})


@extend_schema(tags=['Notes'], summary='Quick note',
               examples=[OpenApiExample("Quick Note", request_only=True, value={"body": "Served summons today"})])
class CaseQuickNoteView(generics.CreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = NoteSerializer

    def perform_create(self, serializer):
        case = get_object_or_404(CaseFile, pk=self.kwargs['pk'], owner=self.request.user)
        serializer.save(case=case, author=self.request.user)


@extend_schema(tags=['Notes'], summary='Note details / edit / delete')
class NoteDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = NoteSerializer

    def get_queryset(self):
        return Note.objects.filter(case__owner=self.request.user)