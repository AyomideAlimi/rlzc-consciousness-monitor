#!/usr/bin/env python3
"""Gather public repository metadata for the Test 2 Phase 0 dataset gate."""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FINDINGS = ROOT / "PHASE0_FINDINGS.md"
OUT = ROOT / "PHASE0_API_RESULTS.json"
HEADERS = {"User-Agent": "Test2-Phase0/1.0 (public dataset metadata research)"}


def get_json(url, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    headers = dict(HEADERS)
    if data:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read()
        return json.loads(body)
    except urllib.error.HTTPError as exc:
        body = exc.read(4000).decode("utf-8", "replace")
        return {"_error": f"HTTP {exc.code}: {body}", "_url": url}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {"_error": f"{type(exc).__name__}: {exc}", "_url": url}


def item(title, url, repository, details):
    return {
        "title": title or "(untitled)",
        "url": url or "",
        "repository": repository,
        "details": details,
    }


def search_crossref(query):
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(
        {"query": query, "rows": 8, "select": "DOI,title,author,published,URL"}
    )
    result = get_json(url)
    hits = result.get("message", {}).get("items", [])
    return [
        item(
            (hit.get("title") or [""])[0],
            hit.get("URL"),
            "Crossref (publication discovery)",
            {"doi": hit.get("DOI"), "published": hit.get("published")},
        )
        for hit in hits
    ]


def search_openalex(query):
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"search": query, "per-page": 8, "select": "id,doi,title,publication_year"}
    )
    result = get_json(url)
    return [
        item(
            hit.get("title"),
            hit.get("doi") or hit.get("id"),
            "OpenAlex (publication discovery)",
            {"year": hit.get("publication_year")},
        )
        for hit in result.get("results", [])
    ]


def search_zenodo(query):
    url = "https://zenodo.org/api/records/?" + urllib.parse.urlencode(
        {"q": query, "size": 20}
    )
    result = get_json(url)
    rows = []
    for hit in result.get("hits", {}).get("hits", []):
        meta = hit.get("metadata", {})
        rows.append(
            item(
                meta.get("title"),
                hit.get("doi") and "https://doi.org/" + hit["doi"]
                or hit.get("links", {}).get("html"),
                "Zenodo",
                {
                    "doi": hit.get("doi"),
                    "created": hit.get("created"),
                    "access_right": meta.get("access_right"),
                    "license": (meta.get("license") or {}).get("id"),
                    "files": [
                        {
                            "key": file.get("key"),
                            "size": file.get("size"),
                            "type": file.get("type"),
                        }
                        for file in hit.get("files", [])
                    ],
                    "description": (meta.get("description") or "")[:1200],
                },
            )
        )
    return rows


def search_osf(query):
    term = query.split()[0]
    url = "https://api.osf.io/v2/nodes/?" + urllib.parse.urlencode(
        {"filter[title]": term, "page[size]": 20}
    )
    result = get_json(url)
    rows = []
    for hit in result.get("data", []):
        attrs = hit.get("attributes", {})
        links = hit.get("links", {})
        rows.append(
            item(
                attrs.get("title"),
                links.get("html") or links.get("self"),
                "OSF",
                {
                    "id": hit.get("id"),
                    "date_created": attrs.get("date_created"),
                    "description": (attrs.get("description") or "")[:1200],
                },
            )
        )
    if result.get("_error"):
        return [item("OSF API search unavailable", url, "OSF", result)]
    return rows


def search_openneuro(terms):
    query = """
      query DatasetSearch($first: Int) {
      datasets(first: $first) {
          edges { node { id name created } }
        }
      }
    """
    result = get_json(
        "https://openneuro.org/crn/graphql",
        {"query": query, "variables": {"first": 100}},
    )
    rows = []
    for edge in result.get("data", {}).get("datasets", {}).get("edges", []):
        node = edge.get("node", {})
        rows.append(
            item(
                node.get("name"),
                "https://openneuro.org/datasets/" + str(node.get("id", "")),
                "OpenNeuro",
                {"dataset_id": node.get("id"), "created": node.get("created")},
            )
        )
    if result.get("_error") or result.get("errors"):
        return [
            item(
                "OpenNeuro GraphQL search error",
                "https://openneuro.org/crn/graphql",
                "OpenNeuro",
                result,
            )
        ]
    return rows


