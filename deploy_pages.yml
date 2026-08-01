"""Daily Balcony Solar research and dataset generator.

The first successful run bootstraps all datasets from web research. Later runs
merge verified changes into the durable records and publish static JSON for the
GitHub Pages frontend.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import time
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote_plus, urlparse

from config import (
    ARTICLE_QUERIES,
    BALCONY_SOLAR_DEFINITION,
    FEED_USER_AGENT,
    JURISDICTIONS,
    LEGAL_DEFINITION,
    RESEARCH_SYSTEM,
    VALID_BILL_STATUSES,
    VALID_LEGAL_STATUSES,
)

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
PUBLIC_DATA_DIR = ROOT / "docs" / "data"
HISTORY_DIR = ROOT / "history"

JURISDICTIONS_FILE = DATA_DIR / "jurisdictions.json"
LEGISLATION_FILE = DATA_DIR / "legislation.json"
PRODUCTS_FILE = DATA_DIR / "products.json"
ARTICLES_FILE = DATA_DIR / "articles.json"
FEED_FILE = ROOT / "intel_feed.json"

MODEL = os.getenv("OPENAI_MODEL", "gpt-5.6-terra")
DEFAULT_LOOKBACK_HOURS = 72
DEFAULT_BATCH_SIZE = 7
MAX_ARTICLES = 300

OFFICIAL_HOST_MARKERS = (
    ".gov",
    ".mil",
    "congress.gov",
    "legis",
    "legislature",
    "state.",
    "puc.",
    "psc.",
    "codes.",
)


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def today_iso() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return deepcopy(default)


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def blank_jurisdiction(config: dict) -> dict:
    return {
        **config,
        "status": "unknown",
        "status_summary": "Automated research has not established a clear statewide rule.",
        "legalized_date": None,
        "active_measure": None,
        "conditions": [],
        "sources": [],
        "confidence": "low",
        "needs_review": True,
        "last_verified": None,
        "status_history": [],
    }


def initialize_datasets() -> dict[str, dict]:
    existing_jurisdictions = load_json(JURISDICTIONS_FILE, {}).get("jurisdictions", [])
    existing_by_code = {item.get("code"): item for item in existing_jurisdictions}

    jurisdictions = []
    for config in JURISDICTIONS:
        saved = existing_by_code.get(config["code"])
        record = blank_jurisdiction(config)
        if saved:
            record.update(saved)
            record.update(config)
        jurisdictions.append(record)

    jurisdiction_data = {
        "schema_version": 1,
        "generated_at": now_iso(),
        "legal_definition": LEGAL_DEFINITION,
        "jurisdictions": jurisdictions,
        "military_housing": load_json(JURISDICTIONS_FILE, {}).get(
            "military_housing",
            {
                "scope": "Residential use in government-owned or privatized housing on U.S. military installations.",
                "summary": "Policies may depend on host-state law, the installation, the housing operator, the lease, and the serving utility.",
                "installations": [],
                "sources": [],
                "last_verified": None,
            },
        ),
    }

    legislation_data = load_json(
        LEGISLATION_FILE,
        {"schema_version": 1, "generated_at": now_iso(), "measures": []},
    )
    products_data = load_json(
        PRODUCTS_FILE,
        {"schema_version": 1, "generated_at": now_iso(), "products": []},
    )
    articles_data = load_json(
        ARTICLES_FILE,
        {"schema_version": 1, "generated_at": now_iso(), "articles": []},
    )

    datasets = {
        "jurisdictions": jurisdiction_data,
        "legislation": legislation_data,
        "products": products_data,
        "articles": articles_data,
    }
    save_datasets(datasets)
    return datasets


def parse_json(raw: str) -> dict:
    cleaned = raw.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start >= 0 and end > start:
            return json.loads(cleaned[start : end + 1])
        raise ValueError(f"Could not parse model output as JSON: {cleaned[:500]}")


def call_research_model(prompt: str) -> dict:
    from openai import OpenAI

    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    last_error: Exception | None = None
    for attempt in range(2):
        try:
            response = client.responses.create(
                model=MODEL,
                instructions=RESEARCH_SYSTEM,
                tools=[{"type": "web_search"}],
                input=prompt,
            )
            return parse_json(response.output_text)
        except Exception as exc:  # one retry protects a daily unattended run
            last_error = exc
            if attempt == 0:
                print(f"    Research call failed; retrying: {exc}")
                time.sleep(4)
    raise RuntimeError(f"Research call failed twice: {last_error}")


def chunks(items: list, size: int):
    for index in range(0, len(items), size):
        yield items[index : index + size]


def source_is_primary(source: dict) -> bool:
    if source.get("source_type") != "primary":
        return False
    try:
        host = urlparse(source.get("url", "")).netloc.lower()
    except ValueError:
        return False
    return bool(host) and any(marker in host for marker in OFFICIAL_HOST_MARKERS)


def valid_date(value) -> bool:
    if value is None:
        return False
    return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(value)))


def normalize_source(source: dict) -> dict | None:
    url = str(source.get("url", "")).strip()
    if not url.startswith(("https://", "http://")):
        return None
    return {
        "title": str(source.get("title", "Source")).strip()[:240],
        "url": url,
        "publisher": str(source.get("publisher", "")).strip()[:120],
        "published_at": source.get("published_at"),
        "source_type": (
            source.get("source_type")
            if source.get("source_type") in {"primary", "secondary", "manufacturer", "anecdotal"}
            else "secondary"
        ),
    }


def normalize_sources(sources) -> list[dict]:
    normalized = []
    seen = set()
    for source in sources if isinstance(sources, list) else []:
        if not isinstance(source, dict):
            continue
        item = normalize_source(source)
        if item and item["url"] not in seen:
            seen.add(item["url"])
            normalized.append(item)
    return normalized[:8]


def normalize_jurisdiction(candidate: dict, previous: dict) -> dict:
    record = deepcopy(previous)
    status = candidate.get("status", "unknown")
    if status not in VALID_LEGAL_STATUSES:
        status = "unknown"

    sources = normalize_sources(candidate.get("sources", []))
    has_primary = any(source_is_primary(source) for source in sources)
    legalized_date = candidate.get("legalized_date")
    active_measure = candidate.get("active_measure")

    if status == "legal" and (not has_primary or not valid_date(legalized_date)):
        status = "unknown"
    if status == "under_consideration":
        if not isinstance(active_measure, dict) or not valid_date(active_measure.get("introduced_date")):
            status = "unknown"
        if not has_primary:
            status = "unknown"
    if status == "illegal" and not has_primary:
        status = "unknown"

    if isinstance(active_measure, dict):
        measure_status = active_measure.get("status", "unknown")
        if measure_status not in VALID_BILL_STATUSES:
            measure_status = "unknown"
        active_measure = {
            "identifier": str(active_measure.get("identifier", "")).strip(),
            "title": str(active_measure.get("title", "")).strip(),
            "status": measure_status,
            "introduced_date": active_measure.get("introduced_date"),
            "last_action": str(active_measure.get("last_action", "")).strip(),
            "last_action_date": active_measure.get("last_action_date"),
            "official_url": str(active_measure.get("official_url", "")).strip(),
        }
    else:
        active_measure = None

    previous_status = previous.get("status", "unknown")
    if previous_status != status:
        history = list(previous.get("status_history", []))
        history.append(
            {
                "from": previous_status,
                "to": status,
                "changed_at": now_iso(),
                "summary": str(candidate.get("status_summary", "")).strip(),
            }
        )
        record["status_history"] = history[-30:]

    record.update(
        {
            "status": status,
            "status_summary": str(candidate.get("status_summary", "")).strip()
            or "No clear statewide determination was established.",
            "legalized_date": legalized_date if status == "legal" else None,
            "active_measure": active_measure if status == "under_consideration" else None,
            "conditions": [str(item).strip() for item in candidate.get("conditions", []) if str(item).strip()][:8],
            "sources": sources,
            "confidence": candidate.get("confidence")
            if candidate.get("confidence") in {"high", "medium", "low"}
            else "low",
            "needs_review": status == "unknown" or not has_primary,
            "last_verified": today_iso(),
        }
    )
    return record


def jurisdiction_prompt(batch: list[dict], existing: dict[str, dict]) -> str:
    current = [existing[item["code"]] for item in batch]
    names = ", ".join(f'{item["name"]} ({item["code"]})' for item in batch)
    return f"""Research the current legal status of residential balcony/plug-in solar
