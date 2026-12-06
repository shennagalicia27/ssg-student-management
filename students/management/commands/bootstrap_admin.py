import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Create the initial online admin account from deployment environment variables.'

    def handle(self, *args, **options):
        username = os.environ.get('DJANGO_SUPERUSER_USERNAME', '').strip()
        if not username:
            self.stdout.write('Admin bootstrap skipped: DJANGO_SUPERUSER_USERNAME is not set.')
            return

        user_model = get_user_model()
        if user_model._default_manager.filter(**{user_model.USERNAME_FIELD: username}).exists():
            self.stdout.write(f'Admin bootstrap skipped: account "{username}" already exists.')
            return

        password = os.environ.get('DJANGO_SUPERUSER_PASSWORD', '')
        if not password:
            raise CommandError('DJANGO_SUPERUSER_PASSWORD must be set when creating the initial admin.')

        email = os.environ.get('DJANGO_SUPERUSER_EMAIL', '').strip()
        user_model._default_manager.db_manager().create_superuser(
            username=username,
            email=email,
            password=password,
        )
        self.stdout.write(self.style.SUCCESS(f'Created the initial admin account "{username}".'))
