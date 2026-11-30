from __future__ import annotations

import json
from typing import Any

import pandas as pd
import streamlit as st

from core import sheets
from core.constants import (
    BODY_TYPES,
    FACET_LABELS,
    FACET_ORDER,
    FACET_VALUE_OPTIONS,
    LANGUAGES,
    LANGUAGE_CODES,
    REGISTRY_HEADERS,
    STOCK_COUNTRIES,
    TARGET_COUNTRIES,
    VEHICLE_CONDITIONS,
    VEHICLE_TYPES,
)
from core.facet_engine import (
    COUNTRY_LANDING,
    INDEX,
    INVALID,
    NOINDEX_FOLLOW,
    PRODUCT_BYPASS,
    REDIRECT_301,
    Decision,
    decide,
    order_is_valid,
)
from core.url_builder import (
    URLBuildError,
    build_facet_url,
    build_ladder_url,
    build_model_url,
    build_product_url,
    ordered_facet_keys,
    parse_url,
)

st.set_page_config(
    page_title="Universal Motors — URL & Facet Control",
    page_icon="🚗",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Access gate (optional)
# ---------------------------------------------------------------------------
if "APP_PASSWORD" in st.secrets:
    entered = st.text_input("Access code", type="password")
    if entered != st.secrets["APP_PASSWORD"]:
        st.stop()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
LANGUAGE_OPTIONS = {f'{x["code"]} — {x["label"]}': x["code"] for x in LANGUAGES}

DECISION_LABEL = {
    INDEX: "INDEX",
    NOINDEX_FOLLOW: "NOINDEX, FOLLOW",
    REDIRECT_301: "301 REDIRECT",
    INVALID: "INVALID / NO URL",
    PRODUCT_BYPASS: "PRODUCT BYPASS",
    COUNTRY_LANDING: "COUNTRY LANDING",
}


def show_decision(decision: Decision) -> None:
    if decision.decision == INDEX:
        st.success(f"**{DECISION_LABEL[decision.decision]}** — {decision.reason}")
    elif decision.decision == NOINDEX_FOLLOW:
        st.warning(f"**{DECISION_LABEL[decision.decision]}** — {decision.reason}")
    elif decision.decision in {PRODUCT_BYPASS, COUNTRY_LANDING}:
        st.info(f"**{DECISION_LABEL[decision.decision]}** — {decision.reason}")
    else:
        st.error(f"**{DECISION_LABEL[decision.decision]}** — {decision.reason}")

    cols = st.columns(4)
    cols[0].metric("Index status", decision.index_status)
    cols[1].metric("Technical pass", "Yes" if decision.technical_pass else "No")
    cols[2].metric("Sitemap eligible", "Yes" if decision.sitemap_eligible else "No")
    cols[3].metric("Canonical order", " → ".join(decision.canonical_order) or "—")

    for warning in decision.warnings:
        st.caption(f"⚠️ {warning}")


def record_from_decision(
    *,
    mode: str,
    route_type: str,
    parts: dict[str, Any],
    decision: Decision,
    canonical_url: str,
    quality_pass: bool,
    created_by: str,
    notes: str,
) -> dict[str, Any]:
    return {
        "id": sheets.new_id(),
        "created_at": sheets.utc_now(),
        "created_by": created_by,
        "mode": mode,
        "route_type": route_type,
        "language": parts.get("language", "en"),
        "target_country": parts.get("target_country") or "",
        "stock_country": parts.get("stock_country", ""),
        "condition": parts.get("condition", ""),
        "vehicle_type": parts.get("vehicle_type", ""),
        "make": parts.get("make", ""),
        "body_type": parts.get("body_type", ""),
        "model": parts.get("model") or "",
        "product_name": parts.get("product_name") or "",
        "stock_id": parts.get("stock_id") or "",
        "facet_filters": json.dumps(
            {k: v for k, v in (parts.get("filters") or {}).items() if v not in (None, "")},
            sort_keys=True,
        ),
        "canonical_url": canonical_url,
        "decision": decision.decision,
        "index_status": decision.index_status,
        "technical_pass": decision.technical_pass,
        "quality_pass": quality_pass,
        "sitemap_eligible": decision.sitemap_eligible,
        "order_valid": order_is_valid(parts.get("filters")),
        "reason": decision.reason,
        "reviewer": "",
        "notes": notes,
    }


def sidebar_status() -> None:
    with st.sidebar:
        st.markdown("### Connection")
        if sheets.secrets_available():
            st.success("Google Sheets connected")
            try:
                spreadsheet = sheets.get_spreadsheet()
                if spreadsheet is not None:
                    st.caption(spreadsheet.url)
            except Exception as exc:
                st.error(f"Connection error: {exc}")
        else:
            st.warning(
                "Demo mode — secrets are not configured. "
                "Records are kept in this browser session only."
            )
            st.caption("Add `.streamlit/secrets.toml` or Streamlit Cloud secrets to persist.")

        st.markdown("### Rule in one line")
        st.caption(
            "Make is required. Index unless a restricted filter is selected. "
            "Body Type or Model re-qualifies. Wrong order → 301. "
            "Empty → no URL. Products bypass facet logic."
        )
        st.markdown("### Sitemap rule")
        st.caption(
            "Only INDEX pages that pass technical + quality approval enter "
            "the sitemap (two-stage approval)."
        )


# ---------------------------------------------------------------------------
# Tab 1 — URL Builder
# ---------------------------------------------------------------------------
def tab_url_builder() -> None:
    st.header("URL Builder")
    st.caption(
        "Build the canonical URL from Report 1: [root][language][target country]"
        "[stock country-stock][condition][type][make][body type][model or product]"
        "[stock ID]."
    )

    with st.form("url_builder_form"):
        col1, col2, col3 = st.columns(3)
        language_label = col1.selectbox(
            "Language",
            options=list(LANGUAGE_OPTIONS.keys()),
            index=0,
        )
        language = LANGUAGE_OPTIONS[language_label]

        target_mode = col2.radio(
            "Target country",
            ["None (stock ladder only)", "Specific target country"],
            horizontal=True,
        )
        target_country = None
        if target_mode == "Specific target country":
            target_country = col3.selectbox(
                "Target country",
                options=[""] + TARGET_COUNTRIES,
                format_func=lambda x: x or "— select —",
            )
        else:
            col3.info("No target-country prefix.")

        col4, col5, col6 = st.columns(3)
        stock_country = col4.selectbox("Stock country", STOCK_COUNTRIES)
        condition = col5.selectbox("Condition", VEHICLE_CONDITIONS)
        vehicle_type = col6.selectbox("Vehicle type", VEHICLE_TYPES)

        col7, col8, col9 = st.columns(3)
        make = col7.text_input("Make", placeholder="Toyota")
        body_type = col8.selectbox("Body type", BODY_TYPES)
        model = col9.text_input("Model (optional)", placeholder="Aqua")

        is_product = st.checkbox("This is a single product page", value=False)

        product_name = ""
        stock_id = ""
        if is_product:
            col10, col11 = st.columns(2)
            product_name = col10.text_input(
                "Product name", placeholder="Toyota Aqua 2022"
            )
            stock_id = col11.text_input("Stock ID", placeholder="jpdc09079")

        created_by = st.text_input("Created by", value="internal")
        notes = st.text_area("Notes", height=70)
        submitted = st.form_submit_button("Build URL", type="primary")

    if not submitted:
        return

    if target_country == "":
        st.error("Select a target country or switch to 'None'.")
        return

    try:
        model_url = build_model_url(
            language=language,
            stock_country=stock_country,
            condition=condition,
            vehicle_type=vehicle_type,
            make=make,
            body_type=body_type,
            target_country=target_country,
            model=model or None,
        )
        ladder_url = build_ladder_url(
            language=language,
            stock_country=stock_country,
            condition=condition,
            vehicle_type=vehicle_type,
            make=make,
            body_type=body_type,
            target_country=target_country,
        )
        product_url = None
        if is_product:
            product_url = build_product_url(
                language=language,
                stock_country=stock_country,
                condition=condition,
                vehicle_type=vehicle_type,
                make=make,
                body_type=body_type,
                target_country=target_country,
                product_name=product_name,
                stock_id=stock_id,
            )
    except URLBuildError as exc:
        st.error(str(exc))
        return

    st.markdown("#### Canonical URLs")
    st.code(ladder_url, language="text")
    st.caption("Stock ladder page — ends at body type.")

    if model:
        st.code(model_url, language="text")
        st.caption("Model page — ends at model.")

    if product_url:
        st.code(product_url, language="text")
        st.caption(
            "Product page — the model folder is replaced by the product name, "
            "followed by the stock ID."
        )

    # Persist
    decision = decide(
        filters={"make": make, "body_type": body_type, "model": model},
        route_type="product" if is_product else "model",
        quality_pass=False,
    )
    parts = {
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
        "filters": {},
    }
    canonical = product_url or model_url
    record = record_from_decision(
        mode="url_builder",
        route_type="product" if is_product else "model",
        parts=parts,
        decision=decision,
        canonical_url=canonical,
        quality_pass=False,
        created_by=created_by,
        notes=notes,
    )

    if st.button("Save to URL Registry", key="save_builder"):
        try:
            sheets.add_record(record)
            st.success(f"Saved record `{record['id']}` to the registry.")
        except Exception as exc:
            st.error(f"Could not save: {exc}")


# ---------------------------------------------------------------------------
# Tab 2 — Facet Decision Engine
# ---------------------------------------------------------------------------
def tab_facet_engine() -> None:
    st.header("Facet Decision Engine")
    st.caption(
        "Report 2: 11 facet dimensions, one rule, two exceptions. "
        "Make is required. Index unless a restricted filter is selected. "
        "Body Type or Model re-qualifies. Wrong order → 301. "
        "Empty → no URL. Products bypass facet logic."
    )

    route_label = st.radio(
        "Route type",
        [
            "Facet-filtered vehicle URL",
            "Product detail page",
            "Country landing page",
        ],
        horizontal=True,
    )
    route_type = {
        "Facet-filtered vehicle URL": "facet",
        "Product detail page": "product",
        "Country landing page": "country",
    }[route_label]

    with st.form("facet_form"):
        col1, col2, col3 = st.columns(3)
        language_label = col1.selectbox(
            "Language", options=list(LANGUAGE_OPTIONS.keys()), index=0
        )
        language = LANGUAGE_OPTIONS[language_label]

        target_country = col2.selectbox(
            "Target country (optional)",
            options=[""] + TARGET_COUNTRIES,
            format_func=lambda x: x or "— none —",
        )
        stock_country = col3.selectbox("Stock country", STOCK_COUNTRIES)

        col4, col5, col6 = st.columns(3)
        condition = col4.selectbox("Condition", VEHICLE_CONDITIONS)
        vehicle_type = col5.selectbox("Vehicle type", VEHICLE_TYPES)
        make = col6.text_input("Make *", placeholder="Toyota")

        col7, col8 = st.columns(2)
        body_type = col7.selectbox(
            "Body type", [""] + BODY_TYPES, format_func=lambda x: x or "— none —"
        )
        model = col8.text_input("Model (optional)", placeholder="Aqua")

        st.markdown("##### Restricted filters")
        st.caption(
            "These 8 filters normally push a URL to noindex, follow unless "
            "Body Type or Model re-qualifies it."
        )
        filters: dict[str, Any] = {"make": make, "body_type": body_type, "model": model}
        filter_cols = st.columns(4)
        restricted_keys = [k for k in FACET_ORDER if k not in {"make", "body_type", "model"}]
        for index, key in enumerate(restricted_keys):
            options = [""] + FACET_VALUE_OPTIONS.get(key, [])
            value = filter_cols[index % 4].selectbox(
                FACET_LABELS[key],
                options=options,
                format_func=lambda x: x or "Any",
                key=f"filter_{key}",
            )
            filters[key] = value

        st.markdown("##### QA switches")
        qa1, qa2, qa3 = st.columns(3)
        simulate_wrong_order = qa1.checkbox("Simulate wrong filter order", value=False)
        simulate_empty = qa2.checkbox("Simulate empty combination", value=False)
        quality_pass = qa3.checkbox("Quality approval (second stage)", value=False)

        created_by = st.text_input("Created by", value="internal", key="facet_created_by")
        notes = st.text_area("Notes", height=70, key="facet_notes")
        submitted = st.form_submit_button("Evaluate", type="primary")

    if not submitted:
        return

    if target_country == "":
        target_country = None

    # Empty combination: no filters selected at all.
    selected = {k: v for k, v in filters.items() if v not in (None, "")}
    is_empty = simulate_empty or (route_type == "facet" and not selected)

    # Order check. The structured UI is canonical; the simulator flips one pair.
    supplied_order = ordered_facet_keys(filters)
    if simulate_wrong_order and len(supplied_order) >= 2:
        supplied_order = list(reversed(supplied_order))
    order_valid = order_is_valid(filters, supplied_order)

    # Build the canonical URL for reference.
    canonical_url = ""
    if route_type == "facet" and not is_empty:
        try:
            canonical_url = build_facet_url(
                language=language,
                stock_country=stock_country,
                condition=condition,
                vehicle_type=vehicle_type,
                make=make,
                body_type=body_type or "",
                target_country=target_country,
                model=model or None,
                filters=filters,
            )
        except URLBuildError:
            canonical_url = ""
    elif route_type == "product":
        try:
            canonical_url = build_product_url(
                language=language,
                stock_country=stock_country,
                condition=condition,
                vehicle_type=vehicle_type,
                make=make,
                body_type=body_type or "",
                target_country=target_country,
                product_name=model or "product",
                stock_id="00000000",
            )
        except URLBuildError:
            canonical_url = ""
    elif route_type == "country":
        canonical_url = f"https://www.universalmotorsltd.com/{language if language != 'en' else ''}/{(target_country or 'target-country').lower()}/".replace("//", "/")

    decision = decide(
        filters=filters,
        route_type=route_type,
        order_valid=order_valid,
        url_valid=True,
        quality_pass=quality_pass,
        is_empty_combination=is_empty,
    )

    show_decision(decision)

    if canonical_url:
        st.markdown("#### Canonical URL")
        st.code(canonical_url, language="text")

    st.markdown("#### Selected filter order")
    st.code(" → ".join(decision.canonical_order) or "—", language="text")
    st.caption(
        "Canonical order is fixed: " + " → ".join(FACET_ORDER)
    )

    parts = {
        "language": language,
        "target_country": target_country,
        "stock_country": stock_country,
        "condition": condition,
        "vehicle_type": vehicle_type,
        "make": make,
        "body_type": body_type,
        "model": model,
        "filters": filters,
    }
    record = record_from_decision(
        mode="facet_engine",
        route_type=route_type,
        parts=parts,
        decision=decision,
        canonical_url=canonical_url,
        quality_pass=quality_pass,
        created_by=created_by,
        notes=notes,
    )

    if st.button("Save decision to registry", key="save_facet"):
        try:
            sheets.add_record(record)
            st.success(f"Saved record `{record['id']}`.")
        except Exception as exc:
            st.error(f"Could not save: {exc}")

    # URL inspector
    with st.expander("Inspect an existing URL"):
        pasted = st.text_input("Paste a Universal Motors URL", key="inspector_url")
        if pasted:
            try:
                parsed = parse_url(pasted)
                st.json(parsed)
                inspected = decide(
                    filters=parsed["filters"],
                    route_type=parsed["route_type"],
                    order_valid=parsed["order_valid"],
                )
                show_decision(inspected)
            except URLBuildError as exc:
                st.error(str(exc))


# ---------------------------------------------------------------------------
# Tab 3 — Registry & Quality Approval
# ---------------------------------------------------------------------------
def tab_registry() -> None:
    st.header("URL Registry & Quality Approval")
    st.caption(
        "Two-stage approval: technical pass + quality approval. "
        "Only INDEX pages that pass both enter the sitemap."
    )

    df = sheets.registry_dataframe()
    if df.empty:
        st.info("No records yet. Build a URL or run a facet decision and save it.")
        return

    col1, col2, col3 = st.columns(3)
    decision_filter = col1.multiselect(
        "Filter by decision",
        sorted(df["decision"].unique().tolist()),
    )
    sitemap_filter = col2.selectbox(
        "Sitemap eligible",
        ["All", "Yes", "No"],
    )
    search = col3.text_input("Search URL or make")

    view = df.copy()
    if decision_filter:
        view = view[view["decision"].isin(decision_filter)]
    if sitemap_filter == "Yes":
        view = view[view["sitemap_eligible"].astype(bool)]
    elif sitemap_filter == "No":
        view = view[~view["sitemap_eligible"].astype(bool)]
    if search:
        mask = (
            view["canonical_url"].astype(str).str.contains(search, case=False, na=False)
            | view["make"].astype(str).str.contains(search, case=False, na=False)
        )
        view = view[mask]

    display_columns = [
        "id", "created_at", "route_type", "language", "target_country",
        "stock_country", "make", "body_type", "canonical_url", "decision",
        "index_status", "technical_pass", "quality_pass", "sitemap_eligible",
    ]

    edited = st.data_editor(
        view[display_columns],
        use_container_width=True,
        hide_index=True,
        disabled=[c for c in display_columns if c != "quality_pass"],
        column_config={
            "quality_pass": st.column_config.CheckboxColumn(
                "Quality approval",
                help="Stage 2. Sitemap eligibility updates when saved.",
                default=False,
            ),
            "technical_pass": st.column_config.CheckboxColumn("Technical pass"),
            "sitemap_eligible": st.column_config.CheckboxColumn("Sitemap eligible"),
        },
        key="registry_editor",
    )

    colA, colB = st.columns(2)
    reviewer = colA.text_input("Reviewer name", value="internal")
    if colB.button("Save quality approvals", type="primary"):
        original = view.set_index("id")["quality_pass"].to_dict()
        changed = 0
        for _, row in edited.iterrows():
            record_id = row["id"]
            new_value = bool(row["quality_pass"])
            if bool(original.get(record_id, False)) != new_value:
                ok = sheets.update_quality_approval(record_id, new_value, reviewer)
                if ok:
                    changed += 1
        if changed:
            st.success(f"Updated {changed} record(s).")
            st.rerun()
        else:
            st.info("No changes to save.")

    st.download_button(
        "Download filtered registry as CSV",
        view.to_csv(index=False).encode("utf-8"),
        file_name="universal-motors-url-registry.csv",
        mime="text/csv",
    )


# ---------------------------------------------------------------------------
# Tab 4 — Reserved Slugs
# ---------------------------------------------------------------------------
def tab_reserved() -> None:
    st.header("Reserved Slugs")
    st.caption(
        "Country slugs, stock-country slugs and system routes must not clash. "
        "Never use /congo/ for both Congos."
    )

    if sheets.secrets_available():
        rows = sheets.load_reserved_slugs()
    else:
        rows = st.session_state.get("demo_reserved", [])

    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No reserved slugs saved yet. Defaults are enforced in code.")

    st.markdown("#### Add a reserved slug")
    with st.form("reserved_form"):
        slug = st.text_input("Slug", placeholder="congo")
        slug_type = st.selectbox(
            "Type", ["forbidden", "system", "country", "stock-country", "other"]
        )
        notes = st.text_input("Notes", placeholder="Why is this slug reserved?")
        created_by = st.text_input("Created by", value="internal")
        submitted = st.form_submit_button("Add reserved slug")
    if submitted:
        if not slug.strip():
            st.error("Slug is required.")
        else:
            sheets.add_reserved_slug(
                slug.strip().lower(), slug_type, notes, created_by
            )
            st.success(f"Reserved `{slug}`.")
            st.rerun()


# ---------------------------------------------------------------------------
# Tab 5 — Rulebook
# ---------------------------------------------------------------------------
def tab_rulebook() -> None:
    st.header("Rulebook")
    st.markdown(
        """
### URL architecture (Report 1)
- One domain: `universalmotorsltd.com`.
- English at the root; seven language folders: `/fr/`, `/es/`, `/pt/`, `/sw/`, `/de/`, `/nl/`, `/pl/`.
- Stock ladder: **stock country → condition → type → make → body type → model**.
- Product page replaces the model folder with **product name + stock ID**.
- Target country sits before the stock country: `/fr/zimbabwe/japan-stock/...`.
- Stock-country slugs end in `-stock`; target-country slugs do not.
- All lowercase; spaces become hyphens; one trailing-slash style.

### Facet rule (Report 2)
- **11 dimensions**: 3 index-control (Make, Body Type, Model) + 8 restricted.
- **Make is required.**
- **Index unless a restricted filter is selected.**
- **Body Type or Model re-qualifies** a URL that has a restricted filter.
- **Wrong filter order → 301** to canonical order.
- **Empty combinations never form a URL.**
- **Noindex, follow** — not robots.txt. Noindex pages stay crawlable.
- **Product detail pages bypass facet logic.**
- **Two-stage approval:** technical pass + quality approval before a URL enters the sitemap.

### What the app does not do yet
- It does not call the Google Search Console API.
- It does not diff sitemaps.
- It does not generate hreflang blocks (next module).
- It does not replace the developer rule engine; it is the QA and audit layer.
        """
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    sidebar_status()
    st.title("Universal Motors — URL & Facet Control")
    st.caption(
        "Internal QA and audit tool for the International SEO, GEO & URL Strategy "
        "and the Index, Crawl Management & Facet URL Control reports."
    )

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "URL Builder",
            "Facet Decision Engine",
            "Registry & Approval",
            "Reserved Slugs",
            "Rulebook",
        ]
    )
    with tab1:
        tab_url_builder()
    with tab2:
        tab_facet_engine()
    with tab3:
        tab_registry()
    with tab4:
        tab_reserved()
    with tab5:
        tab_rulebook()


if __name__ == "__main__":
    main()