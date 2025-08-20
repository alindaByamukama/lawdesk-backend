from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from datetime import date, timedelta
from cases.models import CaseFile, Note

class Command(BaseCommand):
    help = 'Seed demo data for the application - cases and notes'

    def handle(self, *args, **options):
        user_model = get_user_model()
        user = user_model.objects.first()
        if not user:
            self.stderr.write('No user found. Please run `createsuperuser` first.')
            return

        c1, _ = CaseFile.objects.get_or_create(
            owner=user, case_number='LD-001',
            defaults=dict(
                client_name="B. Namusoke", 
                court="Makindye", 
                status="OPEN",
                next_hearing_date=date.today()+timedelta(days=7))
        )
        Note.objects.get_or_create(case=c1, author=user, body='Filed plaint; awaiting hearing date')

        c2, _ = CaseFile.objects.get_or_create(
            owner=user, case_number='LD-002',
            defaults=dict(
                client_name='B. Namusoke', 
                court='Nsangi', 
                status="ADJOURNED",
                next_hearing_date=date.today()+timedelta(days=14))
        )
        Note.objects.get_or_create(case=c2, author=user, body='Adjourned due to counsel absence')

        self.stdout.write(self.style.SUCCESS(f'Seeded cases: {c1.id}, {c2.id}'))