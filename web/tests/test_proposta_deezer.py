"""A proposal's Deezer field takes what artists actually have: a link.

# Spec: docs/architecture/web.md
"""

from unittest.mock import Mock, patch

import requests

from web.api.compte_views import propostes as P


def test_number_and_profile_url_need_no_network():
    with patch.object(P.requests, "head", side_effect=AssertionError):
        assert P._deezer_id_de(" 189339517 ") == 189339517
        assert (
            P._deezer_id_de("https://www.deezer.com/de/artist/189339517?utm=x")
            == 189339517
        )


def test_share_link_is_resolved_and_other_hosts_are_never_fetched():
    final = Mock(url="https://www.deezer.com/de/artist/189339517?host=1")
    with patch.object(P.requests, "head", return_value=final) as head:
        assert P._deezer_id_de("https://link.deezer.com/s/abc") == 189339517
        assert head.call_count == 1
        assert P._deezer_id_de("https://evil.example/artist-redirect") is None
        assert head.call_count == 1
    assert P._deezer_id_de("no ho sé") is None


def test_only_a_positive_no_from_deezer_rejects_the_id():
    missing = Mock(json=lambda: {"error": {"type": "DataException", "code": 800}})
    found = Mock(json=lambda: {"id": 189339517, "name": "Daveu"})
    with patch.object(P.requests, "get", return_value=missing):
        assert P._deezer_no_existeix(883369978506) is True
    with patch.object(P.requests, "get", return_value=found):
        assert P._deezer_no_existeix(189339517) is False
    with patch.object(P.requests, "get", side_effect=requests.ConnectionError):
        assert P._deezer_no_existeix(189339517) is False
