from __future__ import annotations

import io
import itertools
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
    REGISTRY_HEADERS,
    RESTRICTED_FILTERS,
    STOCK_COUNTRIES,
    TARGET_COUNTRIES,
    VEHICLE_CONDITIONS,
    VEHICLE_TYPES,
)
from core.facet_engine import (
    INDEX,
    INVALID,
    NOINDEX_FOLLOW,
    REDIRECT_301,
    Decision,
    decide,
    order_is_valid,
)
from core.vehicle_catalog import MAKES, MODEL_MAP, REVIEW_MODELS, models_for_make
from core.url_builder import (
    URLBuildError,
    build_facet_url,
    build_ladder_url,
    build_model_url,
    build_product_url,
)

st.set_page_config(page_title="Universal Motors — URL & Facet Control", page_icon="🚗", layout="wide")

if "APP_PASSWORD" in st.secrets:
    entered = st.text_input("Access code", type="password")
    if entered != st.secrets["APP_PASSWORD"]:
        st.stop()

LANGUAGE_OPTIONS = {f'{x["code"]} — {x["label"]}': x["code"] for x in LANGUAGES}
DECISION_LABEL = {
    INDEX: "INDEX", NOINDEX_FOLLOW: "NOINDEX, FOLLOW", REDIRECT_301: "301 REDIRECT",
    INVALID: "INVALID", "PRODUCT_BYPASS": "PRODUCT BYPASS", "COUNTRY_LANDING": "COUNTRY LANDING",
}

def show_decision(decision: Decision) -> None:
    if decision.decision == INDEX:
        st.success(f"**{DECISION_LABEL[decision.decision]}** — {decision.reason}")
    elif decision.decision == NOINDEX_FOLLOW:
        st.warning(f"**{DECISION_LABEL[decision.decision]}** — {decision.reason}")
    elif decision.decision in {"PRODUCT_BYPASS", "COUNTRY_LANDING"}:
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

def record_from_decision(*, mode: str, route_type: str, parts: dict[str, Any], decision: Decision, canonical_url: str, quality_pass: bool, created_by: str, notes: str) -> dict[str, Any]:
    return {
        "id": sheets.new_id(), "created_at": sheets.utc_now(), "created_by": created_by,
        "mode": mode, "route_type": route_type, "language": parts.get("language", "en"),
        "target_country": parts.get("target_country") or "", "stock_country": parts.get("stock_country", ""),
        "condition": parts.get("condition", ""), "vehicle_type": parts.get("vehicle_type", ""),
        "make": parts.get("make", ""), "body_type": parts.get("body_type", ""),
        "model": parts.get("model") or "", "product_name": parts.get("product_name") or "",
        "stock_id": parts.get("stock_id") or "",
        "facet_filters": json.dumps({k: v for k, v in (parts.get("filters") or {}).items() if v not in (None, "")}, sort_keys=True),
        "canonical_url": canonical_url, "decision": decision.decision, "index_status": decision.index_status,
        "technical_pass": decision.technical_pass, "quality_pass": quality_pass,
        "sitemap_eligible": decision.sitemap_eligible, "order_valid": order_is_valid(parts.get("filters")),
        "reason": decision.reason, "reviewer": "", "notes": notes,
    }

def sidebar_status() -> None:
    with st.sidebar:
        st.markdown("### Connection")
        if sheets.secrets_available():
            st.success("Google Sheets connected")
        else:
            st.warning("Demo mode — secrets are not configured.")
        st.markdown("### Rule in one line")
        st.caption("Make is required. Index unless a restricted filter is selected. Body Type or Model re-qualifies. Wrong order → 301. Empty → no URL.")

