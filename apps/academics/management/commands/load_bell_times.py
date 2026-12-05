from django.core.management.base import BaseCommand, CommandError

from apps.academics import bell_presets
from apps.core.rls import unrestricted
from apps.organisation.models import Branch


class Command(BaseCommand):
    help = "Load the school's winter bell times (Monday–Thursday and Friday) into a branch (R41)."

    def add_arguments(self, parser):
        parser.add_argument("branch", help="branch code, e.g. samanabad")

    def handle(self, *args, branch, **options):
        with unrestricted():
            b = Branch.objects.filter(code=branch).first()
            if b is None:
                raise CommandError(f"No branch with code {branch!r}.")
            loaded, kept = bell_presets.load(b)
        self.stdout.write(f"Loaded: {', '.join(loaded) or '—'}")
        if kept:
            self.stdout.write(f"Updated in place (timetables kept): {', '.join(kept)}")