for exactly these U.S. jurisdictions: {names}.

Current stored records (verify them; do not assume they are correct):
{json.dumps(current, ensure_ascii=False)}

Search official legislative, regulatory, electrical-code, and utility-commission
sources first. Secondary reporting may help discovery but cannot establish legal
or illegal status by itself.

Return exactly:
{{
  "jurisdictions": [
    {{
      "code": "two-letter code",
      "status": "legal | under_consideration | illegal | unknown",
      "status_summary": "plain-language explanation",
      "legalized_date": "YYYY-MM-DD or null",
      "active_measure": {{
        "identifier": "bill, docket, or proceeding number",
        "title": "official title",
        "status": "introduced | in_committee | passed_one_chamber | passed_legislature | signed | effective | failed | withdrawn | study_or_rulemaking | unknown",
        "introduced_date": "YYYY-MM-DD",
        "last_action": "latest action",
        "last_action_date": "YYYY-MM-DD or null",
        "official_url": "https URL"
      }} or null,
      "conditions": ["important consumer condition"],
      "sources": [
        {{"title":"...","url":"https://...","publisher":"...","published_at":"YYYY-MM-DD or null","source_type":"primary | secondary"}}
      ],
      "confidence": "high | medium | low"
    }}
  ],
  "legislation": [
    {{
      "jurisdiction_code": "...",
      "identifier": "...",
      "title": "...",
      "summary": "what the measure would do for consumers",
      "status": "introduced | in_committee | passed_one_chamber | passed_legislature | signed | effective | failed | withdrawn | study_or_rulemaking | unknown",
      "introduced_date": "YYYY-MM-DD or null",
      "last_action": "...",
      "last_action_date": "YYYY-MM-DD or null",
      "effective_date": "YYYY-MM-DD or null",
      "official_url": "https://...",
      "sources": []
    }}
  ]
}}

