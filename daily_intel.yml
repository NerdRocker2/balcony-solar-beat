"""Configuration for Balcony Solar Beat."""

from __future__ import annotations

BALCONY_SOLAR_DEFINITION = (
    "A residential plug-in photovoltaic system that uses portable or mountable "
    "solar panels and a balcony-solar-suitable microinverter, and connects through "
    "a normal branch-circuit receptacle without the conventional rooftop-solar "
    "interconnection process."
)

LEGAL_DEFINITION = (
    "Statewide law or regulation clearly authorizes a qualifying residential "
    "plug-in photovoltaic system to connect through a normal branch-circuit "
    "receptacle without the conventional rooftop interconnection process."
)

JURISDICTIONS = [
    {"code": "AL", "name": "Alabama", "kind": "state"},
    {"code": "AK", "name": "Alaska", "kind": "state"},
    {"code": "AZ", "name": "Arizona", "kind": "state"},
    {"code": "AR", "name": "Arkansas", "kind": "state"},
    {"code": "CA", "name": "California", "kind": "state"},
    {"code": "CO", "name": "Colorado", "kind": "state"},
    {"code": "CT", "name": "Connecticut", "kind": "state"},
    {"code": "DE", "name": "Delaware", "kind": "state"},
    {"code": "DC", "name": "District of Columbia", "kind": "district"},
    {"code": "FL", "name": "Florida", "kind": "state"},
    {"code": "GA", "name": "Georgia", "kind": "state"},
    {"code": "HI", "name": "Hawaii", "kind": "state"},
    {"code": "ID", "name": "Idaho", "kind": "state"},
    {"code": "IL", "name": "Illinois", "kind": "state"},
    {"code": "IN", "name": "Indiana", "kind": "state"},
    {"code": "IA", "name": "Iowa", "kind": "state"},
    {"code": "KS", "name": "Kansas", "kind": "state"},
    {"code": "KY", "name": "Kentucky", "kind": "state"},
    {"code": "LA", "name": "Louisiana", "kind": "state"},
    {"code": "ME", "name": "Maine", "kind": "state"},
    {"code": "MD", "name": "Maryland", "kind": "state"},
    {"code": "MA", "name": "Massachusetts", "kind": "state"},
    {"code": "MI", "name": "Michigan", "kind": "state"},
    {"code": "MN", "name": "Minnesota", "kind": "state"},
    {"code": "MS", "name": "Mississippi", "kind": "state"},
    {"code": "MO", "name": "Missouri", "kind": "state"},
    {"code": "MT", "name": "Montana", "kind": "state"},
    {"code": "NE", "name": "Nebraska", "kind": "state"},
    {"code": "NV", "name": "Nevada", "kind": "state"},
    {"code": "NH", "name": "New Hampshire", "kind": "state"},
    {"code": "NJ", "name": "New Jersey", "kind": "state"},
    {"code": "NM", "name": "New Mexico", "kind": "state"},
    {"code": "NY", "name": "New York", "kind": "state"},
    {"code": "NC", "name": "North Carolina", "kind": "state"},
    {"code": "ND", "name": "North Dakota", "kind": "state"},
    {"code": "OH", "name": "Ohio", "kind": "state"},
    {"code": "OK", "name": "Oklahoma", "kind": "state"},
    {"code": "OR", "name": "Oregon", "kind": "state"},
    {"code": "PA", "name": "Pennsylvania", "kind": "state"},
    {"code": "RI", "name": "Rhode Island", "kind": "state"},
    {"code": "SC", "name": "South Carolina", "kind": "state"},
    {"code": "SD", "name": "South Dakota", "kind": "state"},
    {"code": "TN", "name": "Tennessee", "kind": "state"},
    {"code": "TX", "name": "Texas", "kind": "state"},
    {"code": "UT", "name": "Utah", "kind": "state"},
    {"code": "VT", "name": "Vermont", "kind": "state"},
    {"code": "VA", "name": "Virginia", "kind": "state"},
    {"code": "WA", "name": "Washington", "kind": "state"},
    {"code": "WV", "name": "West Virginia", "kind": "state"},
    {"code": "WI", "name": "Wisconsin", "kind": "state"},
    {"code": "WY", "name": "Wyoming", "kind": "state"},
    {"code": "PR", "name": "Puerto Rico", "kind": "territory"},
    {"code": "VI", "name": "U.S. Virgin Islands", "kind": "territory"},
    {"code": "GU", "name": "Guam", "kind": "territory"},
    {"code": "MP", "name": "Northern Mariana Islands", "kind": "territory"},
    {"code": "AS", "name": "American Samoa", "kind": "territory"},
]

VALID_LEGAL_STATUSES = {
    "legal",
    "under_consideration",
    "illegal",
    "unknown",
}

VALID_BILL_STATUSES = {
    "introduced",
    "in_committee",
    "passed_one_chamber",
    "passed_legislature",
    "signed",
    "effective",
    "failed",
    "withdrawn",
    "study_or_rulemaking",
    "unknown",
}

ARTICLE_QUERIES = {
    "microinverter": [
        "balcony solar microinverter new product OR update OR recall",
        '"plug-in solar" microinverter residential',
        '"balcony power plant" microinverter product',
    ],
    "legislation": [
        '"plug-in solar" bill OR law OR legislation United States',
        '"balcony solar" bill OR regulation state',
        'residential "plug-in photovoltaic" legislation',
    ],
    "explainer": [
        '"balcony solar" how it works OR guide OR explainer',
        '"plug-in solar" safety OR caution OR success story',
        'residential balcony solar innovative use portable panel',
    ],
}

FEED_USER_AGENT = (
    "Mozilla/5.0 (compatible; BalconySolarBeat/1.0; "
    "+https://github.com/)"
)

RESEARCH_SYSTEM = f"""You are the research engine for a public, consumer-focused
Balcony Solar information service in the United States.

Balcony solar means: {BALCONY_SOLAR_DEFINITION}

Legal means exactly: {LEGAL_DEFINITION}

Research rules:
- Prefer primary sources: legislatures, regulators, public utility commissions,
  code authorities, federal agencies, official product documentation, and safety
  agencies.
- Treat manufacturer claims as claims, not independent facts.
- Never infer that silence means legal or illegal.
- A jurisdiction is legal only with clear statewide authority and a supported
  legalization/effective date.
- Under consideration requires an active bill, formal study, or rulemaking and
  its introduction/start date.
- Illegal requires an express authoritative prohibition.
- If evidence is ambiguous, conflicting, local-only, utility-specific, or merely
  proposed, use unknown and explain why.
- Preserve source URLs. Do not invent citations, bill numbers, dates, product
  specifications, certifications, or legal conclusions.
- Focus on consumers and enthusiasts. Use plain language and avoid marketing copy.
- Installation guidance must remain high-level and should tell readers to follow
  applicable codes, product instructions, landlord rules, and utility requirements.
- Return only valid JSON without Markdown or a preamble.
"""
