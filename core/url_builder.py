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
        raise URLBuildError("A target-country slug must not end in '-stock'.")
    return value


def _required(value: Any, field: str) -> str:
    slug = slugify(value)
    if not slug:
        raise URLBuildError(f"{field} is required.")
    return slug


def ordered_facet_keys(filters: dict[str, Any] | None) -> list[str]:
    if not filters:
        return []
    result = []
    for key in FACET_ORDER:
        value = filters.get(key)
        if value is not None and str(value).strip() != "":
            result.append(key)
    return result


def build_url(
    *,
    language: str = "en",
    stock_country: str,
    condition: str,
    vehicle_type: str,
    make: str,
    body_type: str = "",
    target_country: str | None = None,
    model: str | None = None,
    product_name: str | None = None,
    stock_id: str | None = None,
    filters: dict[str, Any] | None = None,
    mode: str = "ladder",
) -> str:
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
    
    if body_type:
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
            raise URLBuildError("Stock ID must be 3–24 lowercase letters or digits.")
        segments.append(product_slug)
        segments.append(stock_slug)

    if mode == "facet" and filters:
        for key in FACET_ORDER:
            # Skip these as they are already handled in the base path
            if key in {"make", "body_type", "model"}:
                continue
            val = filters.get(key)
            if val:
                segments.append(slugify(val))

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
