"""Lead (23 Dec 2026): short names on the voucher and in the fee tables — SVW, AC, GE, Other."""

from django.db import migrations

SHORT = {"summer_work": "SVW", "ac": "AC", "general": "GE", "generator": "GE", "others": "Other"}
OLD = {"summer_work": "S.V.W.", "ac": "AC", "general": "Gen. Exp.", "generator": "Generator", "others": "Others"}


def shorten(apps, schema_editor):
    FeeHead = apps.get_model("fees", "FeeHead")
    for code, short in SHORT.items():
        FeeHead.objects.filter(code=code).update(short_name=short)


def back(apps, schema_editor):
    FeeHead = apps.get_model("fees", "FeeHead")
    for code, short in OLD.items():
        FeeHead.objects.filter(code=code).update(short_name=short)


class Migration(migrations.Migration):
    dependencies = [("fees", "0017_annual_increment")]

    operations = [migrations.RunPython(shorten, back)]
