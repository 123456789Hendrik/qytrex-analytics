EXPECTED_SYMBOLS = {
    "EURUSD",
    "GBPUSD",
    "USDJPY",
    "USDCHF",
    "USDCAD",
    "AUDUSD",
    "NZDUSD",
    "XAUUSD",
    "BTCUSD",
}


def test_health_reports_database_ok(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["environment"] == "test"


def test_health_degraded_when_database_down(client, monkeypatch):
    from app.api.routes import health

    monkeypatch.setattr(health, "database_is_reachable", lambda: False)
    r = client.get("/api/v1/health")
    assert r.status_code == 503
    assert r.json()["database"] == "unreachable"


def test_asset_classes(client):
    r = client.get("/api/v1/asset-classes")
    assert r.status_code == 200
    by_code = {a["code"]: a for a in r.json()}
    assert set(by_code) == {"FOREX", "METAL", "CRYPTO"}
    assert by_code["CRYPTO"]["trades_continuously"] is True
    assert by_code["FOREX"]["trades_continuously"] is False


def test_instruments_match_specification(client):
    r = client.get("/api/v1/instruments")
    assert r.status_code == 200
    data = r.json()
    assert {i["symbol"] for i in data} == EXPECTED_SYMBOLS
    # Le référentiel ne contient aucun prix.
    assert all("price" not in i for i in data)


def test_instruments_filter_by_asset_class(client):
    r = client.get("/api/v1/instruments", params={"asset_class": "forex"})
    assert r.status_code == 200
    assert len(r.json()) == 7
    assert {i["asset_class"] for i in r.json()} == {"FOREX"}


def test_instrument_detail_and_404(client):
    r = client.get("/api/v1/instruments/xauusd")
    assert r.status_code == 200
    assert r.json()["asset_class"] == "METAL"
    assert client.get("/api/v1/instruments/FAKE").status_code == 404


def test_no_provider_is_active_in_lot1(client):
    r = client.get("/api/v1/data-providers")
    assert r.status_code == 200
    assert r.json()
    assert {p["status"] for p in r.json()} == {"candidate"}
