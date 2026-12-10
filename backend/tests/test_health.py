from unittest.mock import patch

import pytest
from django.db import OperationalError


@pytest.mark.django_db
def test_health_ok_quand_la_base_repond(client):
    response = client.get("/api/health/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_503_quand_la_base_est_injoignable(client):
    # Pas de @django_db : pytest-django bloque l'accès réel à la base,
    # donc ce test prouve que la vue ne touche que la connexion simulée.
    with patch("tracker.views.connection") as connection:
        connection.cursor.side_effect = OperationalError("connection refused")
        response = client.get("/api/health/")

    assert response.status_code == 503
    assert response.json() == {"status": "error", "database": "error"}
