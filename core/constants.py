from __future__ import annotations

BASE_HOST = "https://www.universalmotorsltd.com"

# ---------------------------------------------------------------------------
# Languages — Report 1, page 5
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# Countries. The reports name the slug rules and several examples; this list
# is intentionally editable. Add all 43 target markets here.
# ---------------------------------------------------------------------------
STOCK_COUNTRIES = [
    "Japan", "Germany", "United Kingdom", "United States", "South Korea",
    "China", "Thailand", "Singapore", "United Arab Emirates", "South Africa",
]

TARGET_COUNTRIES = [
    "Zimbabwe", "Kenya", "Tanzania", "Uganda", "Germany", "Japan", "France",
    "Chile", "Paraguay", "Dominican Republic", "Angola", "Mozambique",
    "Netherlands", "Suriname", "Poland", "Canada", "Ireland", "United Kingdom",
    "Saint Martin", "Cote d'Ivoire", "Democratic Republic of the Congo",
    "Republic of the Congo", "Saint Vincent and the Grenadines",
]

VEHICLE_CONDITIONS = ["used", "new"]
VEHICLE_TYPES = ["cars", "trucks", "machinery"]
BODY_TYPES = [
    "hatchback", "sedan", "suv", "pickup", "van", "truck", "bus",
    "coupe", "wagon", "convertible",
]

# ---------------------------------------------------------------------------
# Facet model — Report 2, pages 3 and 6.
# 3 index-control filters + 8 restricted filters = 11 dimensions.
# The exact names and order must be confirmed against Report 2 page 6.
# ---------------------------------------------------------------------------
INDEX_CONTROL_FILTERS = ["make", "body_type", "model"]
RESTRICTED_FILTERS = [
    "steering", "mileage", "year", "price",
    "transmission", "fuel", "drive", "color",
]

# Fixed canonical order. Wrong order -> 301.
FACET_ORDER = INDEX_CONTROL_FILTERS + RESTRICTED_FILTERS
FACET_KEYS = set(FACET_ORDER)

FACET_LABELS = {
    "make": "Make",
    "body_type": "Body Type",
    "model": "Model",
    "steering": "Steering",
    "mileage": "Mileage",
    "year": "Year",
    "price": "Price",
    "transmission": "Transmission",
    "fuel": "Fuel",
    "drive": "Drive",
    "color": "Color",
}

# Values for UI selects. Keep small; the engine is value-agnostic.
FACET_VALUE_OPTIONS = {
    "steering": ["right", "left"],
    "mileage": ["0-50000", "50001-100000", "100001-150000", "150001-plus"],
    "year": ["2024", "2023", "2022", "2021", "2020", "2019", "2018", "older"],
    "price": ["0-5000", "5001-10000", "10001-20000", "20001-plus"],
    "transmission": ["automatic", "manual"],
    "fuel": ["petrol", "diesel", "hybrid", "electric"],
    "drive": ["2wd", "4wd", "awd"],
    "color": ["white", "black", "silver", "grey", "blue", "red", "other"],
}

STOCK_ID_PATTERN = r"^[a-z0-9]{3,24}$"

# ---------------------------------------------------------------------------
# Sheet schema
# ---------------------------------------------------------------------------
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
