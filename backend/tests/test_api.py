from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app.collectors import pncp
from app.main import app
from app.services.procurement import classify

NOW = datetime(2026, 11, 9, 14, 0, tzinfo=timezone.utc)


def rec(control, obj, deadline="2027-01-10T10:00:00", evidence="confirmada_api_oficial", modality="6"):
    cnpj = control[:14]
    item = {"company_name": "ORGAO " + cnpj, "cnpj": cnpj, "city": "Manaus", "state": "AM", "object": obj, "complement": "",
            "title": obj, "control": control, "year": "2026", "sequential": "1", "modality_id": modality,
            "modality_name": "Pregão - Eletrônico", "situation": "Divulgada no PNCP", "published": "2026-11-01",
            "deadline": deadline, "estimated_value": 150000.0, "origin_url": None,
            "url": f"https://pncp.gov.br/app/editais/{cnpj}/2026/1", "evidence_level": evidence, "matched_terms": ["x"]}
    item.update(classify(item, NOW))
    return item


def fake_batch(**_):
    return {"records": [
        rec("11111111000111-1-000001/2026", "serviços de cobrança extrajudicial"),
        rec("22222222000122-1-000001/2026", "recuperação de créditos previdenciários (assessoria tributária)"),
        rec("33333333000133-1-000001/2026", "cobrança automática de pedágios"),
    ], "pages_read": 3, "confirmed": 3, "errors": []}


def test_health_and_summary():
    with TestClient(app) as c:
        assert c.get("/api/health").json()["status"] == "ok"
        s = c.get("/api/dashboard/summary").json()
        assert {"proven", "to_confirm", "open_procurements"} <= s.keys()


def test_capture_classifies_stores_and_deduplicates(monkeypatch):
    monkeypatch.setattr(pncp, "search_opportunities", fake_batch)
    with TestClient(app) as c:
        r = c.post("/api/capture/pncp").json()
        assert (r["created"], r["discarded"], r["proven"], r["to_confirm"]) == (2, 1, 1, 1)
        assert r["discarded_samples"][0]["objeto"].startswith("cobrança automática")
        again = c.post("/api/capture/pncp").json()
        assert again["created"] == 0 and again["updated"] == 2
        proven = c.get("/api/opportunities", params={"signal": "oportunidade_comprovada"}).json()
        assert len(proven) == 1 and proven[0]["relevance"] == "alta" and proven[0]["deadline"]
        assert "Aderência: alta" in proven[0]["evidence"]
        # agentes não podem rebaixar/alterar a pontuação do edital
        before = proven[0]["score"]
        after = c.post(f"/api/agents/run/{proven[0]['id']}").json()
        assert after["opportunity"]["score"] == before and after["opportunity"]["status"] == "qualified"
        runs = c.get("/api/capture/runs").json()
        assert runs[0]["status"] == "completed"


def test_capture_total_failure_returns_502(monkeypatch):
    down = lambda **_: {"records": [], "pages_read": 0, "confirmed": 0, "errors": ["RemoteProtocolError"]}
    monkeypatch.setattr(pncp, "search_opportunities", down)
    monkeypatch.setattr(pncp, "scan_publications", down)  # busca e contingência fora do ar
    with TestClient(app) as c:
        assert c.post("/api/capture/pncp").status_code == 502
        assert c.get("/api/capture/runs").json()[0]["status"] == "failed"


def test_capture_rejects_overlap(monkeypatch):
    from app.db.database import SessionLocal
    from app.db.models import CaptureRun

    db = SessionLocal()
    active = CaptureRun(source_name="PNCP — varredura", status="running",
                        started_at=datetime.now(timezone.utc))
    db.add(active); db.commit(); active_id = active.id; db.close()
    try:
        with TestClient(app) as c:
            response = c.post("/api/capture/pncp", params={"time_budget_seconds": 30})
            assert response.status_code == 409
    finally:
        db = SessionLocal(); row = db.get(CaptureRun, active_id); row.status = "failed"; db.commit(); db.close()


def test_capture_closes_interrupted_stale_run(monkeypatch):
    from app.db.database import SessionLocal
    from app.db.models import CaptureRun

    monkeypatch.setattr(pncp, "search_opportunities", fake_batch)
    db = SessionLocal()
    stale = CaptureRun(source_name="PNCP — varredura", status="running",
                       started_at=datetime.now(timezone.utc) - timedelta(minutes=20))
    db.add(stale); db.commit(); stale_id = stale.id; db.close()
    with TestClient(app) as c:
        response = c.post("/api/capture/pncp", params={"time_budget_seconds": 30})
        assert response.status_code == 200
    db = SessionLocal(); stale = db.get(CaptureRun, stale_id)
    assert stale.status == "failed" and stale.finished_at is not None
    assert "interrompida" in stale.message
    db.close()


