#!/usr/bin/env python3
"""
ICE literature-review harvester  (PubMed only -- fully sanctioned API).

Searches PubMed via NCBI's official E-utilities API for keywords describing
HOW integrative and conjugative elements (ICEs) are identified and extracted
from bacterial genome sequences, and writes one Excel spreadsheet recording
which keyword returned which paper, with a link to each.

This version uses ONLY NCBI E-utilities, a public API that NCBI provides for
exactly this kind of programmatic access. It respects NCBI's rate limits and
identifies itself by email, per their usage guidelines. No web scraping.

Run:
  pip install requests pandas openpyxl
  python ice_lit_review.py
"""

import os
import time
import requests
import pandas as pd

# =============================================================================
# CONFIG  --  EDIT THESE BEFORE RUNNING
# =============================================================================
EMAIL = "sarobi.das@gmail.com"          # required by NCBI etiquette; use a real one

# Optional NCBI key (free): https://www.ncbi.nlm.nih.gov/account/settings/
# Leave as "" to run without one (just a little slower).
NCBI_API_KEY = ""

# Output folder (created if missing). The spreadsheet is written here.
OUT_DIR = r"C:\Users\sarob\Downloads\Enrique\ICE_element_project\lit_review"

# Max PubMed hits to pull per keyword (newest first).
MAX_PER_KEYWORD = 30

# Only keep papers from this year onward. Set to None to disable.
YEAR_MIN = 2020

# Search terms -- targeted at the METHODS for extracting ICEs from genomes,
# not at named software tools.
KEYWORDS = [
    # automated / high-throughput extraction of ICE sequences
    "automated extraction integrative conjugative element sequences",
    "high-throughput mining mobile genetic elements bacterial genomes",
    "in silico identification integrative conjugative elements genomes",
    "computational pipeline integrative conjugative element extraction",
    # bulk mining from sequence repositories
    "genome mining mobile genetic element sequences GenBank",
    "extracting mobile genetic element sequences RefSeq",
    "screening bacterial genomes integrative conjugative elements",
    "mining NCBI genomes mobile genetic elements",
    # assembling the sequence dataset / database
    "construction integrative conjugative element sequence dataset",
    "curated collection mobile genetic element sequences",
    "integrative conjugative element sequence dataset genome mining",
    "bioinformatic workflow mobile genetic element database",
]

# =============================================================================
# Constants
# =============================================================================
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
NCBI_SLEEP = 0.12 if NCBI_API_KEY else 0.34   # 10/sec with key, 3/sec without

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": f"ICE-LitReview/1.0 (mailto:{EMAIL})"})


# =============================================================================
# Helpers
# =============================================================================
def fmt_authors(author_list):
    """Format a list of author names as 'A, B, C, et al.'."""
    authors = [a for a in (author_list or []) if a]
    if len(authors) > 3:
        return ", ".join(authors[:3]) + ", et al."
    return ", ".join(authors)


def make_reference(authors, year, title, journal):
    title = (title or "").rstrip(".")
    if authors:
        return f"{authors} ({year}). {title}. {journal}."
    return f"{title}. {journal} ({year})."


def ncbi_params(extra):
    p = {"tool": "ICE-LitReview", "email": EMAIL}
    if NCBI_API_KEY:
        p["api_key"] = NCBI_API_KEY
    p.update(extra)
    return p


def pubmed_search(query):
    """Search PubMed for one keyword and return a list of paper rows."""
    term = f"({query}) AND ({YEAR_MIN}:3000[dp])" if YEAR_MIN else query
    params = ncbi_params({"db": "pubmed", "term": term,
                          "retmax": MAX_PER_KEYWORD,
                          "retmode": "json", "sort": "date"})
    r = SESSION.get(f"{EUTILS}/esearch.fcgi", params=params, timeout=30)
    r.raise_for_status()
    time.sleep(NCBI_SLEEP)
    pmids = r.json().get("esearchresult", {}).get("idlist", [])
    if not pmids:
        return []

    params = ncbi_params({"db": "pubmed", "id": ",".join(pmids),
                          "retmode": "json"})
    r = SESSION.get(f"{EUTILS}/esummary.fcgi", params=params, timeout=30)
    r.raise_for_status()
    time.sleep(NCBI_SLEEP)
    result = r.json().get("result", {})

    rows = []
    for pmid in result.get("uids", []):
        rec = result[pmid]
        title = rec.get("title", "")
        journal = rec.get("fulljournalname") or rec.get("source", "")
        year = (rec.get("pubdate", "") or "").split(" ")[0][:4]
        authors = fmt_authors([a.get("name") for a in rec.get("authors", [])])

        doi = ""
        for aid in rec.get("articleids", []):
            if aid.get("idtype") == "doi":
                doi = aid.get("value", "")
        link = (f"https://doi.org/{doi}" if doi
                else f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/")

        rows.append({
            "Reference": make_reference(authors, year, title, journal),
            "Journal": journal, "Author(s)": authors, "Year": year,
            "Link": link, "PMID": pmid, "DOI": doi,
        })
    return rows


# =============================================================================
# Main
# =============================================================================
def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"Output folder: {OUT_DIR}\n")
    rows = []

    for kw in KEYWORDS:
        print(f"[PubMed] {kw}")
        try:
            hits = pubmed_search(kw)
            for h in hits:
                h["Keyword"] = kw
            rows.extend(hits)
            print(f"         {len(hits)} hits")
        except Exception as e:
            print(f"         failed: {e}")

    if not rows:
        print("\nNo results. Check your connection and the EMAIL setting.")
        return

    cols = ["Keyword", "Reference", "Journal", "Author(s)",
            "Year", "Link", "PMID", "DOI"]
    df = pd.DataFrame(rows)[cols]

    xlsx_path = os.path.join(OUT_DIR, "ICE_element_NCBI_download.xlsx")
    df.to_excel(xlsx_path, index=False, engine="openpyxl")

    print(f"\nDone. {len(df)} keyword-paper rows, "
          f"{df['PMID'].nunique()} unique papers.")
    print(f"Spreadsheet: {xlsx_path}")


if __name__ == "__main__":
    main()
