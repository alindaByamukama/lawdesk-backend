from django.urls import path
from .views import (
    ClientListCreateView, ClientDetailView,
    CaseListCreateView, CaseNoteCreateView, CaseDetailView,
    CaseNoteListView, CaseStatusUpdateView, CaseQuickNoteView,
    NoteDetailView
)

urlpatterns = [
    path('clients/', ClientListCreateView.as_view(), name='client-list-create'),
    path('clients/<int:pk>/', ClientDetailView.as_view(), name='client-detail'),
    path('cases/', CaseListCreateView.as_view(), name='case-list-create'),
    path('cases/<int:pk>/', CaseDetailView.as_view(), name='case-detail'),
    path('cases/<int:pk>/notes/', CaseNoteCreateView.as_view(), name='case-note-create'),
    path('cases/<int:pk>/notes/list/', CaseNoteListView.as_view(), name='case-note-list'),
    path('cases/<int:pk>/status/', CaseStatusUpdateView.as_view(), name='case-status-update'),
    path('cases/<int:pk>/quick_note/', CaseQuickNoteView.as_view(), name='case-quick-note'),
    path('notes/<int:pk>/', NoteDetailView.as_view(), name='note-detail'),
]