def tab_url_builder() -> None:
    st.header("URL Builder")
    with st.expander(f"Model catalogue review queue ({len(REVIEW_MODELS)} ambiguous / generic labels)"):
        st.caption("These source labels are retained but not assigned to a make because their make cannot be determined reliably from the name alone.")
        st.write(REVIEW_MODELS)
    col1, col2 = st.columns(2)
    make = col1.selectbox("Make", options=MAKES, key="single_make")
    model_options_for_make = models_for_make(make)
    model = col2.selectbox("Model (optional)", options=[""] + model_options_for_make,
                           format_func=lambda value: value or "— no model —", key=f"single_model_{make}")
    with st.form("url_builder_form"):
        col1, col2, col3 = st.columns(3)
        language_label = col1.selectbox("Language", options=list(LANGUAGE_OPTIONS.keys()), index=0)
        language = LANGUAGE_OPTIONS[language_label]
        target_country = col2.selectbox("Target country", options=[""] + TARGET_COUNTRIES, format_func=lambda x: x or "— none —")
        stock_country = col3.selectbox("Stock country", STOCK_COUNTRIES)
        col4, col5, col6 = st.columns(3)
        condition = col4.selectbox("Condition", VEHICLE_CONDITIONS)
        vehicle_type = col5.selectbox("Vehicle type", VEHICLE_TYPES)
        body_type = col6.selectbox("Body type", [""] + BODY_TYPES, format_func=lambda x: x or "— none —")
        submitted = st.form_submit_button("Build URL", type="primary")

    if not submitted: return
    try:
        canonical = build_model_url(language=language, stock_country=stock_country, condition=condition,
            vehicle_type=vehicle_type, make=make, body_type=body_type,
            target_country=target_country if target_country else None, model=model or None)
    except URLBuildError as exc:
        st.error(str(exc)); return
    st.code(canonical, language="text")

