#!/usr/bin/env python3
"""
generate_brief.py — Auto-generate a pre-call brief from CRM data (HubSpot) +
recent company news (News API), synthesized into a five-section brief by Claude.
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

import requests
from dotenv import load_dotenv

from config import (
    CLAUDE_MAX_TOKENS,
    CLAUDE_MODEL,
    HUBSPOT_BASE_URL,
    NEWS_API_BASE_URL,
    NEWS_LOOKBACK_DAYS,
    NEWS_MAX_ARTICLES,
    REQUEST_TIMEOUT_SECS,
    SYSTEM_PROMPT,
)

load_dotenv()

HUBSPOT_API_KEY = os.getenv("HUBSPOT_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")


def fetch_hubspot_deal_context(company_name: str) -> dict:
    """Search HubSpot for the company, its open deal, and primary contact."""
    if not HUBSPOT_API_KEY:
        print("[ERROR] HUBSPOT_API_KEY must be set to fetch live CRM data.")
        sys.exit(1)

    headers = {"Authorization": f"Bearer {HUBSPOT_API_KEY}", "Content-Type": "application/json"}

    company_search = requests.post(
        f"{HUBSPOT_BASE_URL}/crm/v3/objects/companies/search",
        headers=headers,
        json={
            "filterGroups": [{"filters": [{"propertyName": "name", "operator": "EQ", "value": company_name}]}],
            "properties": ["name", "domain"],
            "limit": 1,
        },
        timeout=REQUEST_TIMEOUT_SECS,
    )
    if company_search.status_code != 200:
        print(f"[ERROR] HubSpot company search failed {company_search.status_code}: {company_search.text}")
        sys.exit(1)

    results = company_search.json().get("results", [])
    if not results:
        print(f"[ERROR] No HubSpot company found matching '{company_name}'.")
        sys.exit(1)

    company_id = results[0]["id"]

    deals_resp = requests.get(
        f"{HUBSPOT_BASE_URL}/crm/v3/objects/companies/{company_id}/associations/deals",
        headers=headers,
        timeout=REQUEST_TIMEOUT_SECS,
    )
    deal_ids = [r["id"] for r in deals_resp.json().get("results", [])] if deals_resp.status_code == 200 else []

    deal_data = {}
    if deal_ids:
        deal_resp = requests.get(
            f"{HUBSPOT_BASE_URL}/crm/v3/objects/deals/{deal_ids[0]}",
            headers=headers,
            params={"properties": "dealname,dealstage,amount,createdate,notes_last_updated"},
            timeout=REQUEST_TIMEOUT_SECS,
        )
        if deal_resp.status_code == 200:
            deal_data = deal_resp.json().get("properties", {})

    return {"company": company_name, "hubspot_company_id": company_id, "deal": deal_data}


def load_demo_crm() -> dict:
    with open("sample_contact.json", "r", encoding="utf-8") as f:
        return json.load(f)


def fetch_recent_news(company_name: str) -> list:
    """Fetch recent news articles about the company via News API."""
    if not NEWS_API_KEY:
        print("[ERROR] NEWS_API_KEY must be set to fetch live news.")
        sys.exit(1)

    from_date = (datetime.utcnow() - timedelta(days=NEWS_LOOKBACK_DAYS)).strftime("%Y-%m-%d")
    resp = requests.get(
        NEWS_API_BASE_URL,
        params={
            "q": company_name,
            "from": from_date,
            "sortBy": "publishedAt",
            "pageSize": NEWS_MAX_ARTICLES,
            "apiKey": NEWS_API_KEY,
        },
        timeout=REQUEST_TIMEOUT_SECS,
    )
    if resp.status_code != 200:
        print(f"[ERROR] News API request failed {resp.status_code}: {resp.text}")
        sys.exit(1)

    articles = resp.json().get("articles", [])
    return [
        {
            "title": a.get("title", ""),
            "source": (a.get("source") or {}).get("name", ""),
            "publishedAt": a.get("publishedAt", ""),
            "summary": a.get("description", ""),
        }
        for a in articles
    ]


def load_demo_news() -> list:
    with open("sample_news.json", "r", encoding="utf-8") as f:
        return json.load(f)


def synthesize_brief_claude(crm_data: dict, news: list) -> str:
    from anthropic import Anthropic

    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    user_content = json.dumps({"crm_data": crm_data, "recent_news": news}, indent=2)
    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=CLAUDE_MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )
    return message.content[0].text.strip()


def load_demo_brief() -> str:
    with open("sample_brief.md", "r", encoding="utf-8") as f:
        return f.read().strip()


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "brief"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate a pre-call brief from CRM data + recent company news."
    )
    parser.add_argument("--company", help="Company name to pull CRM data and news for")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run offline using bundled sample CRM/news data — no API calls made",
    )
    parser.add_argument("--output", help="Output path for the brief (default: briefs/<slug>.md)")
    return parser.parse_args()


def main():
    args = parse_args()

    if not args.demo and not args.company:
        print("[ERROR] --company is required (or pass --demo to run offline).")
        sys.exit(1)

    if args.demo:
        print("[DEMO MODE] Using bundled sample_contact.json + sample_news.json — no API calls made.\n")
        crm_data = load_demo_crm()
        news = load_demo_news()
        brief = load_demo_brief()
        company_name = crm_data["company"]
    else:
        company_name = args.company
        print(f"[INFO] Fetching HubSpot CRM data for '{company_name}'...")
        crm_data = fetch_hubspot_deal_context(company_name)

        print(f"[INFO] Fetching recent news for '{company_name}'...")
        news = fetch_recent_news(company_name)

        print(f"[INFO] Synthesizing brief via Claude ({CLAUDE_MODEL})...")
        brief = synthesize_brief_claude(crm_data, news)

    output_path = args.output or os.path.join("briefs", f"{slugify(company_name)}.md")
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    header = f"# Pre-Call Brief: {company_name}\n\nGenerated {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n---\n\n"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(header + brief + "\n")

    print(f"\n[INFO] Brief saved to {output_path}\n")
    print("=" * 60)
    print(header + brief)
    print("=" * 60)


if __name__ == "__main__":
    main()
