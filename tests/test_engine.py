import pytest

from core.facet_engine import (
    INDEX,
    INVALID,
    NOINDEX_FOLLOW,
    PRODUCT_BYPASS,
    REDIRECT_301,
    decide,
)
from core.url_builder import (
    URLBuildError,
    build_facet_url,
    build_model_url,
    build_product_url,
    parse_url,
)


def test_make_required():
    result = decide(filters={"body_type": "hatchback"})
    assert result.decision == INVALID
    assert "Make is required" in result.reason


def test_make_only_is_index():
    result = decide(filters={"make": "toyota"})
    assert result.decision == INDEX
    assert result.sitemap_eligible is False  # quality not approved yet


def test_restricted_filter_without_requalification_is_noindex():
    result = decide(filters={"make": "toyota", "steering": "right"})
    assert result.decision == NOINDEX_FOLLOW
    assert "noindex, follow" in result.index_status


def test_body_type_requalifies_restricted_filter():
    result = decide(
        filters={"make": "toyota", "body_type": "hatchback", "steering": "right"}
    )
    assert result.decision == INDEX


def test_model_requalifies_restricted_filter():
    result = decide(
        filters={"make": "toyota", "model": "aqua", "mileage": "0-50000"}
    )
    assert result.decision == INDEX


def test_wrong_order_gets_301():
    result = decide(
        filters={"make": "toyota", "steering": "right"},
        order_valid=False,
    )
    assert result.decision == REDIRECT_301


def test_empty_combination_is_invalid():
    result = decide(filters={}, is_empty_combination=True)
    assert result.decision == INVALID


def test_product_bypasses_facet_logic():
    result = decide(filters={"steering": "right"}, route_type="product")
    assert result.decision == PRODUCT_BYPASS


def test_quality_approval_controls_sitemap():
    result = decide(
        filters={"make": "toyota", "body_type": "hatchback"},
        quality_pass=True,
    )
    assert result.decision == INDEX
    assert result.sitemap_eligible is True


def test_model_url_ladder():
    url = build_model_url(
        language="fr",
        stock_country="Japan",
        condition="used",
        vehicle_type="cars",
        make="Toyota",
        body_type="hatchback",
        model="Aqua",
    )
    assert url == (
        "https://www.universalmotorsltd.com/fr/japan-stock/used/cars/"
        "toyota/hatchback/aqua/"
    )


def test_product_url_replaces_model_folder():
    url = build_product_url(
        language="fr",
        stock_country="Japan",
        condition="used",
        vehicle_type="cars",
        make="Toyota",
        body_type="hatchback",
        product_name="Toyota Aqua 2022",
        stock_id="jpdc09079",
    )
    assert url.endswith("/toyota-aqua-2022/jpdc09079/")
    assert "/hatchback/" in url
    assert "/aqua/" not in url


def test_target_country_prefix():
    url = build_model_url(
        language="fr",
        target_country="Zimbabwe",
        stock_country="Japan",
        condition="used",
        vehicle_type="cars",
        make="Toyota",
        body_type="hatchback",
        model="Aqua",
    )
    assert "/fr/zimbabwe/japan-stock/used/cars/toyota/hatchback/aqua/" in url


def test_target_slug_cannot_end_in_stock():
    with pytest.raises(URLBuildError):
        build_model_url(
            language="en",
            target_country="Japan-stock",
            stock_country="Japan",
            condition="used",
            vehicle_type="cars",
            make="Toyota",
            body_type="hatchback",
            model="Aqua",
        )


def test_parse_url_round_trip():
    url = (
        "https://www.universalmotorsltd.com/fr/japan-stock/used/cars/"
        "toyota/hatchback/aqua/"
    )
    parsed = parse_url(url)
    assert parsed["language"] == "fr"
    assert parsed["stock_country"] == "japan-stock"
    assert parsed["make"] == "toyota"
    assert parsed["model"] == "aqua"
    assert parsed["route_type"] == "model"


def test_parse_product_url():
    url = (
        "https://www.universalmotorsltd.com/fr/japan-stock/used/cars/"
        "toyota/hatchback/toyota-aqua-2022/jpdc09079/"
    )
    parsed = parse_url(url)
    assert parsed["route_type"] == "product"
    assert parsed["product_name"] == "toyota-aqua-2022"
    assert parsed["stock_id"] == "jpdc09079"


def test_facet_url_in_canonical_order():
    url = build_facet_url(
        language="en",
        stock_country="Japan",
        condition="used",
        vehicle_type="cars",
        make="Toyota",
        body_type="hatchback",
        filters={"make": "Toyota", "body_type": "hatchback", "steering": "right"},
    )
    assert url.endswith("/hatchback/steering-right/")


def test_vehicle_catalogue_has_all_declared_makes():
    from core.vehicle_catalog import MAKES, MODEL_MAP
    assert len(MAKES) == 55
    assert set(MAKES) == set(MODEL_MAP)


def test_vehicle_catalogue_models_are_unique_per_make():
    from core.vehicle_catalog import MAKES, models_for_make
    for make in MAKES:
        models = models_for_make(make)
        assert len(models) == len(set(models))


def test_vehicle_catalogue_keeps_make_model_association():
    from core.vehicle_catalog import models_for_make
    assert "Civic" in models_for_make("Honda")
    assert "Harrier" in models_for_make("Toyota")
    assert "Civic" not in models_for_make("Toyota")
    assert "Harrier" not in models_for_make("Honda")
