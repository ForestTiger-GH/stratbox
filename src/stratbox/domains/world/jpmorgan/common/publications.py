"""Fixed scope of the read-only publisher index."""
SOURCE_ID = "jpmorgan.global_research"
TITLE = "J.P. Morgan Global Research"
LANDING_URL = "https://www.jpmorgan.com/insights/research"
INDEX_URL = "https://www.jpmorgan.com/services/json/v1/dynamic-grid.service/parent=jpmorgan/global/US/en/insights/research&comp=root/content-parsys/dynamic_grid_copy_co&page=p1.json"
SETTINGS = {
    "source_id": SOURCE_ID,
    "index_url": INDEX_URL,
    "timezone": "America/New_York",
    "fallback_offset_hours": -5,
    "headers": {"accept": "application/json, text/plain, */*", "referer": LANDING_URL},
}