def test_record_reclassified_as_discard_leaves_dashboard(monkeypatch):
    first = rec("44444444000144-1-000001/2026", "serviços de cobrança extrajudicial")
    monkeypatch.setattr(pncp, "search_opportunities", lambda **_: {"records": [first], "pages_read": 1, "confirmed": 1, "errors": []})
    with TestClient(app) as c:
        c.post("/api/capture/pncp")
        before = c.get("/api/dashboard/summary").json()["proven"]
        later = rec("44444444000144-1-000001/2026", "leitura informatizada de hidrômetros e entrega de faturas")
        monkeypatch.setattr(pncp, "search_opportunities", lambda **_: {"records": [later], "pages_read": 1, "confirmed": 1, "errors": []})
        c.post("/api/capture/pncp")
        assert c.get("/api/dashboard/summary").json()["proven"] == before - 1
        assert len(c.get("/api/opportunities", params={"status": "discarded"}).json()) >= 1


def test_cnpj_lookup_enrich_and_prospects(monkeypatch):
    from app.collectors import cnpj_api
    from app.db.database import SessionLocal
    from app.db.models import Company

    data = {"cnpj": "05156977000116", "razao_social": "EXEMPLO FOMENTO LTDA", "nome_fantasia": "EXEMPLO",
            "cnae_principal": "6491300", "cnae_descricao": "Factoring", "cnaes_secundarios": [],
            "situacao_cadastral": "ATIVA", "porte": "DEMAIS", "natureza_juridica": "LTDA", "municipio": "MARINGA",
            "uf": "PR", "capital_social": 150000.0, "data_inicio_atividade": "2002-07-01", "matriz": True,
            "opcao_mei": False, "source": "BrasilAPI"}
    monkeypatch.setattr(cnpj_api, "lookup", lambda c: dict(data))
    with TestClient(app) as c:
        r = c.get("/api/cnpj/05156977000116").json()
        assert r["cnpj_formatted"] == "05.156.977/0001-16" and r["target_profile"] == "credito_fomento"
        db = SessionLocal(); comp = Company(name="Sem dados", cnpj="05156977000116"); db.add(comp); db.commit(); cid = comp.id; db.close()
        e = c.post(f"/api/companies/{cid}/enrich").json()
        assert e["name"] == "EXEMPLO FOMENTO LTDA" and e["target_profile"] == "credito_fomento" and e["company_size"] == "DEMAIS"
        assert any(p["id"] == cid for p in c.get("/api/prospects", params={"segment": "credito_fomento", "uf": "PR"}).json())
        assert c.get("/api/dashboard/summary").json()["prospects"] >= 1
        assert {s["key"] for s in c.get("/api/segments").json()} >= {"atacado", "credito_fomento"}

        def boom(_):
            raise cnpj_api.CNPJUnavailable("x")
        monkeypatch.setattr(cnpj_api, "lookup", boom)
        assert c.get("/api/cnpj/05156977000116").status_code == 502


def test_capture_jobs_flags_competitor_and_closes_missing(monkeypatch):
    from app.collectors import cnpj_api, jobboards
    from app.services.jobs import classify_job
    board = {"provider": "greenhouse", "token": "acme", "company_name": "Acme Cobranças"}
    def rec(i, title):
        return {**classify_job(title, location="São Paulo, SP"), "source_key": f"job:greenhouse:acme:{i}", "provider": "greenhouse",
                "board": board, "company_name": "Acme Cobranças", "cnpj": "11222333000181", "title": title,
                "location": "São Paulo, SP", "description": "x", "url": f"https://x/{i}", "published": None}
    first = {"records": [rec(1, "Analista de Cobrança"), rec(2, "Supervisor de Cobrança")], "boards_configured": 1,
             "boards_fetched": ["job:greenhouse:acme:"], "jobs_read": 2, "discarded_samples": [], "errors": []}
    monkeypatch.setattr(jobboards, "fetch_job_opportunities", lambda: first)
    monkeypatch.setattr(cnpj_api, "lookup", lambda c: {"cnpj": c, "razao_social": "ACME COBRANCAS LTDA", "cnae_principal": "8291100",
                                                         "cnae_descricao": "Atividades de cobranças", "source": "BrasilAPI"})
    with TestClient(app) as c:
        r = c.post("/api/capture/jobs").json()
        assert r["created"] == 2 and r["competitors"] == 2
        jobs = [o for o in c.get("/api/opportunities", params={"kind": "hiring"}).json() if o["source_key"] and o["source_key"].startswith("job:greenhouse:acme")]
        assert all(o["opportunity_class"] == "concorrente" and o["score"] == 0 for o in jobs)
        second = {**first, "records": [rec(1, "Analista de Cobrança")]}
        monkeypatch.setattr(jobboards, "fetch_job_opportunities", lambda: second)
        assert c.post("/api/capture/jobs").json()["closed"] == 1
        assert c.get("/api/prospects", params={"cnae": "8291"}).json() == []  # concorrentes fora da prospecção