Include every requested jurisdiction exactly once. Return only JSON.
"""


def legislation_key(measure: dict) -> str:
    return f'{measure.get("jurisdiction_code", "")}::{str(measure.get("identifier", "")).lower()}'


def normalize_measure(candidate: dict, previous: dict | None = None) -> dict | None:
    code = str(candidate.get("jurisdiction_code", "")).upper()
    identifier = str(candidate.get("identifier", "")).strip()
    if code not in {item["code"] for item in JURISDICTIONS} or not identifier:
        return None
    status = candidate.get("status", "unknown")
    if status not in VALID_BILL_STATUSES:
        status = "unknown"
    record = deepcopy(previous or {})
    history = list(record.get("history", []))
    if previous and previous.get("status") != status:
        history.append(
            {
                "from": previous.get("status"),
                "to": status,
                "changed_at": now_iso(),
                "last_action": candidate.get("last_action"),
            }
        )
    record.update(
        {
            "jurisdiction_code": code,
            "identifier": identifier,
            "title": str(candidate.get("title", "")).strip(),
            "summary": str(candidate.get("summary", "")).strip(),
            "status": status,
            "introduced_date": candidate.get("introduced_date"),
            "last_action": str(candidate.get("last_action", "")).strip(),
            "last_action_date": candidate.get("last_action_date"),
            "effective_date": candidate.get("effective_date"),
            "official_url": str(candidate.get("official_url", "")).strip(),
            "sources": normalize_sources(candidate.get("sources", [])),
            "history": history[-30:],
            "last_verified": today_iso(),
        }
    )
    return record


def merge_measures(existing: list[dict], candidates: list[dict]) -> list[dict]:
    by_key = {legislation_key(item): item for item in existing}
    for candidate in candidates:
        if not isinstance(candidate, dict):
            continue
        key = legislation_key(candidate)
        normalized = normalize_measure(candidate, by_key.get(key))
        if normalized:
            by_key[legislation_key(normalized)] = normalized
    return sorted(
        by_key.values(),
        key=lambda item: (item.get("last_action_date") or item.get("introduced_date") or ""),
        reverse=True,
    )


def research_jurisdictions(datasets: dict, batch_size: int) -> list[dict]:
    jurisdiction_data = datasets["jurisdictions"]
    by_code = {item["code"]: item for item in jurisdiction_data["jurisdictions"]}
    all_measures = list(datasets["legislation"].get("measures", []))
    changes = []

    batches = list(chunks(JURISDICTIONS, batch_size))
    for index, batch in enumerate(batches, start=1):
        print(f"  Jurisdictions {index}/{len(batches)}: {', '.join(item['code'] for item in batch)}")
        result = call_research_model(jurisdiction_prompt(batch, by_code))
        returned = {
            item.get("code", "").upper(): item
            for item in result.get("jurisdictions", [])
            if isinstance(item, dict)
        }
        for config in batch:
            candidate = returned.get(config["code"])
            if not candidate:
                continue
            before = by_code[config["code"]]
            after = normalize_jurisdiction(candidate, before)
            by_code[config["code"]] = after
            if before.get("status") != after.get("status"):
                changes.append(
                    {
                        "type": "jurisdiction_status",
                        "code": config["code"],
                        "name": config["name"],
                        "from": before.get("status"),
                        "to": after.get("status"),
                        "summary": after.get("status_summary"),
                    }
                )
        all_measures = merge_measures(all_measures, result.get("legislation", []))
        time.sleep(1)

    jurisdiction_data["jurisdictions"] = [by_code[item["code"]] for item in JURISDICTIONS]
    jurisdiction_data["generated_at"] = now_iso()
    datasets["legislation"]["measures"] = all_measures
    datasets["legislation"]["generated_at"] = now_iso()
    return changes


def product_key(product: dict) -> str:
    return f'{str(product.get("manufacturer", "")).lower()}::{str(product.get("model", "")).lower()}'


def normalize_product(candidate: dict, previous: dict | None = None) -> dict | None:
    manufacturer = str(candidate.get("manufacturer", "")).strip()
    model = str(candidate.get("model", "")).strip()
    product_type = candidate.get("product_type")
    if not manufacturer or not model or product_type not in {"microinverter", "portable_panel"}:
        return None
    sources = normalize_sources(candidate.get("sources", []))
    if not sources:
        return None
    record = deepcopy(previous or {})
    record.update(
        {
            "manufacturer": manufacturer,
            "model": model,
            "product_type": product_type,
            "status": candidate.get("status")
            if candidate.get("status") in {"active", "updated", "recalled", "discontinued", "unknown"}
            else "unknown",
            "balcony_solar_suitable": bool(candidate.get("balcony_solar_suitable")),
            "suitability_summary": str(candidate.get("suitability_summary", "")).strip(),
            "consumer_summary": str(candidate.get("consumer_summary", "")).strip(),
            "specifications": candidate.get("specifications", {})
            if isinstance(candidate.get("specifications"), dict)
            else {},
            "certifications": [str(value).strip() for value in candidate.get("certifications", []) if str(value).strip()],
            "cautions": [str(value).strip() for value in candidate.get("cautions", []) if str(value).strip()],
            "sources": sources,
            "first_seen": record.get("first_seen") or today_iso(),
            "last_verified": today_iso(),
        }
    )
    return record if record["balcony_solar_suitable"] else None


def research_products(datasets: dict) -> list[dict]:
    existing = datasets["products"].get("products", [])
    compact_existing = [
        {
            "manufacturer": item.get("manufacturer"),
            "model": item.get("model"),
            "product_type": item.get("product_type"),
            "status": item.get("status"),
            "last_verified": item.get("last_verified"),
        }
        for item in existing
    ]
    prompt = f"""Research products and product developments relevant to U.S.
