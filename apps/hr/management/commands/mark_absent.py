"""R74 (lead, 15 Dec 2026): staff on the attendance machine with no In by the first bell + 30 minutes are marked
Absent for today (an In that comes later turns it back). The Windows copy runs this every 5 minutes."""

from django.core.management.base import BaseCommand

from apps.hr.services import mark_absent_now
from apps.organisation.models import Branch


class Command(BaseCommand):
    help = "Mark staff with no In by the first bell + the set minutes as Absent for today."

    def handle(self, *args, **options):
        for branch in Branch.objects.all():
            n = mark_absent_now(branch)
            if n:
                self.stdout.write(f"{branch}: {n} marked")
