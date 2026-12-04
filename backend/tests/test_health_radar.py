from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.api.routes import radar_diagnostic_codes
from app.db.database import SessionLocal
from app.db.models import CaptureRun
from app.main import app


def test_radar_diagnostic_codes_classify_known_failures():
    message = ("time_budget_exceeded; coverage_limited; HTTP 429; HTTP 503; "
               "RemoteProtocolError; invalid_page_shape")
    assert radar_diagnostic_codes("partial", message) == [
        "time_budget_exceeded",
        "coverage_limited",
        "rate_limited",
        "upstream_server_error",
        "invalid_response",
        "remote_protocol_error",
        "transport_error",
    ]
    assert radar_diagnostic_codes("partial", "falha não classificada") == ["other_partial"]
    assert radar_diagnostic_codes("failed", "") == ["other_failure"]
    assert radar_diagnostic_codes("completed", "coleta concluída") == []


def test_health_exposes_only_sanitized_latest_radar_diagnostic():
    private_marker = "https://interno.example/12345678000190?token=segredo"
    with TestClient(app) as client:
        with SessionLocal() as db:
            run = CaptureRun(
                source_name="PNCP — busca",
                status="partial",
                records_seen=7,
                records_created=2,
                records_skipped=3,
                message=f"busca cobrança: RemoteProtocolError; {private_marker}",
                started_at=datetime(2099, 1, 1, tzinfo=timezone.utc),
                finished_at=datetime(2099, 1, 1, 0, 3, tzinfo=timezone.utc),
            )
            db.add(run)
            db.commit()
            run_id = run.id
        try:
            response = client.get("/api/health")
            assert response.status_code == 200
            radar = response.json()["radar"]
            assert radar == {
                "status": "partial",
                "started_at": "2099-01-01T00:00:00",
                "finished_at": "2099-01-01T00:03:00",
                "records_seen": 7,
                "records_created": 2,
                "records_skipped": 3,
                "diagnostic_codes": ["remote_protocol_error", "transport_error"],
            }
            assert private_marker not in response.text
            assert "12345678000190" not in response.text
            assert "cobrança" not in response.text
        finally:
            with SessionLocal() as db:
                row = db.get(CaptureRun, run_id)
                if row:
                    db.delete(row)
                    db.commit()
