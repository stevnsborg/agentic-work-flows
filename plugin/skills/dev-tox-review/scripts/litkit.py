#!/usr/bin/env python3
"""Small helpers for the dev-tox-review skill. Standard library only.

  litkit.py mesh "diethylhexyl phthalate"      MeSH entry terms and registry numbers
  litkit.py pubchem "bisphenol A"              PubChem synonyms (retries; says PENDING if PubChem stays busy)
  litkit.py count 'QUERY'                      PubMed hit count (POST, so long queries work)
  litkit.py chase DOI [DOI ...] [--dir both]   OpenAlex backward/forward citations as CSV on stdout

No e-mail or other personal detail is sent. Keep to the services' rate limits (built in).
"""
import csv, json, re, sys, time, urllib.error, urllib.parse, urllib.request

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
OPENALEX = "https://api.openalex.org/"
PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/"
UA = {"User-Agent": "awf-dev-tox-review/1.0"}


def get(url, data=None, tries=6, pause=1.0):
    """GET (or POST when data is given) JSON/text with backoff on 429/5xx. Returns (status, body)."""
    body = urllib.parse.urlencode(data).encode() if data else None
    for i in range(tries):
        time.sleep(pause)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=UA), timeout=60) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                time.sleep(2 ** (i + 1))
                continue
            return e.code, e.read().decode("utf-8", "replace")
        except OSError:
            if i == tries - 1:
                raise
            time.sleep(2 ** (i + 1))
    return 0, ""


def mesh(name):
    q = urllib.parse.urlencode({"db": "mesh", "term": f'"{name}"', "retmode": "json"})
    _, t = get(EUTILS + "esearch.fcgi?" + q, pause=0.4)
    ids = json.loads(t)["esearchresult"]["idlist"]
    if not ids:
        print(f"no MeSH record for {name!r}")
        return
    q = urllib.parse.urlencode({"db": "mesh", "id": ",".join(ids), "retmode": "json"})
    _, t = get(EUTILS + "esummary.fcgi?" + q, pause=0.4)
    res = json.loads(t)["result"]
    for i in ids:
        r = res[i]
        print(json.dumps({"uid": i, "type": r.get("ds_recordtype"), "terms": r.get("ds_meshterms"),
                          "rn": r.get("ds_registrynumber"), "mapped_to": r.get("ds_headingmappedtolist")}, ensure_ascii=False))


def pubchem(name):
    url = PUBCHEM + "compound/name/" + urllib.parse.quote(name) + "/synonyms/JSON"
    st, t = get(url, tries=5, pause=0.3)
    if st != 200:
        print(f"PENDING: PubChem returned {st}; do not treat as an empty list, retry later")
        sys.exit(2)
    for info in json.loads(t)["InformationList"]["Information"]:
        print(json.dumps({"cid": info["CID"], "n": len(info["Synonym"]), "synonyms": info["Synonym"]}, ensure_ascii=False))


def count(query):
    st, t = get(EUTILS + "esearch.fcgi", data={"db": "pubmed", "term": query, "rettype": "count", "retmode": "json"}, pause=0.4)
    if st != 200:
        sys.exit(f"PubMed returned {st}: {t[:200]}")
    print(json.loads(t)["esearchresult"]["count"])


def abstract_ok(w):
    return bool(w.get("abstract_inverted_index"))


def rows(work, direction, seed):
    loc = (work.get("primary_location") or {}).get("source") or {}
    doi = (work.get("doi") or "").removeprefix("https://doi.org/").lower()
    return {"doi": doi, "title": work.get("display_name"), "journal": loc.get("display_name"),
            "year": work.get("publication_year"), "openalex": work.get("id", "").rsplit("/", 1)[-1],
            "retracted": work.get("is_retracted"), "direction": direction, "seed": seed}


def pages(filt, limit=10000):
    sel = "id,doi,display_name,publication_year,primary_location,is_retracted"
    page, got = 1, 0
    while got < limit:
        q = urllib.parse.urlencode({"filter": filt, "per-page": 100, "page": page, "select": sel})
        st, t = get(OPENALEX + "works?" + q, pause=0.3)
        if st != 200:
            sys.exit(f"OpenAlex returned {st}: {t[:200]}")
        res = json.loads(t)["results"]
        if not res:
            return
        yield from res
        got += len(res)
        page += 1


def chase(dois, direction="both"):
    out = csv.DictWriter(sys.stdout, ["doi", "title", "journal", "year", "openalex", "retracted", "direction", "seed"])
    out.writeheader()
    for d in dois:
        d = re.sub(r"^https?://(dx\.)?doi\.org/", "", d)
        st, t = get(OPENALEX + "works/doi:" + urllib.parse.quote(d, safe="/") + "?select=id", pause=0.3)
        if st != 200:
            print(f"seed {d}: OpenAlex returned {st}", file=sys.stderr)
            continue
        wid = json.loads(t)["id"].rsplit("/", 1)[-1]
        if direction in ("both", "back"):
            for w in pages("cited_by:" + wid):
                out.writerow(rows(w, "backward", d))
        if direction in ("both", "forward"):
            for w in pages("cites:" + wid):
                out.writerow(rows(w, "forward", d))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "mesh":
        mesh(" ".join(a[1:]))
    elif len(a) >= 2 and a[0] == "pubchem":
        pubchem(" ".join(a[1:]))
    elif len(a) >= 2 and a[0] == "count":
        count(a[1])
    elif len(a) >= 2 and a[0] == "chase":
        d = "both"
        if "--dir" in a:
            i = a.index("--dir"); d = a[i + 1]; del a[i:i + 2]
        chase(a[1:], d)
    else:
        sys.exit(__doc__)
