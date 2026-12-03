# Step 2 of 2 of dropping the retired Last.fm data (ADR-0018).
#
# 0045 made the models forget `SenyalDiari` and three config knobs; here
# they leave the database. Irreversible. The 652.091 readings are
# archived in /home/topquaranta/archive/senyaldiari-lastfm-2026.csv.gz
# and a restorable dump sits in
# /home/topquaranta/backups/lastfm-retirat-20261203/.
#
# PostgreSQL only — see music 0108 for why.

from django.db import migrations

SQL = """
DROP TABLE IF EXISTS ranking_senyaldiari;
ALTER TABLE ranking_configuracioglobal
    DROP COLUMN IF EXISTS min_escoltes_top,
    DROP COLUMN IF EXISTS youtube_pes_escolta,
    DROP COLUMN IF EXISTS youtube_dies_minims;
"""


def esborrar(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(SQL)


class Migration(migrations.Migration):

    dependencies = [
        ("ranking", "0045_lastfm_fora_de_l_estat"),
    ]

    operations = [
        migrations.RunPython(esborrar, migrations.RunPython.noop),
    ]
