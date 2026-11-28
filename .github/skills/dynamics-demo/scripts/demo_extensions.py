"""Derive linked, synthetic demo enrichment tables from validated core data."""
import csv
import json
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from validate import validate


def read(directory, table):
    with (directory / (table + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def enrich(directory, out):
    directory, out = Path(directory), Path(out)
    validate(directory)
    cfg = json.loads((directory/"config.json").read_text(encoding="utf-8"))
    batch = json.loads((directory/"manifest.json").read_text(encoding="utf-8"))["batch_id"]
    asof = date.fromisoformat(cfg["as_of"])
    contacts = read(directory,"contacts")
    products = {r["product_id"]:r for r in read(directory,"products")}
    opportunities = read(directory,"opportunities")
    transactions = read(directory,"transactions")
    registrations = read(directory,"registrations")
    events = {r["event_id"]:r for r in read(directory,"events")}
    out.mkdir(exist_ok=False)
    counts = {}

    def write(name, columns, rows):
        cols = columns.split()
        rows = list(rows)
        with (out/(name+".csv")).open("x",encoding="utf-8-sig",newline="") as f:
            writer = csv.writer(f)
            writer.writerow(cols)
            for row in rows:
                if len(row)!=len(cols):
                    raise ValueError("Invalid derived row width")
                writer.writerow(row)
        counts[name]=len(rows)

    write("leads","lead_id first_name last_name email account_id subject status related_contact_id",
          ((f"L-{i:06d}",c["first_name"],c["last_name"],
            c["email"].replace("demo-","lead-",1),c["account_id"],"Synthetic enquiry",
            "Qualified" if i%3==0 else "Open",c["contact_id"] if i%3==0 else "")
           for i,c in enumerate(contacts,1)))
    lines=[]; quotes=[]; orders=[]; activities=[]; stages=[]
    for i,o in enumerate(opportunities,1):
        p=products[o["product_id"]]
        qty=Decimal(o["amount"])/Decimal(p["unit_price"])
        lines.append((f"OL-{i:06d}",o["opportunity_id"],o["product_id"],str(qty),p["unit_price"],o["amount"],o["currency"]))
        stages.append((o["opportunity_id"],"Closed" if o["status"]!="Open" else ("Develop" if i%2 else "Propose"),o["status"]))
        activities.append((f"AC-{i:06d}",o["contact_id"],o["opportunity_id"],"Phone call","Demo discovery call",o["created_date"],"Completed"))
        if o["status"]=="Won" or (o["status"]=="Open" and i%2==0):
            qid=f"Q-{i:06d}"
            quotes.append((qid,o["opportunity_id"],o["contact_id"],o["created_date"],o["amount"],o["currency"],"Won" if o["status"]=="Won" else "Draft"))
            if o["status"]=="Won":
                orders.append((f"SO-{i:06d}",qid,o["contact_id"],o["close_date"],o["amount"],o["currency"],"Fulfilled"))
    write("buying_committee","account_id contact_id role",((c["account_id"],c["contact_id"],c["job_title"]) for c in contacts if c["account_id"]))
    write("opportunity_products","line_id opportunity_id product_id quantity unit_price total currency",lines)
    write("sales_stages","opportunity_id demo_stage status",stages)
    write("activities","activity_id contact_id opportunity_id type subject activity_date status",activities)
    write("quotes","quote_id opportunity_id contact_id quote_date total currency status",quotes)
    write("orders","order_id quote_id contact_id order_date total currency status",orders)

    by_contact=defaultdict(list)
    for tx in transactions:
        by_contact[tx["contact_id"]].append(tx)
    measures=[]; loyalty=[]; segments=[]; rfm=[]; value=[]
    for c in contacts:
        cid=c["contact_id"]; tx=by_contact[cid]
        total=sum((Decimal(t["total"]) for t in tx),Decimal(0))
        recency=(asof-max(date.fromisoformat(t["transaction_date"]) for t in tx)).days if tx else ""
        segment="No purchase" if not tx else "Repeat buyer" if len(tx)>=2 else "First purchase"
        measures.append((cid,recency,len(tx),f"{total:.2f}",cfg["currency"],segment))
        loyalty.append((cid,int(total//Decimal(10)),"Gold" if total>=1000 else "Member"))
        segments.append((cid,segment))
        # Simple declared thresholds, not statistical clustering or a trained model.
        r_score=0 if not tx else 3 if recency<=30 else 2 if recency<=90 else 1
        f_score=0 if not tx else min(3,len(tx))
        m_score=0 if not tx else 3 if total>=1000 else 2 if total>=100 else 1
        rfm.append((cid,r_score,f_score,m_score,f"{r_score}{f_score}{m_score}"))
        annualized=total*Decimal(365)/Decimal(cfg["history_days"])
        value.append((cid,f"{annualized:.2f}",f"{annualized*2:.2f}",cfg["currency"],"constant annual gross spend; 2 years; illustrative only"))
    write("customer_measures","contact_id recency_days frequency historical_revenue currency rfm_demo_band",measures)
    write("rfm_scores","contact_id recency_score frequency_score monetary_score rfm_code",rfm)
    write("clv_scenario","contact_id annualized_historical_revenue illustrative_two_year_gross_revenue currency assumption",value)
    write("loyalty","contact_id illustrative_points illustrative_tier",loyalty)
    write("segment_membership","contact_id segment_name",segments)
    sessions=[]; speakers=[]; interactions=[]; event_schedule=[]
    for i,e in enumerate(events.values(),1):
        sid=f"ES-{i:06d}"; speaker=f"SP-{i:06d}"
        speakers.append((speaker,f"Demo speaker {i}","Fictional presenter"))
        sessions.append((sid,e["event_id"],speaker,e["event_date"],"Product overview","10:00","11:00","UNBOUND"))
        ed=date.fromisoformat(e["event_date"])
        event_schedule.append((e["event_id"],str(ed-timedelta(days=14)),str(ed-timedelta(days=1)),str(ed+timedelta(days=1)),"LOGICAL_DRAFT_ONLY"))
    for i,r in enumerate(registrations,1):
        cid=r["contact_id"]; eid=r["event_id"]; day=date.fromisoformat(r["registration_date"])
        interactions.append((f"MI-{i:06d}-1",cid,eid,"Synthetic registration",str(day),"SIMULATED"))
        if r["status"]=="Attended":
            interactions.append((f"MI-{i:06d}-2",cid,eid,"Synthetic attendance",events[eid]["event_date"],"SIMULATED"))
    write("event_sessions","session_id event_id speaker_id session_date title start_local end_local time_zone",sessions)
    write("event_campaign_schedule","event_id invitation_date reminder_date followup_date status",event_schedule)
    write("speakers","speaker_id display_name role",speakers)
    write("marketing_interactions","interaction_id contact_id event_id interaction_type interaction_date provenance",interactions)

    # Independent alternate source fixture, not mixed into the default exact-email sources.
    variants=[]; truth=[]
    for i,c in enumerate(contacts,1):
        cid=c["contact_id"]
        customer_key=f"{batch}:{cid}"
        for source in ("crm_variant","commerce_variant"):
            sid=f"{source}-{i:06d}"
            variants.append((source,sid,customer_key,c["first_name"],
                             c["last_name"].lower() if source=="commerce_variant" and i%3==0 else c["last_name"],
                             "" if source=="commerce_variant" and i%4==0 else c["email"],
                             "" if source=="crm_variant" and i%5==0 else f"Demo region {i%5+1}",
                             str(asof-timedelta(days=i%30))))
            truth.append((source,sid,cid))
    write("source_variants","source_system source_id synthetic_customer_key first_name last_name email region last_updated",variants)
    write("variant_truth","source_system source_id contact_id",truth)
    manifest={"schema_version":1,"batch_id":batch,"counts":counts,"nativeImport":False,
              "notes":["All tables are synthetic logical demo data, not native entity mappings.",
                       "RFM scores use explicit illustrative thresholds (recency 30/90 days; frequency 1/2/3; monetary 100/1000 currency units). CLV scenario assumes constant annual gross revenue for two years, not profit or a predictive model.",
                       "Loyalty points are illustrative, not a configured loyalty program.",
                       "Interactions are simulated, not imported tracking events or actual consent.",
                       "Split source_variants by source_system, match on the synthetic customer key, and compare to variant_truth; never ingest truth.",
                       "Session time zone requires review before any real event creation."]}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    return manifest
