"""Staff read-only view: the weekly index added up by month.

Reads what `calcular_index` stored; nothing is computed from the signal
here. The rules of the monthly sum live in `ranking/index.py::per_mesos`.

# Spec: docs/architecture/ranking.md
"""

from __future__ import annotations

from rest_framework.decorators import api_view, permission_classes
from rest_framework.request import Request
from rest_framework.response import Response

from ranking.index import per_mesos
from ranking.models import IndexSetmanal
from web.api.staff._common import IsStaff


@api_view(["GET"])
@permission_classes([IsStaff])
def index_mensual(request: Request) -> Response:
    """`{"results": [month, ...]}`, oldest first."""
    return Response({"results": per_mesos(IndexSetmanal.objects.all())})