residential balcony solar during the last 30 days. Include only microinverters
that are plausibly suitable for this definition, plus portable solar panels
intended for such systems: {BALCONY_SOLAR_DEFINITION}

Verify current products when possible. Exclude conventional rooftop-only string
inverters, utility-scale products, portable power stations without relevant solar
panels, and microinverters that have no plausible plug-in/balcony application.
Capture launches, firmware or hardware updates, certifications, recalls, safety
notices, and discontinuations. Product documentation may establish specifications;
independent or government sources are preferred for safety claims.

Previously known products:
{json.dumps(compact_existing, ensure_ascii=False)}

Return:
{{"products":[{{
  "manufacturer":"...", "model":"...",
  "product_type":"microinverter | portable_panel",
  "status":"active | updated | recalled | discontinued | unknown",
  "balcony_solar_suitable":true,
  "suitability_summary":"why it fits the defined scope",
  "consumer_summary":"plain-language description",
  "specifications":{{"rated_output_watts":null,"input_watts":null,"grid_voltage":"...","connectivity":"..."}},
  "certifications":["only explicitly documented certifications"],
  "cautions":["important caveat"],
  "sources":[{{"title":"...","url":"https://...","publisher":"...","published_at":"YYYY-MM-DD or null","source_type":"manufacturer | primary | secondary"}}]
}}]}}

