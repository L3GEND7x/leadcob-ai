"""Bounded, owner-authenticated institutional contact pilot.

The default mode is read-only. ``--execute`` refreshes public registry data,
registers only the reviewed sites supplied in the manifest, creates one queue
and processes at most one item per target. It never sends messages, invokes the
assistant or enables a recurring worker.
"""
import argparse
from getpass import getpass
import json
from pathlib import Path
import re
from urllib.parse import urlencode

import httpx

from app.jobs.release_smoke import validate_base
from app.services.cnpj import clean_cnpj, is_valid_cnpj
from app.services.safe_http import validate_url


class PilotFailed(RuntimeError):
    pass


def load_manifest(path):
    try:
        data=json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError,ValueError,TypeError) as exc:
        raise PilotFailed("Manifesto JSON inválido ou indisponível.") from exc
    if not isinstance(data,list) or not 1<=len(data)<=5:
        raise PilotFailed("O manifesto deve conter de uma a cinco empresas.")
    required=("cnpj","website","source_url","evidence")
    result=[]
    seen=set()
    for raw in data:
        if (not isinstance(raw,dict) or any(not isinstance(raw.get(k),str) for k in required)
                or raw.get("ownership_reviewed") is not True):
            raise PilotFailed("Cada empresa exige CNPJ, site, URL da fonte e evidência em texto.")
        cnpj=clean_cnpj(raw["cnpj"])
        website=raw["website"].strip().rstrip("/")
        source_url=raw["source_url"].strip()
        evidence=raw["evidence"].strip()
        if not is_valid_cnpj(cnpj) or cnpj in seen:
            raise PilotFailed("O manifesto contém CNPJ inválido ou repetido.")
        try:
            validate_url(website)
            validate_url(source_url)
        except ValueError as exc:
            raise PilotFailed("O manifesto contém URL pública inválida.") from exc
        if len(evidence)<12:
            raise PilotFailed("A evidência de titularidade precisa ter pelo menos 12 caracteres.")
        seen.add(cnpj)
        result.append({"cnpj":cnpj,"website":website,"source_url":source_url,
                       "evidence":evidence,"ownership_reviewed":True})
    return result


def _json(response, operation, expected=(200,)):
    if response.status_code not in expected:
        raise PilotFailed(f"{operation} recusada (HTTP {response.status_code}).")
    try:
        return response.json()
    except ValueError as exc:
        raise PilotFailed(f"{operation} devolveu resposta inválida.") from exc


def _exact_company(client,base,cnpj):
    query=urlencode({"q":cnpj,"page":1,"per_page":10})
    data=_json(client.get(base+"/api/companies/search?"+query,follow_redirects=False),
               "Pesquisa da empresa")
    items=data.get("items") if isinstance(data,dict) else None
    exact=[row for row in items or [] if clean_cnpj(str(row.get("cnpj") or ""))==cnpj]
    if len(exact)!=1 or type(exact[0].get("id")) is not int:
        raise PilotFailed("O CNPJ não possui um único cadastro identificável.")
    return exact[0]


def _contact_count(client,base,company_id):
    query=urlencode({"company_id":company_id,"limit":100,"offset":0})
    data=_json(client.get(base+"/api/contacts?"+query,follow_redirects=False),
               "Leitura agregada de contatos")
    total=data.get("total") if isinstance(data,dict) else None
    if type(total) is not int or total<0:
        raise PilotFailed("A API de contatos devolveu formato inesperado.")
    return total


