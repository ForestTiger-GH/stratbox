"""Fixed scope of the read-only publisher index."""
SOURCE_ID = "domrf.analytics_archive"
TITLE = "ДОМ.РФ — все отчёты"
LANDING_URL = "https://xn--d1aqf.xn--p1ai/analytics/archive/"
INDEX_URL = "https://xn--d1aqf.xn--p1ai/api/v2/content/analytics/archive/"
SETTINGS = {
    "source_id": SOURCE_ID,
    "index_url": INDEX_URL,
    "timezone": "Europe/Moscow",
    "fallback_offset_hours": 3,
    "headers": {"accept": "application/json, text/plain, */*", "referer": LANDING_URL},
}