Return only JSON.
"""
    result = call_research_model(prompt)
    by_key = {product_key(item): item for item in existing}
    changes = []
    for candidate in result.get("products", []):
        if not isinstance(candidate, dict):
            continue
        normalized = normalize_product(candidate, by_key.get(product_key(candidate)))
        if not normalized:
            continue
        key = product_key(normalized)
        previous = by_key.get(key)
        by_key[key] = normalized
        if not previous:
            changes.append(
                {
                    "type": "new_product",
                    "name": f'{normalized["manufacturer"]} {normalized["model"]}',
                    "summary": normalized["consumer_summary"],
                }
            )
        elif previous.get("status") != normalized.get("status"):
            changes.append(
                {
                    "type": "product_update",
                    "name": f'{normalized["manufacturer"]} {normalized["model"]}',
                    "summary": normalized["consumer_summary"],
                }
            )
    datasets["products"]["products"] = sorted(
        by_key.values(), key=lambda item: (item.get("manufacturer", ""), item.get("model", ""))
    )
    datasets["products"]["generated_at"] = now_iso()
    return changes


def google_news_url(query: str) -> str:
    return (
        "https://news.google.com/rss/search"
        f"?q={quote_plus(query)}&hl=en-US&gl=US&ceid=US:en"
    )


def entry_datetime(entry: dict) -> datetime | None:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if not parsed:
        return None
    return datetime(*parsed[:6], tzinfo=timezone.utc)


def fetch_article_candidates(hours: int) -> list[dict]:
    import feedparser

    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    candidates = []
    seen = set()
    for requested_topic, queries in ARTICLE_QUERIES.items():
        for query in queries:
            feed = feedparser.parse(google_news_url(query), agent=FEED_USER_AGENT)
            for entry in feed.entries[:12]:
                published = entry_datetime(entry)
                if published and published < cutoff:
                    continue
                title = re.sub(r"\s+", " ", str(entry.get("title", ""))).strip()
                link = str(entry.get("link", "")).strip()
                key = re.sub(r"[^a-z0-9]", "", title.lower())[:100]
                if not title or key in seen:
                    continue
                seen.add(key)
                candidates.append(
                    {
                        "title": title,
                        "url": link,
                        "publisher": str(entry.get("source", {}).get("title", "Google News"))
                        if isinstance(entry.get("source"), dict)
                        else "Google News",
                        "published_at": published.date().isoformat() if published else None,
                        "summary": re.sub(r"<[^>]+>", " ", str(entry.get("summary", "")))[:500].strip(),
                        "requested_topic": requested_topic,
                    }
                )
            time.sleep(0.15)
    return candidates


def classify_articles(candidates: list[dict], existing: list[dict]) -> list[dict]:
    if not candidates:
        return existing
    prompt = f"""Classify these recent article candidates for a public U.S.
