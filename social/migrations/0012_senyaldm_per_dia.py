import datetime

import django.db.models.deletion
from django.db import migrations, models

# The only rows that exist came from the 2026-11-20 export; the ones with
# no date had nothing but reactions to our own messages.
DIA_EXPORTACIO = datetime.date(2026, 11, 20)


def omple_data(apps, schema_editor):
    apps.get_model("social", "SenyalDM").objects.filter(data__isnull=True).update(
        data=DIA_EXPORTACIO
    )


class Migration(migrations.Migration):
    dependencies = [
        ("music", "__first__"),
        ("social", "0011_senyaldm"),
    ]

    operations = [
        migrations.RenameField(model_name="senyaldm", old_name="ultim", new_name="data"),
        migrations.RunPython(omple_data, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="senyaldm",
            name="data",
            field=models.DateField(db_index=True),
        ),
        migrations.AlterField(
            model_name="senyaldm",
            name="artista",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="senyals_dm",
                to="music.artista",
            ),
        ),
        migrations.AddConstraint(
            model_name="senyaldm",
            constraint=models.UniqueConstraint(
                fields=("artista", "data"), name="senyaldm_uniq_artista_data"
            ),
        ),
    ]