def run(client,base,username,password,expected_sha,manifest,execute=False):
    base=validate_base(base)
    if not base.startswith("https://") or not re.fullmatch(r"[0-9a-f]{40}",expected_sha):
        raise PilotFailed("A execução exige HTTPS e SHA completo em minúsculas.")
    report={"expected_sha":expected_sha,"mode":"execute" if execute else "preview",
            "targets":[],"job_id":None,"job":None,"items":[],
            "session_revoked":False,"checks_passed":False,
            "limits":{"targets":len(manifest),"messages_sent":0,
                      "paid_provider_calls":0,"recurring_jobs_enabled":0}}
    csrf=None
    try:
        health=_json(client.get(base+"/api/health",follow_redirects=False),"Healthcheck")
        if health.get("status")!="ok" or health.get("revision")!=expected_sha:
            raise PilotFailed("A revisão implantada não corresponde ao SHA autorizado.")
        login=_json(client.post(base+"/api/auth/login",
                          json={"username":username,"password":password},
                          headers={"Origin":base},follow_redirects=False),"Login")
        csrf=login.get("csrf_token")
        if login.get("authenticated") is not True or not isinstance(csrf,str) or not csrf:
            raise PilotFailed("A autenticação do proprietário não foi confirmada.")
        headers={"Origin":base,"X-CSRF-Token":csrf}
        companies=[]
        for target in manifest:
            company=_exact_company(client,base,target["cnpj"])
            before=_contact_count(client,base,company["id"])
            companies.append(company)
            report["targets"].append({"cnpj":target["cnpj"],"company_id":company["id"],
                                      "contact_count_before":before,"contact_count_after":before})
        batch={"items":manifest,"confirm":False}
        if execute:
            for company in companies:
                _json(client.post(base+f"/api/companies/{company['id']}/enrich",json={},
                                  headers=headers,follow_redirects=False),"Atualização cadastral")
        preview=_json(client.post(base+"/api/contacts/reviewed-sites/batch",json=batch,
                                  headers=headers,follow_redirects=False),"Prévia do lote")
        report["preview"]={"ready":preview.get("ready"),
                           "statuses":[row.get("status") for row in preview.get("items",[])]}
        if execute:
            if preview.get("ready")!=len(manifest) or any(
                    row.get("status")!="ready" for row in preview.get("items",[])):
                raise PilotFailed("A prévia mudou ou contém empresa inelegível; a coleta não foi iniciada.")
            batch["confirm"]=True
            confirmed=_json(client.post(base+"/api/contacts/reviewed-sites/batch",json=batch,
                                         headers=headers,follow_redirects=False),"Confirmação do lote")
            job_id=confirmed.get("job_id")
            if type(job_id) is not int:
                raise PilotFailed("A fila não devolveu identificador válido.")
            report["job_id"]=job_id
            for _ in manifest:
                step=_json(client.post(base+f"/api/contacts/discovery-jobs/{job_id}/process-one",
                                       json={},headers=headers,follow_redirects=False),
                           "Processamento manual")
                report["job"]=step.get("job")
                if step.get("attempted") is not True:
                    break
            report["job"]=_json(client.get(base+f"/api/contacts/discovery-jobs/{job_id}",
                                             follow_redirects=False),"Estado final do lote")
            item_data=_json(client.get(base+f"/api/contacts/discovery-jobs/{job_id}/items?limit=5&offset=0",
                                         follow_redirects=False),"Itens finais do lote")
            if not isinstance(item_data,list):
                raise PilotFailed("A fila devolveu itens em formato inesperado.")
            report["items"]=[]
            for row in item_data:
                raw_result=row.get("result") if isinstance(row.get("result"),dict) else {}
                result={key:raw_result.get(key) for key in ("added","pages_read","reason_codes")
                        if key in raw_result}
                report["items"].append({"company_id":row.get("company_id"),
                                        "status":row.get("status"),
                                        "attempts":row.get("attempts"),"result":result})
            for target in report["targets"]:
                target["contact_count_after"]=_contact_count(client,base,target["company_id"])
            report["pilot_succeeded"]=(len(report["items"])==len(manifest)
                                       and all(row["status"]=="completed" for row in report["items"]))
        report["checks_passed"]=True
    except (PilotFailed,httpx.HTTPError,ValueError,TypeError,AttributeError) as exc:
        report["error"]=str(exc) if isinstance(exc,PilotFailed) else "Falha segura de transporte ou protocolo."
    finally:
        if isinstance(csrf,str) and csrf:
            try:
                logout=client.post(base+"/api/auth/logout",headers={"Origin":base,"X-CSRF-Token":csrf},
                                   follow_redirects=False)
                session=client.get(base+"/api/auth/session",follow_redirects=False)
                report["session_revoked"]=(logout.status_code==200 and session.status_code==200
                                            and session.json().get("authenticated") is False)
            except (httpx.HTTPError,ValueError,TypeError,AttributeError):
                pass
        report["checks_passed"]=report["checks_passed"] and report["session_revoked"]
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",help="JSON local com 1 a 5 CNPJs e sites já revisados")
    parser.add_argument("--base-url",default="https://leadcob-web-production.up.railway.app")
    parser.add_argument("--expected-sha",required=True)
    parser.add_argument("--execute",action="store_true",
                        help="Atualiza cadastro, registra sites e processa uma empresa por etapa")
    args=parser.parse_args()
    manifest=load_manifest(args.manifest)
    if args.execute and input("Digite EXECUTAR para confirmar o piloto limitado: ").strip()!="EXECUTAR":
        raise SystemExit("Execução cancelada sem alterações.")
    username=input("Usuário proprietário: ")
    password=getpass("Senha (não exibida): ")
    with httpx.Client(timeout=45,follow_redirects=False,trust_env=False) as client:
        report=run(client,args.base_url,username,password,args.expected_sha,manifest,execute=args.execute)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if not report["checks_passed"] or (args.execute and not report.get("pilot_succeeded")):
        raise SystemExit(1)


if __name__=="__main__":
    main()
