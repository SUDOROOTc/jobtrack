import logging

from django.db import DatabaseError, connection
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response

logger = logging.getLogger(__name__)


@api_view(["GET"])
@authentication_classes([])  # endpoint public : utilisé par l'hébergeur et le monitoring
@permission_classes([AllowAny])
def health(request: Request) -> Response:
    """Vérifie que l'API tourne ET que PostgreSQL répond (SELECT 1)."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        # OperationalError (base injoignable) hérite de DatabaseError.
        logger.exception("Health check : la base de données ne répond pas")
        return Response({"status": "error", "database": "error"}, status=503)

    return Response({"status": "ok", "database": "ok"})