def search_cambridge(query):
    url = "https://www.repository.cam.ac.uk/server/api/discover/search/objects?" + urllib.parse.urlencode(
        {"query": query, "size": 20}
    )
    result = get_json(url)
    rows = []
    for hit in result.get("_embedded", {}).get("searchResult", {}).get("_embedded", {}).get("objects", []):
        obj = hit.get("_embedded", {}).get("indexableObject", {})
        bundles = obj.get("_embedded", {}).get("bundles", [])
        rows.append(
            item(
                obj.get("name"),
                obj.get("handle") or obj.get("id"),
                "Cambridge Apollo Repository",
                {
                    "id": obj.get("id"),
                    "type": obj.get("type"),
                    "bundles": [bundle.get("name") for bundle in bundles],
                },
            )
        )
    if result.get("_error"):
        return [item("Cambridge API search unavailable", url, "Cambridge", result)]
    return rows


def search_physionet(query):
    url = "https://physionet.org/content/"
    query_url = "https://physionet.org/search/?q=" + urllib.parse.quote(query)
    request = urllib.request.Request(query_url, headers=HEADERS)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            html = response.read(2_000_000).decode("utf-8", "replace")
        # Preserve the search page URL and a bounded text excerpt for follow-up review.
        return [
            item(
                "PhysioNet catalog search: " + query,
                query_url,
                "PhysioNet",
                {"search_page_found": "physionet.org" in html.lower(), "excerpt": html[:2500]},
            )
        ]
    except (urllib.error.URLError, TimeoutError) as exc:
        return [item("PhysioNet search unavailable", url, "PhysioNet", {"error": str(exc)})]


def write_findings(results):
    lines = [
        "# Phase 0 — Dataset search findings",
        "",
        "Search run started 2026-12-17. This is metadata discovery only; a candidate is "
        "not considered qualified until deposited EEG metadata and behavioural event "
        "files have both been verified.",
        "",
        "## Repository/API discovery results",
        "",
    ]
    for row in results:
        lines += [
            f"### {row['title']}",
            f"- Repository/source: {row['repository']}",
            f"- URL: {row['url']}",
            f"- Metadata: `{json.dumps(row['details'], ensure_ascii=False)[:2200]}`",
            "",
        ]
    lines += [
        "## Gate 0",
        "",
        "Not yet determined from API search hits alone. Exact channel counts, sampling "
        "rates, deposited behavioural timestamp columns/events, access conditions, and "
        "licences must be verified against each closest candidate's deposited metadata "
        "and files before selecting a dataset.",
        "",
    ]
    FINDINGS.write_text("\n".join(lines), encoding="utf-8")
    OUT.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    searches = [
        ("OpenAlex", lambda: search_openalex("Chennu 2016 propofol sedation EEG")),
        ("Crossref", lambda: search_crossref("Chennu propofol sedation EEG 2016")),
        ("Zenodo propofol", lambda: search_zenodo("propofol AND EEG")),
        ("Zenodo anaesthesia", lambda: search_zenodo("anesthesia EEG responsiveness")),
        ("OpenNeuro catalog", lambda: search_openneuro("")),
        ("OSF propofol", lambda: search_osf("propofol EEG")),
        ("OSF anaesthesia", lambda: search_osf("anesthesia EEG responsiveness")),
        ("Cambridge propofol", lambda: search_cambridge("propofol EEG")),
        ("Cambridge Chennu", lambda: search_cambridge("Chennu")),
        ("PhysioNet anaesthesia", lambda: search_physionet("anesthesia EEG responsiveness")),
        ("PhysioNet propofol", lambda: search_physionet("propofol EEG")),
    ]
    results = []
    for name, search in searches:
        hits = search()
        results.extend(hits)
        write_findings(results)
        print(f"{name}: {len(hits)} result(s)", flush=True)
        time.sleep(0.15)
    print(f"Wrote {len(results)} API records to {FINDINGS} and {OUT}", flush=True)


if __name__ == "__main__":
    main()