def test_sources_catalog_is_consistent():
    import json, re
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    data = json.loads((root / "config" / "sources.json").read_text(encoding="utf-8"))
    doc = (root / "docs" / "fontes.md").read_text(encoding="utf-8")
    for s in data["sources"]:
        assert s["category"] in ("integrada", "consultada", "planejada")
        assert s["name"] in doc
        if s.get("url"):
            assert "utm_" not in s["url"]
        if s["category"] == "planejada":
            assert "NÃO conectada" in s["status"] or "manual" in s["status"]
    with TestClient(app) as c:
        r = c.get("/api/sources", params={"category": "integrada"}).json()
        assert r["sources"] and all(s["category"] == "integrada" for s in r["sources"])
        assert r["job_boards_configured"] >= 1


def test_market_datajud_snapshot(monkeypatch):
    from app.collectors import datajud
    fake = {"fonte": "DataJud", "tribunal": "TJRR", "uf": "RR", "periodo": {"inicio": "2025-11-01", "fim": "2026-11-09"},
            "total_processos": 10, "classes": [], "assuntos": [], "tipos_de_inadimplencia": [], "assuntos_nao_classificados": [],
            "municipios": [], "limites": []}
    monkeypatch.setattr(datajud, "market_map", lambda uf, months: dict(fake))
    with TestClient(app) as c:
        assert c.get("/api/market/datajud", params={"uf": "RR"}).status_code == 404
        assert c.post("/api/market/datajud", params={"uf": "RR"}).json()["total_processos"] == 10
        assert c.get("/api/market/datajud", params={"uf": "RR"}).json()["tribunal"] == "TJRR"
        assert any(d["key"] == "mensalidades" for d in c.get("/api/debt-types").json())


def test_pncp_falls_back_to_official_api_when_search_is_down(monkeypatch):
    monkeypatch.setattr(pncp, "search_opportunities", lambda **_: {"records": [], "pages_read": 0, "confirmed": 0, "errors": ["busca: RemoteProtocolError"]})
    monkeypatch.setattr(pncp, "scan_publications", lambda **_: {"records": [rec("77777777000177-1-000001/2026", "serviços de cobrança extrajudicial")],
                                                                 "pages_read": 6, "confirmed": 1, "errors": []})
    with TestClient(app) as c:
        r = c.post("/api/capture/pncp").json()
        assert r["fallback"] is True and r["created"] == 1 and "contingência" in r["mode"]


def test_pncp_fallback_uses_only_remaining_time_budget(monkeypatch):
    import app.api.routes as routes

    clock = iter([100.0, 125.0])
    monkeypatch.setattr(routes, "monotonic", lambda: next(clock))
    monkeypatch.setattr(pncp, "search_opportunities", lambda **_: {
        "records": [], "pages_read": 0, "confirmed": 0,
        "errors": ["busca: RemoteProtocolError"],
    })

    def scan(**kwargs):
        assert kwargs["time_budget_seconds"] == 5.0
        return {"records": [rec("88888888000188-1-000001/2026",
                                "serviços de cobrança extrajudicial")],
                "pages_read": 6, "confirmed": 1, "errors": []}

    monkeypatch.setattr(pncp, "scan_publications", scan)
    with TestClient(app) as c:
        response = c.post("/api/capture/pncp", params={"time_budget_seconds": 30})
        assert response.status_code == 200
        assert response.json()["fallback"] is True


