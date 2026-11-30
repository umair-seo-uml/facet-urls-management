from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .constants import (
    FACET_ORDER,
    INDEX_CONTROL_FILTERS,
    RESTRICTED_FILTERS,
)


# ---------------------------------------------------------------------------
# Decision constants
# ---------------------------------------------------------------------------
INDEX = "INDEX"
NOINDEX_FOLLOW = "NOINDEX_FOLLOW"
REDIRECT_301 = "REDIRECT_301"
INVALID = "INVALID"
PRODUCT_BYPASS = "PRODUCT_BYPASS"
COUNTRY_LANDING = "COUNTRY_LANDING"

INDEX_STATUS = {
    INDEX: "index",
    NOINDEX_FOLLOW: "noindex, follow",
    REDIRECT_301: "301 redirect",
    INVALID: "none (URL not formed)",
    PRODUCT_BYPASS: "index (product rules)",
    COUNTRY_LANDING: "index (country page)",
}


@dataclass
class Decision:
    route_type: str
    decision: str
    index_status: str
    technical_pass: bool
    sitemap_eligible: bool
    reason: str
    canonical_order: list[str]
    warnings: list[str] = field(default_factory=list)

    @property
    def is_index(self) -> bool:
        return self.decision in {INDEX, PRODUCT_BYPASS, COUNTRY_LANDING}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _selected(filters: dict[str, Any], key: str) -> bool:
    value = filters.get(key)
    if value is None:
        return False
    return str(value).strip() != ""


def selected_filters(filters: dict[str, Any] | None) -> dict[str, Any]:
    if not filters:
        return {}
    return {k: v for k, v in filters.items() if _selected(filters, k)}


def canonical_order(filters: dict[str, Any] | None) -> list[str]:
    selected = selected_filters(filters)
    return [k for k in FACET_ORDER if k in selected]


def order_is_valid(filters: dict[str, Any] | None, supplied_order: list[str] | None = None) -> bool:
    """
    Check that the filter keys appear in canonical order.

    If supplied_order is None, the dict insertion order is used. The
    structured UI always inserts in canonical order, so this is mainly
    for the inspector / QA.
    """
    if supplied_order is None:
        supplied_order = list((filters or {}).keys())
    supplied_order = [k for k in supplied_order if k in (filters or {})]
    expected = canonical_order(filters)
    return supplied_order == expected


# ---------------------------------------------------------------------------
# Core rule — Report 2, pages 3 and 7
# ---------------------------------------------------------------------------
def decide(
    *,
    filters: dict[str, Any] | None,
    route_type: str = "facet",
    order_valid: bool = True,
    url_valid: bool = True,
    quality_pass: bool = False,
    is_empty_combination: bool = False,
) -> Decision:
    """
    One rule, two exceptions:

      1. Make is required.
      2. A facet URL is index-eligible unless a restricted filter is selected.
      3. Body Type or Model re-qualifies a URL that has a restricted filter.
      4. Wrong filter order -> 301.
      5. Empty combination -> no URL is formed.
      6. Product detail pages bypass facet logic.
      7. Sitemap inclusion requires technical pass + quality pass.
    """
    route_type = (route_type or "facet").lower()
    filters = selected_filters(filters)
    order = canonical_order(filters)
    warnings: list[str] = []

    # Product detail pages are outside facet logic.
    if route_type == "product":
        technical = bool(url_valid)
        return Decision(
            route_type="product",
            decision=PRODUCT_BYPASS,
            index_status=INDEX_STATUS[PRODUCT_BYPASS],
            technical_pass=technical,
            sitemap_eligible=technical and quality_pass,
            reason=(
                "Product detail pages bypass facet logic and follow their own "
                "SEO rules. The canonical URL is the product URL."
            ),
            canonical_order=order,
            warnings=warnings,
        )

    # Country landing pages are independent sitemap pages.
    if route_type == "country":
        technical = bool(url_valid)
        return Decision(
            route_type="country",
            decision=COUNTRY_LANDING,
            index_status=INDEX_STATUS[COUNTRY_LANDING],
            technical_pass=technical,
            sitemap_eligible=technical and quality_pass,
            reason=(
                "Target-country landing pages are independent sitemap pages "
                "and are not subject to the facet rule."
            ),
            canonical_order=order,
            warnings=warnings,
        )

    # Empty combinations never form a URL.
    if is_empty_combination or not filters:
        return Decision(
            route_type=route_type,
            decision=INVALID,
            index_status=INDEX_STATUS[INVALID],
            technical_pass=False,
            sitemap_eligible=False,
            reason=(
                "Empty filter combinations never form a URL. A typed empty "
                "combination is not executed."
            ),
            canonical_order=order,
            warnings=warnings,
        )

    # Make is required.
    if not _selected(filters, "make"):
        return Decision(
            route_type=route_type,
            decision=INVALID,
            index_status=INDEX_STATUS[INVALID],
            technical_pass=False,
            sitemap_eligible=False,
            reason="Make is required for a facet-filtered vehicle URL.",
            canonical_order=order,
            warnings=warnings,
        )

    # Wrong order -> 301.
    if not order_valid:
        return Decision(
            route_type=route_type,
            decision=REDIRECT_301,
            index_status=INDEX_STATUS[REDIRECT_301],
            technical_pass=False,
            sitemap_eligible=False,
            reason=(
                "Filters are out of canonical order. 301 to the canonical "
                "order; do not noindex a wrong-order URL."
            ),
            canonical_order=order,
            warnings=["Canonical order: " + " → ".join(order)],
        )

    # The rule.
    restricted = [k for k in RESTRICTED_FILTERS if _selected(filters, k)]
    requalified_by = [
        k for k in ("body_type", "model") if _selected(filters, k)
    ]

    if not restricted:
        decision = INDEX
        reason = (
            "Make is present and no restricted filter is selected. "
            "The URL is index-eligible under the facet rule."
        )
    elif requalified_by:
        decision = INDEX
        reason = (
            "Restricted filter(s) selected, but re-qualified by "
            + " and ".join(requalified_by)
            + ". The URL is index-eligible under the second exception."
        )
    else:
        decision = NOINDEX_FOLLOW
        reason = (
            "Restricted filter(s) selected without Body Type or Model. "
            "The URL gets noindex, follow: crawlable, not indexable, not in "
            "the sitemap."
        )
        warnings.append("Restricted filters: " + ", ".join(restricted))

    technical = bool(url_valid) and decision in {INDEX, NOINDEX_FOLLOW}
    sitemap = decision == INDEX and technical and quality_pass

    if decision == INDEX and not quality_pass:
        warnings.append(
            "Technical pass. Quality approval is still required before the "
            "URL enters the sitemap (two-stage approval)."
        )

    return Decision(
        route_type=route_type,
        decision=decision,
        index_status=INDEX_STATUS[decision],
        technical_pass=technical,
        sitemap_eligible=sitemap,
        reason=reason,
        canonical_order=order,
        warnings=warnings,
    )
