"""R96 fix (lead, 23 Dec 2026): fines removed with installer v76 did not come off the vouchers. This puts them right
once: a removed fine that was already billed comes off the Payable of its voucher and of the student's later
vouchers; the voucher the fine was for no longer shows the surcharge. Family vouchers are made again by themselves
the next time vouchers are made or changed."""

from decimal import Decimal

from django.db import migrations

ZERO = Decimal("0")


def repair(apps, schema_editor):
    Charge = apps.get_model("fees", "Charge")
    Voucher = apps.get_model("fees", "Voucher")
    removed = Charge.objects.filter(source="fine", is_cancelled=True, cancel_reason__startswith="Fine removed:")
    for charge in removed:
        if charge.voucher_id:
            for v in Voucher.objects.filter(student_id=charge.student_id, pk__gte=charge.voucher_id).exclude(
                status="cancelled"
            ):
                if v.pk == charge.voucher_id:
                    v.current = max(v.current - charge.amount, ZERO)
                else:
                    v.arrears = max(v.arrears - charge.amount, ZERO)
                v.payable = max(v.payable - charge.amount, ZERO)
                v.save(update_fields=["current", "arrears", "payable"])
        if charge.fine_for_id:
            Voucher.objects.filter(pk=charge.fine_for_id).update(late_fine=ZERO)


class Migration(migrations.Migration):
    dependencies = [("fees", "0015_round96_fine_permission_one_page")]
    operations = [migrations.RunPython(repair, migrations.RunPython.noop)]
