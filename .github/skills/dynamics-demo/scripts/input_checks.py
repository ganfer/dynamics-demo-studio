"""Validate generated inputs; structural checks do not establish source truth."""
import datetime as dt
from urllib.parse import urlsplit

def nonempty(value, label, maximum=1000):
    if not isinstance(value,str) or not value.strip() or len(value)>maximum:
        raise ValueError("Invalid "+label)
    return value

def csv_text(value,label):
    value=nonempty(value,label,500)
    if value.lstrip().startswith(("=","+","-","@")) or any(ord(c)<32 for c in value):
        raise ValueError("Unsafe spreadsheet text: "+label)
    return value

def web_url(value):
    nonempty(value,"source URL",4096)
    u=urlsplit(value)
    if u.scheme not in ("http","https") or not u.hostname or u.username or u.password:
        raise ValueError("HTTP(S) source URL required")
    return value

def context(profile):
    if not isinstance(profile,dict):
        raise ValueError("Context must be an object")
    nonempty(profile.get("companyName"),"companyName",200)
    web_url(profile.get("website"))
    facts=profile.get("facts")
    if not isinstance(facts,list):
        raise ValueError("Context requires facts array")
    for fact in facts:
        if not isinstance(fact,dict):
            raise ValueError("Fact must be an object")
        nonempty(fact.get("field"),"fact field",100)
        status=fact.get("status")
        sources=fact.get("sources")
        if status not in ("verified","inferred","unknown") or not isinstance(sources,list):
            raise ValueError("Invalid evidence status or sources")
        for source in sources:
            web_url(source)
        if status=="verified":
            if not sources or not profile.get("retrievedOn") or fact.get("value") in (None,""):
                raise ValueError("Verified claims require value, sources and retrieval date")
            dt.date.fromisoformat(profile["retrievedOn"])
        elif status=="inferred":
            nonempty(fact.get("rationale"),"inference rationale")
    unknowns=profile.get("unknowns",[])
    if not isinstance(unknowns,list) or not all(isinstance(x,str) for x in unknowns):
        raise ValueError("Unknowns must be text list")
    scenarios=profile.get("scenarios",[])
    if not isinstance(scenarios,list) or len(scenarios)>12:
        raise ValueError("Invalid scenarios list")
    for s in scenarios:
        if not isinstance(s,dict):
            raise ValueError("Scenario must be an object")
        for key in ("title","objective","audience"):
            nonempty(s.get(key),"scenario "+key)
        for key in ("steps","kpis","questions"):
            values=s.get(key,[])
            if not isinstance(values,list) or len(values)>12:
                raise ValueError("Invalid scenario "+key)
            for value in values:
                nonempty(value,"scenario "+key)
    return profile
