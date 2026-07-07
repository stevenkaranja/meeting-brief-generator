"""
config.py — Settings for meeting-brief-generator.
"""

CLAUDE_MODEL = "claude-sonnet-4-5"
CLAUDE_MAX_TOKENS = 900

NEWS_API_BASE_URL = "https://newsapi.org/v2/everything"
NEWS_LOOKBACK_DAYS = 30
NEWS_MAX_ARTICLES = 5

HUBSPOT_BASE_URL = "https://api.hubapi.com"
REQUEST_TIMEOUT_SECS = 20

BRIEF_SECTIONS = [
    "Deal Context",
    "Recent Company News",
    "Talking Points",
    "Likely Objections to Prepare For",
    "Recommended Agenda",
]

SYSTEM_PROMPT = f"""You are a sales enablement assistant. Given (1) CRM deal/contact data \
and (2) recent news articles about the company, write a pre-call brief a rep can read in \
under two minutes right before the meeting.

Use exactly these five sections, each concise, as Markdown '## ' headers:
{", ".join(BRIEF_SECTIONS)}.

- Deal Context: current deal stage, value, key contacts, and where the deal has stalled or progressed.
- Recent Company News: summarize only the news actually provided — do not invent events.
- Talking Points: 2-4 specific things to bring up, tied to the CRM data or the news.
- Likely Objections to Prepare For: based on deal stage/history, what pushback to expect.
- Recommended Agenda: a short 3-4 item running order for the call.

Ground every claim in the provided CRM data and news articles. If news coverage is thin, say so \
rather than fabricating events.
"""