def tab_bulk_generator() -> None:
    st.header("Bulk Combination Generator")
    st.caption("Generate thousands of URL variations. The system builds every possible combination in the exact declared order. Empty dimensions are automatically omitted.")

    st.markdown("### Base Values (Required)")
    makes = st.multiselect("Makes *", options=MAKES, default=["Toyota"], key="bulk_makes")
    selected_models_by_make = {}
    if makes:
        model_columns = st.columns(min(3, len(makes)))
        for index, selected_make in enumerate(makes):
            available = models_for_make(selected_make)
            selected_models_by_make[selected_make] = model_columns[index % len(model_columns)].multiselect(
                f"{selected_make} models", options=available, key=f"bulk_models_{selected_make}"
            )
    with st.form("bulk_form"):
        col1, col2, col3 = st.columns(3)
        language_label = col1.selectbox("Language", options=list(LANGUAGE_OPTIONS.keys()), key="bulk_lang")
        language = LANGUAGE_OPTIONS[language_label]
        target_country = col2.selectbox("Target country (optional)", options=[""] + TARGET_COUNTRIES, format_func=lambda x: x or "— none —", key="bulk_target")
        stock_country = col3.selectbox("Stock country", STOCK_COUNTRIES, key="bulk_stock")
        
        col4, col5 = st.columns(2)
        condition = col4.selectbox("Condition", VEHICLE_CONDITIONS, key="bulk_cond")
        vehicle_type = col5.selectbox("Vehicle type", VEHICLE_TYPES, key="bulk_type")
        
        body_types = st.multiselect("Body Types", ["hatchback", "sedan", "suv"], default=["hatchback"], key="bulk_body", accept_new_options=True)

        st.markdown("### Restricted Filters (Optional)")
        st.caption("The system will toggle these ON and OFF for every possible URL combination.")
        
        restricted_filters = {}
        filter_cols = st.columns(4)
        
        for index, key in enumerate(RESTRICTED_FILTERS):
            options = FACET_VALUE_OPTIONS.get(key, [])
            selected_vals = filter_cols[index % 4].multiselect(FACET_LABELS[key], options=options, key=f"bulk_filter_{key}", accept_new_options=True)
            restricted_filters[key] = selected_vals

        submitted = st.form_submit_button("Generate & Evaluate Combinations", type="primary")

    if not submitted: return
    if not makes: st.error("At least one Make is required."); return

    # Power set logic: append "" (empty string) to every optional dimension to simulate skipping it
    def with_none(lst): return [""] + lst
        
    make_model_pairs = [(make_name, "") for make_name in makes]
    make_model_pairs += [(make_name, model_name) for make_name in makes
                         for model_name in selected_models_by_make.get(make_name, [])]
    dims_body = with_none(body_types)
    dims_steering = with_none(restricted_filters.get("steering", []))
    dims_trans = with_none(restricted_filters.get("transmission", []))
    dims_drive = with_none(restricted_filters.get("drive", []))
    dims_fuel = with_none(restricted_filters.get("fuel", []))
    dims_color = with_none(restricted_filters.get("color", []))
    dims_year = with_none(restricted_filters.get("year", []))
    dims_engine = with_none(restricted_filters.get("engine", []))
    dims_mileage = with_none(restricted_filters.get("mileage", []))

    dimensions = [
        make_model_pairs, dims_body, dims_steering, dims_trans, dims_drive,
        dims_fuel, dims_color, dims_year, dims_engine, dims_mileage
    ]
    
    combinations = list(itertools.product(*dimensions))
    total_combos = len(combinations)

    if total_combos > 50000:
        st.error(f"You are about to generate {total_combos:,} URLs. This is too large for the free tier. Please select fewer values.")
        return

    st.info(f"Generated {total_combos:,} combinations. Applying logic...")

    records_to_save = []
    progress_bar = st.progress(0)
    
    for i, combo in enumerate(combinations):
        selected_make, selected_model = combo[0]
        current_filters = {
            "make": selected_make, "body_type": combo[1], "steering": combo[2],
            "transmission": combo[3], "drive": combo[4], "fuel": combo[5],
            "color": combo[6], "model": selected_model, "year": combo[7],
            "engine": combo[8], "mileage": combo[9]
        }
        
        try:
            canonical_url = build_facet_url(
                language=language, stock_country=stock_country, condition=condition, vehicle_type=vehicle_type,
                make=current_filters["make"], body_type=current_filters["body_type"], target_country=target_country if target_country != "" else None,
                model=current_filters["model"], filters=current_filters
            )
            
            decision = decide(filters=current_filters, route_type="facet", order_valid=True, url_valid=True, quality_pass=False, is_empty_combination=False)
            
            parts = {
                "language": language, "target_country": target_country if target_country != "" else None, "stock_country": stock_country,
                "condition": condition, "vehicle_type": vehicle_type, "make": current_filters["make"],
                "body_type": current_filters["body_type"], "model": current_filters["model"], "filters": current_filters,
            }
            
            record = record_from_decision(mode="bulk_generator", route_type="facet", parts=parts, decision=decision, canonical_url=canonical_url, quality_pass=False, created_by="bulk_system", notes="")
            records_to_save.append(record)
        except Exception:
            pass

        if i % max(1, total_combos // 100) == 0:
            progress_bar.progress((i + 1) / total_combos)
            
    progress_bar.empty()

    st.success(f"Successfully evaluated {len(records_to_save):,} URLs!")
    
    # Prepare clean DataFrame for UI and Downloads
    df = pd.DataFrame(records_to_save)
    
    # 1. URL  2. Status (Index/Noindex)  3. Filters
    df_output = pd.DataFrame({
        "URL": df["canonical_url"],
        "Status": df["decision"].replace({"INDEX": "INDEX", "NOINDEX_FOLLOW": "NOINDEX, FOLLOW"}),
        "Filters Applied": df["facet_filters"]
    })

    st.markdown("#### All Generated Variations")
    st.dataframe(df_output, use_container_width=True, hide_index=True)

    st.markdown("### Download Options")
    col1, col2 = st.columns(2)
    
    # CSV Download
    csv = df_output.to_csv(index=False).encode('utf-8')
    col1.download_button(
        label="📥 Download CSV",
        data=csv,
        file_name='universal_motors_bulk_urls.csv',
        mime='text/csv',
    )
    
    # Excel Download
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df_output.to_excel(writer, index=False, sheet_name='URLs')
    col2.download_button(
        label="📥 Download Excel (XLSX)",
        data=buffer.getvalue(),
        file_name='universal_motors_bulk_urls.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    st.markdown("---")
    if st.button(f"Push all {len(records_to_save):,} URLs to Google Sheet", type="primary"):
        with st.spinner("Pushing to Google Sheets (this may take a few minutes)..."):
            try:
                count = sheets.add_records_bulk(records_to_save)
                st.success(f"Successfully pushed {count:,} records to Google Sheet!")
            except Exception as e:
                st.error(f"Error saving to sheet: {e}")

def tab_registry() -> None:
    st.header("URL Registry")
    df = sheets.registry_dataframe()
    if df.empty: st.info("No records."); return
    st.dataframe(df, use_container_width=True, hide_index=True)

def main() -> None:
    sidebar_status()
    st.title("Universal Motors — URL & Facet Control")
    tab1, tab2, tab3 = st.tabs(["Bulk Generator 🚀", "URL Builder (Single)", "Registry & Export"])
    with tab1: tab_bulk_generator()
    with tab2: tab_url_builder()
    with tab3: tab_registry()

if __name__ == "__main__":
    main()