Balcony Solar resource. Keep only genuinely relevant items. Favor useful consumer
information and substantive developments over promotional content.

Candidates:
{json.dumps(candidates, ensure_ascii=False)}

Return:
{{"articles":[{{
  "title":"preserve candidate title",
  "url":"preserve candidate URL",
  "publisher":"...",
  "published_at":"YYYY-MM-DD or null",
  "category":"microinverter | legislation | explainer | safety | success_story | innovative_use",
  "summary":"one factual sentence",
  "why_it_matters":"one consumer-focused sentence",
  "consumer_takeaway":"one sentence",
  "technical_level":"beginner | intermediate | technical",
  "geography":{{"country":"United States or other","jurisdiction_codes":[]}},
  "source_quality":"primary | manufacturer | established_reporting | independent | anecdotal"
}}]}}

Do not provide step-by-step electrical installation instructions. Return JSON only.
"""
    result = call_research_model(prompt)
    by_url = {item.get("url"): item for item in existing if item.get("url")}
    candidate_urls = {item["url"] for item in candidates}
    valid_categories = {
        "microinverter",
        "legislation",
        "explainer",
        "safety",
        "success_story",
        "innovative_use",
    }
    for item in result.get("articles", []):
        if not isinstance(item, dict) or item.get("url") not in candidate_urls:
            continue
        if item.get("category") not in valid_categories:
            continue
        normalized = {
            "title": str(item.get("title", "")).strip(),
            "url": item["url"],
            "publisher": str(item.get("publisher", "")).strip(),
            "published_at": item.get("published_at"),
            "category": item["category"],
            "summary": str(item.get("summary", "")).strip(),
            "why_it_matters": str(item.get("why_it_matters", "")).strip(),
            "consumer_takeaway": str(item.get("consumer_takeaway", "")).strip(),
            "technical_level": item.get("technical_level")
            if item.get("technical_level") in {"beginner", "intermediate", "technical"}
            else "beginner",
            "geography": item.get("geography", {}),
            "source_quality": item.get("source_quality", "independent"),
            "first_seen": by_url.get(item["url"], {}).get("first_seen") or today_iso(),
        }
        by_url[item["url"]] = normalized
    return sorted(
        by_url.values(),
        key=lambda item: item.get("published_at") or item.get("first_seen") or "",
        reverse=True,
    )[:MAX_ARTICLES]


def research_military_housing(datasets: dict) -> None:
    current = datasets["jurisdictions"].get("military_housing", {})
    prompt = f"""Research newly published U.S. guidance relevant to residents who
want to use balcony/plug-in solar in government-owned or privatized housing on
military installations. Do not research operational military infrastructure.

Account for host-state law, installation policy, privatized housing-provider
leases, approval requirements, and serving utilities. Never infer permission
when a policy is not public.

Current record:
{json.dumps(current, ensure_ascii=False)}

