"""`autoritzar_instagram` must ask for every permission the token needs.

# Spec: docs/architecture/social.md
"""

from io import StringIO
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError


def test_la_url_demana_tots_els_permisos_que_fem_servir(settings):
    """Reauthorising through the command once asked for publish only:
    the new token would have lost insights, and Meta answers a read
    without its scope with an empty list instead of an error."""
    settings.INSTAGRAM_APP_ID = "app"
    settings.INSTAGRAM_APP_SECRET = "secret"
    out = StringIO()
    with patch("builtins.input", return_value=""), pytest.raises(CommandError):
        call_command("autoritzar_instagram", stdout=out)
    url = next(
        line for line in out.getvalue().splitlines() if "oauth/authorize" in line
    )
    for permis in (
        "content_publish",
        "manage_insights",
        "manage_messages",
        "manage_comments",
    ):
        assert f"instagram_business_{permis}" in url
