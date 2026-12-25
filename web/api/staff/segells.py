"""Staff: record labels by how many of their artists chart.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.request import Request
from rest_framework.response import Response

from ranking.resum_segell import segells
from web.api.staff._common import IsStaff


@api_view(["GET"])
@permission_classes([IsStaff])
def segells_list(request: Request) -> Response:
    """Labels with two or more artists, most charted this year first."""
    year = int(request.GET.get("any") or timezone.localdate().year)
    return Response({"any": year, "results": segells(year)})