def test_pncp_term_group_limits_search_without_hiding_coverage(monkeypatch):
    captured = {}

    def search(**kwargs):
        captured.update(kwargs)
        return {"records": [], "pages_read": 1, "confirmed": 0, "errors": [],
                "elapsed_seconds": 1.0, "time_budget_exhausted": False}

    monkeypatch.setattr(pncp, "search_opportunities", search)
    with TestClient(app) as c:
        response = c.post("/api/capture/pncp", params={"term_group": 1})

    assert response.status_code == 200
    assert captured["terms"] == pncp.DEFAULT_TERMS[1::2]
    assert response.json()["term_group"] == 1
    assert response.json()["term_count"] == 5
    assert "cobertura em 48h" in response.json()["message"]


def test_agents_error_returns_reason(monkeypatch):
    import app.api.routes as routes
    def boom(db, o):
        raise RuntimeError("database is locked")
    monkeypatch.setattr(routes, "run_pipeline", boom)
    with TestClient(app) as c:
        oid = c.get("/api/opportunities").json()[0]["id"]
        r = c.post(f"/api/agents/run/{oid}")
        assert r.status_code == 500 and "database is locked" in r.json()["detail"]


def test_opportunities_filter_keywords_and_freelance():
    from app.db.database import SessionLocal, ensure_schema
    from app.db.models import Company, Opportunity

    ensure_schema()
    with SessionLocal() as db:
        company = Company(name="FILTRO FREELA TESTE")
        db.add(company); db.flush()
        rows = [
            Opportunity(company_id=company.id, kind="hiring", title="Freelancer de cobrança",
                        description="Projeto freelance para cobrança B2B e recuperação de crédito",
                        evidence="vaga publicada", source_name="teste", source_key="kw-freela-1",
                        status="review", score=50),
            Opportunity(company_id=company.id, kind="hiring", title="Analista de cobrança",
                        description="Vaga efetiva CLT para cobrança B2B",
                        evidence="vaga publicada", source_name="teste", source_key="kw-clt-1",
                        status="review", score=50),
            Opportunity(company_id=company.id, kind="hiring", title="Analista de cobrança com autonomia",
                        description="Vaga efetiva CLT; exige autonomia e gestão autônoma do tempo",
                        evidence="vaga publicada", source_name="teste", source_key="kw-clt-autonomia-1",
                        status="review", score=50),
            Opportunity(company_id=company.id, kind="hiring", title="Profissional autônomo de cobrança",
                        description="Contratação de profissional autônomo para cobrança B2B",
                        evidence="vaga publicada", source_name="teste", source_key="kw-autonomo-1",
                        status="review", score=50),
            Opportunity(company_id=company.id, kind="hiring", title="Freelancer de design",
                        description="Projeto freelance para design gráfico",
                        evidence="vaga publicada", source_name="teste", source_key="kw-design-1",
                        status="review", score=50),
        ]
        db.add_all(rows); db.commit(); cid = company.id

    try:
        with TestClient(app) as client:
            keyword = client.get("/api/opportunities", params={"kind": "hiring", "keywords": "cobrança"}).json()
            titles = {x["title"] for x in keyword if x["company_name"] == "FILTRO FREELA TESTE"}
            assert titles == {"Freelancer de cobrança", "Analista de cobrança",
                              "Analista de cobrança com autonomia", "Profissional autônomo de cobrança"}
            autonomy = next(x for x in keyword if x["title"] == "Analista de cobrança com autonomia")
            assert autonomy["work_mode"] is None

            only_freela = client.get("/api/opportunities", params={
                "kind": "hiring", "keywords": "cobrança", "freelance_only": True
            }).json()
            titles = {x["title"] for x in only_freela if x["company_name"] == "FILTRO FREELA TESTE"}
            assert titles == {"Freelancer de cobrança", "Profissional autônomo de cobrança"}
            assert next(x for x in only_freela if x["company_name"] == "FILTRO FREELA TESTE")["work_mode"] == "freelance"

            multi = client.get("/api/opportunities", params={
                "kind": "hiring", "keywords": "cobrança B2B", "freelance_only": True
            }).json()
            titles = {x["title"] for x in multi if x["company_name"] == "FILTRO FREELA TESTE"}
            assert titles == {"Freelancer de cobrança", "Profissional autônomo de cobrança"}
    finally:
        with SessionLocal() as db:
            db.query(Opportunity).filter(Opportunity.source_key.in_([
                "kw-freela-1", "kw-clt-1", "kw-clt-autonomia-1", "kw-autonomo-1", "kw-design-1",
            ])).delete(synchronize_session=False)
            db.query(Company).filter_by(id=cid).delete()
            db.commit()
