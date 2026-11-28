"""Localized walkthrough with measured synthetic metrics."""
from collections import Counter
from decimal import Decimal
import csv
from pathlib import Path

def rows(directory,table):
    with (Path(directory)/(table+".csv")).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def clean(value):
    return str(value).replace("\r"," ").replace("\n"," ")

def guide(profile,data_dir,counts,marketing,language):
    de=language.lower().startswith("de")
    def tr(german,english):
        return german if de else english
    lines=[tr("# Demo-Leitfaden","# Demo guide"),"",tr("Fiktive Demo für ","Fictional demo for ")+clean(profile["companyName"]),
           "",tr("## Kontext und Evidenz","## Context and evidence")]
    for fact in profile["facts"]:
        lines.append("- "+clean(fact["field"])+" ["+fact["status"]+"]: "+clean(fact.get("value")))
    lines+=["",tr("## Offene Annahmen","## Open assumptions")]
    lines+=["- "+clean(x) for x in profile.get("unknowns",[])] or ["- "+tr("Keine weiteren dokumentiert.","None additionally documented.")]
    lines+=["",tr("## Demo-Story","## Demo storyline")]
    for s in profile.get("scenarios",[]):
        lines+=["","### "+clean(s["title"]),tr("Ziel: ","Objective: ")+clean(s["objective"]),tr("Zielgruppe: ","Audience: ")+clean(s["audience"])]
        lines+=[f"{i}. {clean(step)}" for i,step in enumerate(s.get("steps",[]),1)]
        lines+=[tr("KPI prüfen: ","KPI to review: ")+clean(x) for x in s.get("kpis",[])]
        lines+=[tr("Workshopfrage: ","Workshop question: ")+clean(x) for x in s.get("questions",[])]
    if not profile.get("scenarios"):
        lines+=[tr("Kontext erklären, Zielbild diskutieren und relevante Beispieldaten zeigen.","Explain context, discuss desired outcome and show relevant sample data.")]
    if counts:
        lines+=["",tr("## Gemessene Demo-Kennzahlen","## Measured demo metrics")]
        lines+=[f"- {key}: {value}" for key,value in counts.items()]
        opp=rows(data_dir,"opportunities")
        tx=rows(data_dir,"transactions")
        reg=rows(data_dir,"registrations")
        if opp:
            amount=sum((Decimal(r["amount"]) for r in opp if r["status"]=="Open"),Decimal(0))
            lines+=[tr("- Offene Pipeline (synthetisch): ","- Open pipeline (synthetic): ")+f"{amount:.2f} {opp[0]['currency']}",
                    "- "+", ".join(f"{k}: {v}" for k,v in sorted(Counter(r["status"] for r in opp).items()))]
        if tx:
            total=sum((Decimal(r["total"]) for r in tx),Decimal(0))
            lines+=[tr("- Transaktionssumme (synthetisch): ","- Transaction total (synthetic): ")+f"{total:.2f} {tx[0]['currency']}"]
        if reg:
            lines+=[tr("- Eventstatus: ","- Event status: ")+", ".join(f"{k}: {v}" for k,v in sorted(Counter(r["status"] for r in reg).items()))]
        lines+=[tr("- Erwartete vereinheitlichte Profile: ","- Expected unified profiles: ")+str(counts["contacts"])]
    if marketing:
        lines+=["",tr("## Marketing-Vorschau","## Marketing preview"),tr("campaign/index.html öffnen. Keine Veröffentlichung oder Versand.","Open campaign/index.html. No publication or sending.")]
        lines+=[f"- {key}: {value}" for key,value in marketing.items()]
    lines+=["",tr("## Vor nativer Bereitstellung","## Before native deployment"),
            tr("Sandbox, Berechtigungen, Isolation und Freigabe prüfen. Keine native Bereitstellung erfolgt.","Verify sandbox, permissions, isolation and approval. No native deployment performed.")]
    return "\n".join(lines)+"\n"
