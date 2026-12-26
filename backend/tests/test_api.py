from __future__ import annotations


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_filters_and_kpis(client):
    filters = client.get("/api/filters")
    assert filters.status_code == 200
    body = filters.json()
    assert "Winter" in body["seasons"]
    assert body["date_min"]
    kpis = client.get("/api/kpis")
    assert kpis.status_code == 200
    assert kpis.json()["records"] > 0


def test_holiday_and_date_filters_change_kpis(client):
    all_kpis = client.get("/api/kpis").json()
    holiday = client.get("/api/kpis", params={"holiday": "1"}).json()
    ranged = client.get(
        "/api/kpis",
        params={"date_from": "2012-01-01", "date_to": "2012-01-31"},
    ).json()
    assert holiday["records"] < all_kpis["records"]
    assert ranged["records"] < all_kpis["records"]
    assert ranged["date_from"] >= "2012-01-01"
    assert ranged["date_to"] <= "2012-01-31"


def test_records_search_and_export(client):
    rec = client.get("/api/records", params={"q": "Winter", "page_size": 5})
    assert rec.status_code == 200
    payload = rec.json()
    assert payload["total"] > 0
    assert payload["items"]
    export = client.get("/api/export", params={"holiday": "1"})
    assert export.status_code == 200
    assert "text/csv" in export.headers["content-type"]
    assert "datetime" in export.text.splitlines()[0]


def test_charts_accept_shared_filters(client):
    hourly = client.get("/api/charts/hourly", params={"season": "Winter", "workingday": "1"})
    holiday = client.get("/api/charts/holiday")
    assert hourly.status_code == 200
    assert holiday.status_code == 200
    assert hourly.json()["labels"]
    assert holiday.json()["labels"]


def test_predict_validation_and_compare(client):
    bad = client.post("/api/predict", json={"hr": 99})
    assert bad.status_code == 422
    payload = {
        "season": 3,
        "mnth": 7,
        "hr": 17,
        "weekday": 2,
        "weathersit": 1,
        "year": 2012,
        "holiday": 0,
        "workingday": 1,
        "temp_c": 26,
        "atemp_c": 28,
        "humidity_pct": 55,
        "windspeed": 12,
    }
    pred = client.post("/api/predict", json=payload)
    assert pred.status_code == 200
    assert pred.json()["predicted_rentals"] >= 0
    other = {**payload, "weathersit": 3, "temp_c": 10, "humidity_pct": 85}
    cmp = client.post("/api/predict/compare", json={"scenario_a": payload, "scenario_b": other})
    assert cmp.status_code == 200
    body = cmp.json()
    assert "difference" in body
    assert body["scenario_a"]["predicted_rentals"] >= 0
    assert body["scenario_b"]["predicted_rentals"] >= 0


def test_metrics_include_baseline_and_comparison_models(client):
    res = client.get("/api/model/metrics")
    assert res.status_code == 200
    metrics = res.json()["metrics"]
    assert metrics["baseline"]["method"] == "train_mean_by_hour_and_workingday"
    assert "mae" in metrics["random_forest"]
    assert "underfit_note" in metrics
