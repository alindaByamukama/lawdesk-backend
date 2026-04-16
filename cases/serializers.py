from rest_framework import serializers
from .models import Client, CaseFile, Note
from datetime import date


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['id', 'name', 'phone', 'email', 'address', 'created_at']
        read_only_fields = ['id', 'created_at']


class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ['id', 'author', 'body', 'created_at']
        read_only_fields = ['id', 'created_at', 'author']

    def get_author(self, obj):
        user = obj.author
        return {'id': user.id, 'username': getattr(user, 'username', None)}


class CaseListSerializer(serializers.ModelSerializer):
    client = ClientSerializer(read_only=True)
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
        fields = ['id', 'client', 'case_number', 'court', 'status',
                  'next_hearing_date', 'created_at', 'last_note']
        read_only_fields = ['created_at']

    def get_last_note(self, obj):
        note = obj.notes.order_by('-created_at').first()
        return {'id': note.id, 'body': note.body,
                'created_at': note.created_at} if note else None


class CaseCreateSerializer(serializers.ModelSerializer):
    client_id = serializers.PrimaryKeyRelatedField(
        queryset=Client.objects.all(),
        source='client',
        write_only=True
    )
    client = ClientSerializer(read_only=True)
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
    status = serializers.ChoiceField(
        required=False,
        choices=["OPEN", "ADJOURNED", "CLOSED", "PENDING"]
    )

    def validate_status(self, v):
        aliases = {"pending": "PENDING", "open": "OPEN",
                   "adjourned": "ADJOURNED", "closed": "CLOSED"}
        return aliases.get(v.strip().lower(), v.strip().upper())

    def validate_next_hearing_date(self, value):
        if value and value.date() < date.today():
            raise serializers.ValidationError(
                "Next hearing date must be in the future.")
        return value

    class Meta:
        model = CaseFile
        fields = ['client_id', 'client', 'case_number', 'court',
                  'status', 'next_hearing_date']