Return:
{{"military_housing":{{
  "summary":"plain-language national overview",
  "installations":[{{
    "name":"...", "state_code":"...",
    "status":"allowed | prohibited | approval_required | unknown",
    "summary":"...", "housing_operator":"... or null",
    "sources":[{{"title":"...","url":"https://...","publisher":"...","published_at":"YYYY-MM-DD or null","source_type":"primary | secondary"}}],
    "last_verified":"YYYY-MM-DD"
  }}],
  "sources":[]
}}}}
Return only JSON.
"""
    result = call_research_model(prompt).get("military_housing", {})
    installations = []
    for item in result.get("installations", []):
        if not isinstance(item, dict):
            continue
        status = item.get("status")
        if status not in {"allowed", "prohibited", "approval_required", "unknown"}:
            status = "unknown"
        sources = normalize_sources(item.get("sources", []))
        if status in {"allowed", "prohibited"} and not any(source_is_primary(s) for s in sources):
            status = "unknown"
        installations.append(
            {
                "name": str(item.get("name", "")).strip(),
                "state_code": str(item.get("state_code", "")).upper(),
                "status": status,
                "summary": str(item.get("summary", "")).strip(),
                "housing_operator": item.get("housing_operator"),
                "sources": sources,
                "last_verified": item.get("last_verified") or today_iso(),
            }
        )
    current.update(
        {
            "scope": "Residential use in government-owned or privatized housing on U.S. military installations.",
            "summary": str(result.get("summary", current.get("summary", ""))).strip(),
            "installations": installations,
            "sources": normalize_sources(result.get("sources", [])),
            "last_verified": today_iso(),
        }
    )
    datasets["jurisdictions"]["military_housing"] = current


def build_feed(datasets: dict, changes: list[dict]) -> dict:
    jurisdictions = datasets["jurisdictions"]["jurisdictions"]
    counts = {status: 0 for status in VALID_LEGAL_STATUSES}
    for item in jurisdictions:
        counts[item.get("status", "unknown")] += 1
    latest_articles = datasets["articles"].get("articles", [])[:24]
    active_measures = [
        item
        for item in datasets["legislation"].get("measures", [])
        if item.get("status")
        in {"introduced", "in_committee", "passed_one_chamber", "passed_legislature", "study_or_rulemaking"}
    ]
    return {
        "schema_version": 1,
        "generated_at": now_iso(),
        "title": "Balcony Solar Beat",
        "summary": "Consumer-focused tracking of U.S. plug-in solar legality, products, and practical learning resources.",
        "jurisdiction_counts": counts,
        "changes": changes,
        "active_legislation": active_measures[:20],
        "latest_articles": latest_articles,
    }


def save_datasets(datasets: dict, changes: list[dict] | None = None) -> None:
    for value in datasets.values():
        value["generated_at"] = now_iso()
    write_json(JURISDICTIONS_FILE, datasets["jurisdictions"])
    write_json(LEGISLATION_FILE, datasets["legislation"])
    write_json(PRODUCTS_FILE, datasets["products"])
    write_json(ARTICLES_FILE, datasets["articles"])

    feed = build_feed(datasets, changes or [])
    write_json(FEED_FILE, feed)
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    write_json(HISTORY_DIR / f"intel_feed_{today_iso()}.json", feed)

    PUBLIC_DATA_DIR.mkdir(parents=True, exist_ok=True)
    for source in (JURISDICTIONS_FILE, LEGISLATION_FILE, PRODUCTS_FILE, ARTICLES_FILE, FEED_FILE):
        shutil.copyfile(source, PUBLIC_DATA_DIR / source.name)


def run(args) -> None:
    datasets = initialize_datasets()
    if args.init_only:
        print("Initialized the four durable datasets and public data files.")
        return
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY is required unless --init-only is used.")

    changes = []
    if not args.skip_jurisdictions:
        print("Researching state, district, and territory status...")
        changes.extend(research_jurisdictions(datasets, args.batch_size))

    print("Researching balcony-solar-suitable products...")
    changes.extend(research_products(datasets))

    print("Collecting and classifying consumer articles...")
    candidates = fetch_article_candidates(args.hours)
    datasets["articles"]["articles"] = classify_articles(
        candidates, datasets["articles"].get("articles", [])
    )

    if not args.skip_military:
        print("Researching military housing policies...")
        research_military_housing(datasets)

    save_datasets(datasets, changes)
    print(
        f"Published {len(datasets['jurisdictions']['jurisdictions'])} jurisdictions, "
        f"{len(datasets['legislation'].get('measures', []))} measures, "
        f"{len(datasets['products'].get('products', []))} products, and "
        f"{len(datasets['articles'].get('articles', []))} articles."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Balcony Solar intelligence datasets")
    parser.add_argument("--init-only", action="store_true", help="Create empty durable datasets without API calls")
    parser.add_argument("--hours", type=int, default=DEFAULT_LOOKBACK_HOURS, help="Article lookback window")
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE, help="Jurisdictions per research call")
    parser.add_argument("--skip-jurisdictions", action="store_true", help="Skip legal-status research")
    parser.add_argument("--skip-military", action="store_true", help="Skip military-housing research")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
