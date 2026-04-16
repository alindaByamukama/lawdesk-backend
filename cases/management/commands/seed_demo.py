from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from datetime import timedelta
from django.utils import timezone
from cases.models import Client, CaseFile, Note


class Command(BaseCommand):
    help = 'Seed demo data — clients, cases and notes'

    def handle(self, *args, **options):
        User = get_user_model()
        user = User.objects.first()
        if not user:
            self.stderr.write('No user found. Please run `createsuperuser` first.')
            return

        # Clients
        namusoke, _ = Client.objects.get_or_create(
            owner=user, name='B. Namusoke',
            defaults=dict(phone='0772000000', email='namusoke@email.com',
                          address='Kampala, Uganda')
        )
        kiggundu, _ = Client.objects.get_or_create(
            owner=user, name='A. Kiggundu',
            defaults=dict(phone='0753000000', address='Entebbe, Uganda')
        )

        # Cases
        c1, _ = CaseFile.objects.get_or_create(
            owner=user, case_number='LD-001',
            defaults=dict(client=namusoke, court='Makindye Magistrates Court',
                          status='OPEN',
                          next_hearing_date=timezone.now() + timedelta(days=7))
        )
        Note.objects.get_or_create(
            case=c1, author=user,
            body='Filed plaint; awaiting hearing date'
        )

        c2, _ = CaseFile.objects.get_or_create(
            owner=user, case_number='LD-002',
            defaults=dict(client=namusoke, court='Nsangi Magistrates Court',
                          status='ADJOURNED',
                          next_hearing_date=timezone.now() + timedelta(days=14))
        )
        Note.objects.get_or_create(
            case=c2, author=user,
            body='Adjourned due to counsel absence'
        )

        c3, _ = CaseFile.objects.get_or_create(
            owner=user, case_number='LD-003',
            defaults=dict(client=kiggundu, court='High Court Civil Division',
                          status='OPEN',
                          next_hearing_date=timezone.now() + timedelta(days=21))
        )
        Note.objects.get_or_create(
            case=c3, author=user,
            body='Initial consultation done. Client to provide land title documents.'
        )

        self.stdout.write(self.style.SUCCESS(
            f'Seeded clients: {namusoke.id}, {kiggundu.id} — '
            f'cases: {c1.id}, {c2.id}, {c3.id}'
        ))