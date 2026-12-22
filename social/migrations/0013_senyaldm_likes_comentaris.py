from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("social", "0012_senyaldm_per_dia"),
    ]

    operations = [
        migrations.AddField(
            model_name="senyaldm",
            name="likes",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="senyaldm",
            name="comentaris",
            field=models.PositiveIntegerField(default=0),
        ),
    ]
