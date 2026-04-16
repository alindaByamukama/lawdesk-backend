from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Client(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='clients')
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=['name'])]

    def __str__(self):
        return self.name


class CaseFile(models.Model):
    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('CLOSED', 'Closed'),
        ('ADJOURNED', 'Adjourned'),
        ('PENDING', 'Pending'),
    ]
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='case_files')
    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name='cases')
    case_number = models.CharField(max_length=100, blank=True, unique=True, null=True)
    court = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')
    next_hearing_date = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['next_hearing_date']),
        ]

    def __str__(self):
        return f"{self.case_number or 'No number'} — {self.client.name}"


class Note(models.Model):
    case = models.ForeignKey(CaseFile, on_delete=models.CASCADE, related_name='notes')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notes')
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Note on {self.case} by {self.author}"