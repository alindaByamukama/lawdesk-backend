from rest_framework import serializers
from .models import CaseFile, Note
from datetime import date

class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ['id', 'author', 'body', 'created_at']
        read_only_fields = ['id', 'created_at', 'author']
    def get_author(self, obj):
        user = obj.author
        return {'id': user.id, 'username': getattr(user, 'username', None)}

class CaseListSerializer(serializers.ModelSerializer):
    last_note = serializers.SerializerMethodField()
    next_hearing_date = serializers.DateTimeField(
        format="%Y-%m-%d",
        input_formats=[
            "%Y-%m-%d",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%dT%H:%M:%S",
        ],
        required=False,
        allow_null=True,
    )

    class Meta:
        model = CaseFile
        fields = ['id', 'client_name', 'case_number', 'court', 'status', 'next_hearing_date', 'created_at', 'last_note']
        read_only_fields = ['created_at']

    def get_last_note(self, obj):
        note = obj.notes.order_by('-created_at').first()
        return {'id': note.id, 'body': note.body, 'created_at': note.created_at} if note else None

class CaseCreateSerializer(serializers.ModelSerializer):
    next_hearing_date = serializers.DateTimeField(
        input_formats=[
            "%Y-%m-%d",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%SZ", 
            "%Y-%m-%dT%H:%M:%S",  
        ],
        required=False,
        allow_null=True,
    )
    status = serializers.ChoiceField(required=False, choices=["OPEN","ADJOURNED","CLOSED","PENDING"])

    def validate_status(self, v):
        aliases = {"pending": "PENDING", "open": "OPEN", "adjourned": "ADJOURNED", "closed": "CLOSED"}
        key = v.strip().upper()
        return aliases.get(v.strip().lower(), key)
    
    def validate_next_hearing_date(self, validator):
        if validator and validator.date() < date.today():
            raise serializers.ValidationError("Next hearing date must be in the future.")
        return validator

    class Meta:
        model = CaseFile
        fields = ['client_name', 'case_number', 'court', 'status', 'next_hearing_date']