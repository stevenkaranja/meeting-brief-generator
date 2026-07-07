# Meeting Brief Generator

Point it at a company name, get back a five-section pre-call brief a rep can read in under two minutes right before the meeting — deal context pulled from HubSpot, recent news pulled from News API, synthesized into talking points, likely objections, and a recommended agenda by Claude.

Ships with a `--demo` mode that runs fully offline against a bundled CRM/news fixture, so you can see real output before wiring up three separate API keys.

---

## How it works

```
Company name
     │
     ├──────────────┬───────────────────┐
     ▼               ▼                   
┌───────────┐  ┌──────────────┐
│  HubSpot   │  │  News API     │  deal stage, amount, contact notes,
│  CRM API   │  │  (last 30d)   │  deal history  +  recent articles
└─────┬─────┘  └──────┬───────┘
      └────────┬───────┘
                ▼
      ┌─────────────────────┐
      │  Claude (claude-sonnet-4-5) │  synthesizes both sources into a
      │                              │  5-section brief, grounded in the data
      └─────────┬────────────────┘
                ▼
       briefs/<slug>.md  +  printed to stdout
```

---

## Setup

```bash
git clone https://github.com/stevenkaranja/meeting-brief-generator.git
cd meeting-brief-generator
pip install -r requirements.txt
cp .env.example .env   # fill in HUBSPOT_API_KEY, ANTHROPIC_API_KEY, NEWS_API_KEY
```

---

## Usage

### Try it offline first (no API keys needed)

```bash
python generate_brief.py --demo
```

### Generate a real pre-call brief

```bash
python generate_brief.py --company "Acme Corp"
```

```
usage: generate_brief.py [-h] [--company COMPANY] [--demo] [--output OUTPUT]

  --company   Company name to pull CRM data and news for
  --demo      Run offline using bundled sample CRM/news data
  --output    Output path for the brief (default: briefs/<slug>.md)
```

---

## Sample Output

Running `python generate_brief.py --demo` (fictional fixture: Ledgerly, an East African fintech):

```
[DEMO MODE] Using bundled sample_contact.json + sample_news.json — no API calls made.

[INFO] Brief saved to briefs/ledgerly.md

============================================================
# Pre-Call Brief: Ledgerly

Generated 2026-07-07 18:30

---

## Deal Context

"Ledgerly — GTM Automation Suite (Annual)" is in **Demo Scheduled**, worth
**$18,000/yr**, opened 19 days ago. Primary contact Amara Okonjo (VP of
Revenue Operations) responded well to the product demo 8 days ago,
specifically the ICP scoring feature, and 3 days ago asked for a pricing
breakdown to bring to her CFO — budget approval needs CFO sign-off above
$15k/yr, so this deal is right at that threshold.

## Recent Company News

Ledgerly closed a $2.1M seed round 9 days ago earmarked for engineering
and GTM hires, was named to a "30 African fintech startups to watch in
2026" list 17 days ago, and currently has 5 open GTM roles including
RevOps Manager — consistent, multi-source signal that they're actively
scaling their go-to-market function right now.

## Talking Points

- Congratulate on the seed round and the "startups to watch" mention.
- Since they're hiring a RevOps Manager, position the tool as something
  that scales *with* the new hire.
- Amara flagged HubSpot integration depth — come prepared with specifics.
- The deal sits right at the $15k CFO-approval line — have annual vs.
  multi-year pricing options ready.

## Likely Objections to Prepare For

- CFO pushback on spend given the modest seed size — bring ROI framing.
- "Can we just build this in-house" — have a build-vs-buy comparison ready.

## Recommended Agenda

1. Quick congrats on funding + new GTM roles (30 seconds, builds rapport)
2. Answer the HubSpot integration depth question directly
3. Walk through pricing with the $15k approval threshold in mind
4. Confirm next step for getting a proposal to the CFO
============================================================
```

---

## Architecture

```
meeting-brief-generator/
├── generate_brief.py    # CLI: HubSpot deal data + News API → Claude synthesis → brief
├── config.py              # Claude/News API settings, brief prompt/sections
├── sample_contact.json    # Bundled fixture CRM data for --demo mode
├── sample_news.json       # Bundled fixture news articles for --demo mode
├── sample_brief.md        # Bundled fixture brief for --demo mode
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Limitations & Notes

- HubSpot lookup matches on exact company name via `companies/search` — a name mismatch between how the company is entered in HubSpot and what's passed on the CLI will return "no company found." Fuzzy matching isn't implemented in this version.
- Only pulls the **first** associated deal for a company. Multi-deal accounts will need `--company` runs disambiguated some other way (not yet built).
- News API's free tier only covers roughly the last month of articles and has a low daily request cap — fine for pre-call prep on one or two meetings a day, not for bulk/batch brief generation.
- Claude is instructed to say when news coverage is thin rather than invent events, but it's still a single LLM call per brief — treat it as prep material, not a verified fact sheet.
- `--demo` mode exists so this is safe to explore without spending HubSpot, Anthropic, or News API quota.

---

## Stack

- **Python 3.11+**
- **HubSpot CRM API** — deal/company/contact context
- **News API** (newsapi.org) — recent company news
- **Anthropic Claude** — `claude-sonnet-4-5` for brief synthesis
- **requests / python-dotenv**

---

## Part of the Datastag GTM Portfolio

This project is published as part of [stevenkaranja/gtm-portfolio-tracker](https://github.com/stevenkaranja/gtm-portfolio-tracker) — a collection of GTM automation and data science tools.
