from __future__ import annotations

BASE_HOST = "https://www.universalmotorsltd.com"

LANGUAGES = [
    {"code": "en", "label": "English",    "folder": "",    "priority": 1},
    {"code": "fr", "label": "French",     "folder": "/fr/", "priority": 1},
    {"code": "es", "label": "Spanish",    "folder": "/es/", "priority": 1},
    {"code": "pt", "label": "Portuguese", "folder": "/pt/", "priority": 1},
    {"code": "sw", "label": "Swahili",    "folder": "/sw/", "priority": 1},
    {"code": "de", "label": "German",     "folder": "/de/", "priority": 2},
    {"code": "nl", "label": "Dutch",      "folder": "/nl/", "priority": 2},
    {"code": "pl", "label": "Polish",     "folder": "/pl/", "priority": 2},
]
LANGUAGE_CODES = [x["code"] for x in LANGUAGES]
LANGUAGE_LABEL = {x["code"]: x["label"] for x in LANGUAGES}

STOCK_COUNTRIES = [
    "japan", "germany", "united-kingdom", "united-states", "south-korea",
    "china", "thailand", "singapore", "united-arab-emirates", "south-africa",
]

TARGET_COUNTRIES = [
    "zimbabwe", "kenya", "tanzania", "uganda", "germany", "japan", "france",
    "chile", "paraguay", "dominican-republic", "angola", "mozambique",
    "netherlands", "suriname", "poland", "canada", "ireland", "united-kingdom",
    "saint-martin", "cote-divoire", "democratic-republic-of-the-congo",
    "republic-of-the-congo", "saint-vincent-and-the-grenadines",
]

VEHICLE_CONDITIONS = ["used", "new"]
VEHICLE_TYPES = ["cars", "trucks", "machinery"]
BODY_TYPES = [
    "hatchback", "sedan", "suv", "pickup", "van", "truck", "bus",
    "coupe", "wagon", "convertible",
]

# Exact order from the user's live URLs
FACET_ORDER = [
    "make",
    "body_type",
    "steering",
    "transmission",
    "drive",
    "fuel",
    "color",
    "model",
    "year",
    "engine",
    "mileage"
]
FACET_KEYS = set(FACET_ORDER)

INDEX_CONTROL_FILTERS = ["make", "body_type", "model"]
RESTRICTED_FILTERS = [
    "steering", "transmission", "drive", "fuel", 
    "color", "year", "engine", "mileage"
]

FACET_LABELS = {
    "make": "Make",
    "body_type": "Body Type",
    "steering": "Steering",
    "transmission": "Transmission",
    "drive": "Drive",
    "fuel": "Fuel",
    "color": "Color",
    "model": "Model",
    "year": "Year",
    "engine": "Engine",
    "mileage": "Mileage",
}

# Exact strings from your live URLs
FACET_VALUE_OPTIONS = {
    "steering": ["right-hand", "left-hand"],
    "transmission": ["automatic", "manual"],
    "drive": ["2wd", "4wd", "awd"],
    "fuel": ["hybrid-petrol", "petrol", "diesel", "electric"],
    "color": ["white", "black", "silver", "grey", "blue", "red", "other"],
    "year": ["year-2017-2025", "year-2010-2016"],
    "engine": ["engine-1300-1500", "engine-1500-2000", "engine-2000-3000"],
    "mileage": ["mileage-0-10000", "mileage-10000-60000", "mileage-60000-100000"]
}

STOCK_ID_PATTERN = r"^[a-z0-9]{3,24}$"

REGISTRY_SHEET = "URL Registry"
RESERVED_SHEET = "Reserved Slugs"

REGISTRY_HEADERS = [
    "id", "created_at", "created_by", "mode", "route_type", "language",
    "target_country", "stock_country", "condition", "vehicle_type", "make",
    "body_type", "model", "product_name", "stock_id", "facet_filters",
    "canonical_url", "decision", "index_status", "technical_pass",
    "quality_pass", "sitemap_eligible", "order_valid", "reason",
    "reviewer", "notes",
]

RESERVED_HEADERS = ["slug", "slug_type", "notes", "created_at", "created_by"]

DEFAULT_RESERVED_SLUGS = [
    {"slug": "congo", "slug_type": "forbidden", "notes": "Ambiguous. Use democratic-republic-of-the-congo or republic-of-the-congo."},
    {"slug": "admin", "slug_type": "system", "notes": "WordPress/system slug."},
    {"slug": "wp-admin", "slug_type": "system", "notes": "WordPress/system slug."},
    {"slug": "cart", "slug_type": "system", "notes": "Commerce route."},
    {"slug": "checkout", "slug_type": "system", "notes": "Commerce route."},
    {"slug": "search", "slug_type": "system", "notes": "Site search route."},
    {"slug": "api", "slug_type": "system", "notes": "Application route."},
]
