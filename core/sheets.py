from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any

import pandas as pd
import streamlit as st

try:
    import gspread
    from google.oauth2.service_account import Credentials
except ImportError:  # pragma: no cover
    gspread = None
    Credentials = None

from .constants import (
    DEFAULT_RESERVED_SLUGS,
    REGISTRY_HEADERS,
    REGISTRY_SHEET,
    RESERVED_HEADERS,
    RESERVED_SHEET,
)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


# ---------------------------------------------------------------------------
# Connection
# ---------------------------------------------------------------------------
def secrets_available() -> bool:
    try:
        _ = st.secrets["gcp_service_account"]
        _ = st.secrets.get("google_sheets", {})
        return True
    except Exception:
        return False


@st.cache_resource(show_spinner=False)
def get_client():
    if not secrets_available() or gspread is None:
        return None
    info = dict(st.secrets["gcp_service_account"])
    private_key = str(info.get("private_key", ""))
    private_key = private_key.replace("\\n", "\n")
    if private_key and not private_key.endswith("\n"):
        private_key += "\n"
    info["private_key"] = private_key
    return gspread.service_account_from_dict(info, scopes=SCOPES)


@st.cache_resource(show_spinner=False)
def get_spreadsheet():
    client = get_client()
    if client is None:
        return None
    cfg = st.secrets.get("google_sheets", {})
    url = cfg.get("spreadsheet_url")
    key = cfg.get("spreadsheet_key")
    if url:
        return client.open_by_url(url)
    if key:
        return client.open_by_key(key)
    raise RuntimeError(
        "Add google_sheets.spreadsheet_url (or spreadsheet_key) to secrets."
    )


def _worksheet(name: str, headers: list[str]):
    spreadsheet = get_spreadsheet()
    if spreadsheet is None:
        return None
    try:
        ws = spreadsheet.worksheet(name)
    except gspread.WorksheetNotFound:
        ws = spreadsheet.add_worksheet(
            title=name, rows=2000, cols=len(headers)
        )
        ws.append_row(headers)
        return ws
    first_row = ws.row_values(1)
    if not first_row:
        ws.append_row(headers)
    return ws


def registry_worksheet():
    return _worksheet(REGISTRY_SHEET, REGISTRY_HEADERS)


def reserved_worksheet():
    return _worksheet(RESERVED_SHEET, RESERVED_HEADERS)


# ---------------------------------------------------------------------------
# Serialisation
# ---------------------------------------------------------------------------
def _bool_to_cell(value: Any) -> str:
    return "TRUE" if bool(value) else "FALSE"


def _cell_to_bool(value: Any) -> bool:
    return str(value).strip().lower() in {"true", "1", "yes", "y"}


def new_id() -> str:
    return uuid.uuid4().hex[:12]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace(
        "+00:00", "Z"
    )


def _record_row(record: dict[str, Any]) -> list[Any]:
    return [
        record.get("id", ""),
        record.get("created_at", ""),
        record.get("created_by", ""),
        record.get("mode", ""),
        record.get("route_type", ""),
        record.get("language", ""),
        record.get("target_country", ""),
        record.get("stock_country", ""),
        record.get("condition", ""),
        record.get("vehicle_type", ""),
        record.get("make", ""),
        record.get("body_type", ""),
        record.get("model", ""),
        record.get("product_name", ""),
        record.get("stock_id", ""),
        record.get("facet_filters", ""),
        record.get("canonical_url", ""),
        record.get("decision", ""),
        record.get("index_status", ""),
        _bool_to_cell(record.get("technical_pass", False)),
        _bool_to_cell(record.get("quality_pass", False)),
        _bool_to_cell(record.get("sitemap_eligible", False)),
        _bool_to_cell(record.get("order_valid", True)),
        record.get("reason", ""),
        record.get("reviewer", ""),
        record.get("notes", ""),
    ]


def _row_to_dict(row: dict[str, Any]) -> dict[str, Any]:
    clean = dict(row)
    for key in ("technical_pass", "quality_pass", "sitemap_eligible", "order_valid"):
        clean[key] = _cell_to_bool(clean.get(key, ""))
    return clean


# ---------------------------------------------------------------------------
# Demo fallback (no secrets configured)
# ---------------------------------------------------------------------------
def _demo_registry() -> list[dict[str, Any]]:
    st.session_state.setdefault("demo_registry", [])
    return st.session_state["demo_registry"]


def _demo_reserved() -> list[dict[str, Any]]:
    if "demo_reserved" not in st.session_state:
        st.session_state["demo_reserved"] = [dict(x) for x in DEFAULT_RESERVED_SLUGS]
    return st.session_state["demo_reserved"]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
