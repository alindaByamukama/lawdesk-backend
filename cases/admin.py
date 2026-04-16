from django.contrib import admin
from .models import Client, CaseFile, Note


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'phone', 'email', 'created_at')
    search_fields = ('name', 'email', 'phone')
    ordering = ('name',)


@admin.register(CaseFile)
class CaseFileAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'case_number', 'court', 'status', 'next_hearing_date', 'created_at')
    search_fields = ('client__name', 'case_number', 'court')
    list_filter = ('status', 'next_hearing_date')
    ordering = ('-created_at',)


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'case', 'author', 'created_at')
    search_fields = ('case__client__name', 'author__username', 'body')
    list_filter = ('created_at',)
    ordering = ('-created_at',)