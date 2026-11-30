from __future__ import annotations

import re
from typing import Any

from .constants import (
    BASE_HOST,
    FACET_KEYS,
    FACET_ORDER,
    LANGUAGE_CODES,
    STOCK_ID_PATTERN,
)


class URLBuildError(ValueError):
    """Raised when a URL cannot be built from the supplied parts."""


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------
def slugify(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip().lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[\s_/]+", "-", text)
    text = re.sub(r"[^a-z0-9-]", "", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text


def language_prefix(code: str) -> str:
    code = (code or "en").strip().lower()
    if code not in LANGUAGE_CODES:
        raise URLBuildError(f"Unsupported language code: {code}")
    return "" if code == "en" else f"/{code}"


def stock_country_slug(country: str) -> str:
    value = slugify(country)
    if not value:
        raise URLBuildError("Stock country is required.")
    return value if value.endswith("-stock") else f"{value}-stock"


def target_country_slug(country: str) -> str:
    value = slugify(country)
    if not value:
        raise URLBuildError("Target country is empty.")
    if value.endswith("-stock"):
        raise URLBuildError(
            "A target-country slug must not end in '-stock'. "
            "Use '-stock' only for stock-country slugs."
        )
    return value


def _required(value: Any, field: str) -> str:
    slug = slugify(value)
    if not slug:
        raise URLBuildError(f"{field} is required.")
    return slug


def _facet_segment(key: str, value: Any) -> str:
    if key not in FACET_KEYS:
        raise URLBuildError(f"Unknown facet key: {key}")
    slug = slugify(value)
    if not slug:
        raise URLBuildError(f"Facet '{key}' has an empty value.")
    return f"{key}-{slug}"


def ordered_facet_keys(filters: dict[str, Any] | None) -> list[str]:
    if not filters:
        return []
    result = []
    for key in FACET_ORDER:
        value = filters.get(key)
        if value is not None and str(value).strip() != "":
            result.append(key)
    return result


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------
def build_url(
    *,
    language: str = "en",
    stock_country: str,
    condition: str,
    vehicle_type: str,
    make: str,
    body_type: str,
    target_country: str | None = None,
    model: str | None = None,
    product_name: str | None = None,
    stock_id: str | None = None,
    filters: dict[str, Any] | None = None,
    mode: str = "ladder",
) -> str:
    """
    Build a canonical URL.

    mode:
      ladder   -> ends at body type
      model    -> appends model
      product  -> appends product name + stock ID (model omitted)
      facet    -> appends optional model, then facet segments in fixed order
    """
    mode = (mode or "ladder").lower()
    if mode not in {"ladder", "model", "product", "facet"}:
        raise URLBuildError(f"Unknown mode: {mode}")

    segments: list[str] = []

    prefix = language_prefix(language)
    if prefix:
        segments.append(prefix.strip("/"))

    if target_country:
        segments.append(target_country_slug(target_country))

    segments.append(stock_country_slug(stock_country))
    segments.append(_required(condition, "Condition"))
    segments.append(_required(vehicle_type, "Vehicle type"))
    segments.append(_required(make, "Make"))
    segments.append(_required(body_type, "Body type"))

    if mode in {"model", "facet"} and model:
        segments.append(_required(model, "Model"))

    if mode == "product":
        if not product_name:
            raise URLBuildError("Product name is required for a product URL.")
        if not stock_id:
            raise URLBuildError("Stock ID is required for a product URL.")
        product_slug = _required(product_name, "Product name")
        stock_slug = slugify(stock_id)
        if not re.fullmatch(STOCK_ID_PATTERN, stock_slug):
            raise URLBuildError(
                "Stock ID must be 3–24 lowercase letters or digits."
            )
        segments.append(product_slug)
        segments.append(stock_slug)

    if mode == "facet" and filters:
        for key in ordered_facet_keys(filters):
            if key in {"make", "body_type", "model"}:
                continue  # already represented in the ladder
            segments.append(_facet_segment(key, filters[key]))

    path = "/" + "/".join(segments) + "/"
    return BASE_HOST + path


def build_ladder_url(**kwargs: Any) -> str:
    kwargs["mode"] = "ladder"
    return build_url(**kwargs)


def build_model_url(**kwargs: Any) -> str:
    kwargs["mode"] = "model"
    return build_url(**kwargs)


def build_product_url(**kwargs: Any) -> str:
    kwargs["mode"] = "product"
    return build_url(**kwargs)


def build_facet_url(**kwargs: Any) -> str:
    kwargs["mode"] = "facet"
    return build_url(**kwargs)


# ---------------------------------------------------------------------------
# Parser (best-effort inspector)
# ---------------------------------------------------------------------------
def _is_facet_segment(segment: str) -> bool:
    key = segment.split("-", 1)[0]
    return key in FACET_KEYS and key not in {"make", "body_type", "model"}


def _parse_facets(segments: list[str]) -> dict[str, str]:
    filters: dict[str, str] = {}
    for seg in segments:
        key, _, value = seg.partition("-")
        if key in FACET_KEYS and value:
            filters[key] = value
    return filters


def _order_is_valid(keys: list[str]) -> bool:
    restricted = [k for k in keys if k in FACET_KEYS]
    positions = [FACET_ORDER.index(k) for k in restricted if k in FACET_ORDER]
    return positions == sorted(positions)


def parse_url(url: str) -> dict[str, Any]:
    """
    Parse a Universal Motors URL back into its parts.

    This is a best-effort parser for the grammar documented in Report 1.
    It is used by the inspector; the structured builder remains the source
    of truth.
    """
    raw = (url or "").strip()
    if not raw:
        raise URLBuildError("Paste a URL first.")

    # Strip scheme + host.
    if "://" in raw:
        raw = raw.split("://", 1)[1]
    path = "/" + raw.split("/", 1)[1] if "/" in raw else "/"
    segments = [s for s in path.split("/") if s]

    if not segments:
        raise URLBuildError("The URL has no path segments.")

    language = "en"
    if segments[0] in LANGUAGE_CODES:
        language = segments.pop(0)

    stock_index = None
    for i, seg in enumerate(segments):
        if seg.endswith("-stock"):
            stock_index = i
            break
    if stock_index is None:
        raise URLBuildError(
            "No stock-country segment ending in '-stock' was found."
        )

    target_parts = segments[:stock_index]
    if len(target_parts) > 1:
        raise URLBuildError("Target country must be a single path segment.")
    target_country = target_parts[0] if target_parts else None

    after = segments[stock_index:]
    if len(after) < 5:
        raise URLBuildError(
            "Expected at least stock country, condition, type, make and body type."
        )

    stock_country = after[0]
    condition = after[1]
    vehicle_type = after[2]
    make = after[3]
    body_type = after[4]
    remaining = after[5:]

    route_type = "ladder"
    model = None
    product_name = None
    stock_id = None
    facet_segments: list[str] = []

    if remaining:
        if _is_facet_segment(remaining[0]):
            route_type = "facet"
            facet_segments = remaining
        elif len(remaining) == 1:
            route_type = "model"
            model = remaining[0]
        elif len(remaining) >= 2 and re.fullmatch(STOCK_ID_PATTERN, remaining[-1]):
            route_type = "product"
            product_name = remaining[-2]
            stock_id = remaining[-1]
        else:
            route_type = "facet"
            model = remaining[0]
            facet_segments = remaining[1:]

    filters = _parse_facets(facet_segments)
    if make:
        filters["make"] = make
    if body_type:
        filters["body_type"] = body_type
    if model:
        filters["model"] = model

    order_valid = _order_is_valid(list(filters.keys()))

    return {
        "language": language,
        "target_country": target_country,
        "stock_country": stock_country,
        "condition": condition,
        "vehicle_type": vehicle_type,
        "make": make,
        "body_type": body_type,
        "model": model,
        "product_name": product_name,
        "stock_id": stock_id,
        "filters": filters,
        "facet_segments": facet_segments,
        "route_type": route_type,
        "order_valid": order_valid,
    }