@st.cache_data(ttl=15, show_spinner=False)
def load_records() -> list[dict[str, Any]]:
    if not secrets_available():
        return []
    ws = registry_worksheet()
    if ws is None:
        return []
    values = ws.get_all_records()
    return [_row_to_dict(row) for row in values]


def add_record(record: dict[str, Any]) -> dict[str, Any]:
    record = dict(record)
    record.setdefault("id", new_id())
    record.setdefault("created_at", utc_now())
    record.setdefault("quality_pass", False)
    record.setdefault("reviewer", "")

    if not secrets_available():
        demo = _demo_registry()
        demo.append(record)
        return record

    ws = registry_worksheet()
    if ws is None:
        raise RuntimeError("Google Sheets connection is not available.")
    ws.append_row(_record_row(record), value_input_option="USER_ENTERED")
    load_records.clear()
    return record


def update_quality_approval(
    record_id: str, approved: bool, reviewer: str = ""
) -> bool:
    if not secrets_available():
        for row in _demo_registry():
            if row.get("id") == record_id:
                row["quality_pass"] = bool(approved)
                if reviewer:
                    row["reviewer"] = reviewer
                return True
        return False

    ws = registry_worksheet()
    if ws is None:
        return False

    id_col = ws.col_values(1)
    try:
        row_number = id_col.index(record_id) + 1
    except ValueError:
        return False

    quality_col = REGISTRY_HEADERS.index("quality_pass") + 1
    reviewer_col = REGISTRY_HEADERS.index("reviewer") + 1
    sitemap_col = REGISTRY_HEADERS.index("sitemap_eligible") + 1

    ws.update_cell(row_number, quality_col, _bool_to_cell(approved))
    if reviewer:
        ws.update_cell(row_number, reviewer_col, reviewer)

    # Recompute sitemap eligibility from the row.
    row_values = ws.row_values(row_number)
    def cell(name: str) -> str:
        return row_values[REGISTRY_HEADERS.index(name)]

    decision = cell("decision")
    technical = _cell_to_bool(cell("technical_pass"))
    sitemap = decision == "INDEX" and technical and bool(approved)
    ws.update_cell(row_number, sitemap_col, _bool_to_cell(sitemap))

    load_records.clear()
    return True


def registry_dataframe() -> pd.DataFrame:
    records = _demo_registry() if not secrets_available() else load_records()
    if not records:
        return pd.DataFrame(columns=REGISTRY_HEADERS)
    df = pd.DataFrame(records)
    for column in REGISTRY_HEADERS:
        if column not in df.columns:
            df[column] = ""
    return df[REGISTRY_HEADERS]


# ---------------------------------------------------------------------------
# Reserved slugs
# ---------------------------------------------------------------------------
@st.cache_data(ttl=30, show_spinner=False)
def load_reserved_slugs() -> list[dict[str, Any]]:
    if not secrets_available():
        return []
    ws = reserved_worksheet()
    if ws is None:
        return []
    return ws.get_all_records()


def add_reserved_slug(
    slug: str, slug_type: str, notes: str, created_by: str
) -> None:
    row = {
        "slug": slug,
        "slug_type": slug_type,
        "notes": notes,
        "created_at": utc_now(),
        "created_by": created_by,
    }
    if not secrets_available():
        _demo_reserved().append(row)
        return
    ws = reserved_worksheet()
    if ws is None:
        raise RuntimeError("Google Sheets connection is not available.")
    ws.append_row(
        [row["slug"], row["slug_type"], row["notes"], row["created_at"], row["created_by"]],
        value_input_option="USER_ENTERED",
    )
    load_reserved_slugs.clear()


def reserved_slug_values() -> set[str]:
    values = {x["slug"] for x in DEFAULT_RESERVED_SLUGS}
    if secrets_available():
        for row in load_reserved_slugs():
            if row.get("slug"):
                values.add(str(row["slug"]).strip().lower())
    else:
        for row in _demo_reserved():
            values.add(str(row["slug"]).strip().lower())
    return values
def add_records_bulk(records: list[dict[str, Any]]) -> int:
    """Add multiple records at once for bulk generation."""
    if not records:
        return 0
    
    if not secrets_available():
        demo = _demo_registry()
        demo.extend(records)
        return len(records)

    ws = registry_worksheet()
    if ws is None:
        raise RuntimeError("Google Sheets connection is not available.")
    
    rows = [_record_row(rec) for rec in records]
    ws.append_rows(rows, value_input_option="USER_ENTERED")
    load_records.clear()
    return len(records)
