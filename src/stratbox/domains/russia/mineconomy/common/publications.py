"""Fixed scope of the read-only publisher index."""
SOURCE_ID = "mineconomy.socioeconomic_forecasts"
TITLE = "Прогнозы социально-экономического развития"
LANDING_URL = "https://www.economy.gov.ru/material/directions/makroec/prognozy_socialno_ekonomicheskogo_razvitiya/"
INDEX_URL = LANDING_URL
SETTINGS = {
    "source_id": SOURCE_ID,
    "index_url": INDEX_URL,
    "timezone": "Europe/Moscow",
    "fallback_offset_hours": 3,
    "headers": {"accept": "text/html,application/xhtml+xml"},
}
