import json

import httpx
import pytest

from app.jobs.institutional_pilot import PilotFailed, load_manifest, run


SHA="a"*40
BASE="https://leadcob.example"
TARGET={"cnpj":"11222333000181","website":"https://example.com",
        "source_url":"https://example.com/institucional",
        "evidence":"CNPJ publicado na página institucional","ownership_reviewed":True}


def test_manifest_is_bounded_validated_and_deduplicated(tmp_path):
    path=tmp_path/"pilot.json"
    path.write_text(json.dumps([TARGET]),encoding="utf-8")
    assert load_manifest(path)==[TARGET]
    path.write_text(json.dumps([TARGET,TARGET]),encoding="utf-8")
    with pytest.raises(PilotFailed,match="inválido ou repetido"):
        load_manifest(path)
    path.write_text(json.dumps([]),encoding="utf-8")
    with pytest.raises(PilotFailed,match="uma a cinco"):
        load_manifest(path)


def test_preview_is_read_only_and_revokes_session():
    confirms=[]
    def handler(request):
        path=request.url.path
        if path=="/api/health": return httpx.Response(200,json={"status":"ok","revision":SHA})
        if path=="/api/auth/login": return httpx.Response(200,json={"authenticated":True,"csrf_token":"csrf"})
        if path=="/api/companies/search":
            return httpx.Response(200,json={"items":[{"id":7,"cnpj":TARGET["cnpj"]}]})
        if path=="/api/contacts" and request.method=="GET":
            return httpx.Response(200,json={"total":0,"items":[]})
        if path=="/api/contacts/reviewed-sites/batch":
            confirms.append(json.loads(request.content)["confirm"])
            return httpx.Response(200,json={"ready":1,"items":[{"status":"ready"}]})
        if path=="/api/auth/logout": return httpx.Response(200,json={"authenticated":False})
        if path=="/api/auth/session": return httpx.Response(200,json={"authenticated":False})
        raise AssertionError((request.method,path))
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        report=run(client,BASE,"owner","secret",SHA,[TARGET])
    assert report["checks_passed"] is True
    assert report["mode"]=="preview" and report["job_id"] is None
    assert confirms==[False]
    assert report["limits"]=={"targets":1,"messages_sent":0,"paid_provider_calls":0,
                              "recurring_jobs_enabled":0}


def test_execute_refreshes_confirms_and_processes_exactly_one_target():
    calls=[]
    contacts=0
    def handler(request):
        nonlocal contacts
        path=request.url.path
        calls.append((request.method,path))
        if path=="/api/health": return httpx.Response(200,json={"status":"ok","revision":SHA})
        if path=="/api/auth/login": return httpx.Response(200,json={"authenticated":True,"csrf_token":"csrf"})
        if path=="/api/companies/search":
            return httpx.Response(200,json={"items":[{"id":7,"cnpj":TARGET["cnpj"]}]})
        if path=="/api/contacts" and request.method=="GET":
            return httpx.Response(200,json={"total":contacts,"items":[{}]*contacts})
        if path=="/api/companies/7/enrich": return httpx.Response(200,json={"id":7})
        if path=="/api/contacts/reviewed-sites/batch":
            payload=json.loads(request.content)
            if payload["confirm"]:
                return httpx.Response(200,json={"ready":1,"job_id":9,"items":[{"status":"ready"}]})
            return httpx.Response(200,json={"ready":1,"items":[{"status":"ready"}]})
        if path=="/api/contacts/discovery-jobs/9/process-one":
            contacts=2
            return httpx.Response(200,json={"attempted":True,"job":{"completed":1,"queued":0}})
        if path=="/api/contacts/discovery-jobs/9":
            return httpx.Response(200,json={"completed":1,"queued":0,"failed":0,"skipped":0})
        if path=="/api/contacts/discovery-jobs/9/items":
            return httpx.Response(200,json=[{"company_id":7,"status":"completed","attempts":1,
                                             "result":{"added":2,"pages_read":1}}])
        if path=="/api/auth/logout": return httpx.Response(200,json={"authenticated":False})
        if path=="/api/auth/session": return httpx.Response(200,json={"authenticated":False})
        raise AssertionError((request.method,path))
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        report=run(client,BASE,"owner","secret",SHA,[TARGET],execute=True)
    assert report["checks_passed"] is True and report["session_revoked"] is True
    assert report["job_id"]==9 and report["items"][0]["status"]=="completed"
    assert report["pilot_succeeded"] is True
    assert report["targets"][0]["contact_count_before"]==0
    assert report["targets"][0]["contact_count_after"]==2
    assert calls.count(("POST","/api/contacts/discovery-jobs/9/process-one"))==1


def test_stale_revision_stops_before_login():
    calls=[]
    def handler(request):
        calls.append(request.url.path)
        return httpx.Response(200,json={"status":"ok","revision":"b"*40})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        report=run(client,BASE,"owner","secret",SHA,[TARGET],execute=True)
    assert report["checks_passed"] is False
    assert calls==["/api/health"]
    assert report["error"]=="A revisão implantada não corresponde ao SHA autorizado."
