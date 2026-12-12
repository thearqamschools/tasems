"""R68 (lead, 12 Dec 2026): bell-time rows become one of six types. Names are brought to the type's spelling
(Assembly, Assembly Manual, Circle Time, Break, Dispersal); any other name moves into the note, so nothing is lost.
Timetable lines stay on their rows."""

from django.db import migrations

KNOWN = {"assembly": "Assembly", "assembly manual": "Assembly Manual", "circle time": "Circle Time",
         "break": "Break", "dispersal": "Dispersal"}  # fmt: skip


def forward(apps, schema_editor):
    Period = apps.get_model("academics", "Period")
    for p in Period.objects.all():
        key = " ".join((p.label or "").lower().split())
        if p.is_break:
            label = KNOWN.get(key)
            if label is None:  # another name: the row is a Break, its name goes into the note
                label = "Break"
                if p.label:
                    p.note = (f"{p.label} · {p.note}" if p.note else p.label)[:60]
        else:
            label = ""
            if p.label:  # a named lecture keeps its name in the note
                p.note = (f"{p.label} · {p.note}" if p.note else p.label)[:60]
        if label != p.label:
            p.label = label
            p.save(update_fields=["label", "note"])


class Migration(migrations.Migration):
    dependencies = [("academics", "0015_r60_saturday_periods_week")]
    operations = [migrations.RunPython(forward, migrations.RunPython.noop)]
