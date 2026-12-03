# Step 2 of 2 of dropping the retired Last.fm data (ADR-0018).
#
# 0107 made the models forget these columns and this table; here they
# leave the database. Irreversible. Every row was copied first to
# /home/topquaranta/backups/lastfm-retirat-20261203/ on the server.
#
# PostgreSQL only: the SQLite test database keeps the orphan (nullable)
# columns, which nothing reads. ponytail: no SQLite path — it cannot
# DROP an indexed column without a table rebuild, and the test DB is
# thrown away after every run.

from django.db import migrations

SQL = """
DROP TABLE IF EXISTS music_artistalastfmalias;
ALTER TABLE music_artista
    DROP COLUMN IF EXISTS lastfm_nom,
    DROP COLUMN IF EXISTS lastfm_te_scrobbles,
    DROP COLUMN IF EXISTS lastfm_url,
    DROP COLUMN IF EXISTS lastfm_listeners,
    DROP COLUMN IF EXISTS lastfm_playcount_total,
    DROP COLUMN IF EXISTS lastfm_ontour,
    DROP COLUMN IF EXISTS lastfm_last_sync,
    DROP COLUMN IF EXISTS lastfm_bio_published;
ALTER TABLE music_canco
    DROP COLUMN IF EXISTS lastfm_nom,
    DROP COLUMN IF EXISTS lastfm_confirmed;
"""


def esborrar(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(SQL)


class Migration(migrations.Migration):

    dependencies = [
        ("music", "0107_lastfm_fora_de_l_estat"),
    ]

    operations = [
        migrations.RunPython(esborrar, migrations.RunPython.noop),
    ]
