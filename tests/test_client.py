"""Tests for Mermicorn Client — validates client classes, config, and structure."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from mermicorn_client import (
    MermicornClient,
    ClientConfig,
    CoinClient,
    VehicleClient,
    DealClient,
    ChampionClient,
    ProductClient,
    SearchClient,
    ExportClient,
    TeamClient,
    AIClient,
    _BaseClient,
)


# ─── Config Tests ───

def test_client_config_defaults():
    config = ClientConfig()
    assert config.api_url == "http://localhost:8000"
    assert config.api_key == ""
    assert config.timeout == 30
    print("PASS: test_client_config_defaults")


def test_client_config_custom():
    config = ClientConfig(api_url="https://api.example.com", api_key="mk_test", timeout=60)
    assert config.api_url == "https://api.example.com"
    assert config.api_key == "mk_test"
    assert config.timeout == 60
    print("PASS: test_client_config_custom")


def test_client_config_env_fallback():
    with patch.dict("os.environ", {"MERMICORN_API_URL": "https://env.example.com", "MERMICORN_API_KEY": "mk_env"}):
        config = ClientConfig()
        assert config.api_url == "https://env.example.com"
        assert config.api_key == "mk_env"
    print("PASS: test_client_config_env_fallback")


# ─── Client Initialization Tests ───

def test_mermicorn_client_init():
    client = MermicornClient(api_url="https://test.com", api_key="mk_test")
    assert client.config.api_url == "https://test.com"
    assert client.config.api_key == "mk_test"
    print("PASS: test_mermicorn_client_init")


def test_mermicorn_client_has_all_services():
    client = MermicornClient()
    assert hasattr(client, "coins")
    assert hasattr(client, "vehicles")
    assert hasattr(client, "deals")
    assert hasattr(client, "champions")
    assert hasattr(client, "products")
    assert hasattr(client, "search")
    assert hasattr(client, "export")
    assert hasattr(client, "teams")
    assert hasattr(client, "ai")
    print("PASS: test_mermicorn_client_has_all_services")


def test_client_types():
    client = MermicornClient()
    assert isinstance(client.coins, CoinClient)
    assert isinstance(client.vehicles, VehicleClient)
    assert isinstance(client.deals, DealClient)
    assert isinstance(client.champions, ChampionClient)
    assert isinstance(client.products, ProductClient)
    assert isinstance(client.search, SearchClient)
    assert isinstance(client.export, ExportClient)
    assert isinstance(client.teams, TeamClient)
    assert isinstance(client.ai, AIClient)
    print("PASS: test_client_types")


# ─── Base Client Tests ───

def test_base_client_init():
    config = ClientConfig(api_url="https://api.test.com", api_key="mk_key")
    client = _BaseClient(config, "/api/items")
    assert client.config.api_url == "https://api.test.com"
    assert client.base == "/api/items"
    print("PASS: test_base_client_init")


def test_base_client_request_url_construction():
    config = ClientConfig(api_url="https://api.test.com", api_key="mk_key")
    client = _BaseClient(config, "/api/items")
    with patch("urllib.request.urlopen") as mock:
        resp = MagicMock()
        resp.read.return_value = json.dumps({"items": []}).encode()
        resp.__enter__ = MagicMock(return_value=resp)
        resp.__exit__ = MagicMock(return_value=False)
        mock.return_value = resp
        client._request("GET", "/123")
        req = mock.call_args[0][0]
        assert "https://api.test.com/api/items/123" in req.full_url
    print("PASS: test_base_client_request_url_construction")


def test_base_client_headers():
    config = ClientConfig(api_url="https://api.test.com", api_key="mk_secret")
    client = _BaseClient(config, "/api/items")
    with patch("urllib.request.urlopen") as mock:
        mock.return_value.__enter__ = lambda s: s
        mock.return_value.__exit__ = MagicMock(return_value=False)
        mock.return_value.read.return_value = json.dumps({}).encode()
        client._request("GET")
        req = mock.call_args[0][0]
        assert req.get_header("X-api-key") == "mk_secret" or "mk_secret" in str(req)
    print("PASS: test_base_client_headers")


# ─── Coin Client Tests ───

def test_coin_client_base_path():
    config = ClientConfig()
    client = CoinClient(config)
    assert client.base == "/api/coins"
    assert client.resource == "coins"
    print("PASS: test_coin_client_base_path")


def test_coin_client_add_signature():
    config = ClientConfig()
    client = CoinClient(config)
    with patch.object(client, "_request", return_value={"id": "1"}) as mock:
        client.add(name="Morgan", year=1889, grade="VF-30", price=52.0)
        mock.assert_called_once_with("POST", "", {"name": "Morgan", "year": 1889, "grade": "VF-30", "price": 52.0})
    print("PASS: test_coin_client_add_signature")


# ─── Vehicle Client Tests ───

def test_vehicle_client_base_path():
    config = ClientConfig()
    client = VehicleClient(config)
    assert client.base == "/api/vehicles"
    assert client.resource == "vehicles"
    print("PASS: test_vehicle_client_base_path")


def test_vehicle_client_add_signature():
    config = ClientConfig()
    client = VehicleClient(config)
    with patch.object(client, "_request", return_value={"id": "1"}) as mock:
        client.add(year=2024, make="Tesla", model="Model 3", price=42000, mileage=5000)
        mock.assert_called_once_with("POST", "", {"year": 2024, "make": "Tesla", "model": "Model 3", "price": 42000, "mileage": 5000})
    print("PASS: test_vehicle_client_add_signature")


# ─── Deal Client Tests ───

def test_deal_client_base_path():
    config = ClientConfig()
    client = DealClient(config)
    assert client.base == "/api/deals"
    print("PASS: test_deal_client_base_path")


def test_deal_client_add_signature():
    config = ClientConfig()
    client = DealClient(config)
    with patch.object(client, "_request", return_value={"id": "1"}) as mock:
        client.add(destination="Tokyo", price=899.0, dates="Mar 15-22", source="Skyscanner")
        mock.assert_called_once_with("POST", "", {"destination": "Tokyo", "price": 899.0, "dates": "Mar 15-22", "source": "Skyscanner"})
    print("PASS: test_deal_client_add_signature")


# ─── Champion Client Tests ───

def test_champion_client_base_path():
    config = ClientConfig()
    client = ChampionClient(config)
    assert client.base == "/api/champions"
    print("PASS: test_champion_client_base_path")


# ─── Product Client Tests ───

def test_product_client_base_path():
    config = ClientConfig()
    client = ProductClient(config)
    assert client.base == "/api/products"
    print("PASS: test_product_client_base_path")


def test_product_client_add_default_tags():
    config = ClientConfig()
    client = ProductClient(config)
    with patch.object(client, "_request", return_value={"id": "1"}) as mock:
        client.add(name="Test", price=9.99)
        mock.assert_called_once_with("POST", "", {"name": "Test", "price": 9.99,
                                                 "description": "", "tags": []})
    print("PASS: test_product_client_add_default_tags")


# ─── Search Client Tests ───

def test_search_client_search():
    config = ClientConfig(api_url="https://api.test.com", api_key="mk_key")
    client = SearchClient(config)
    with patch("urllib.request.urlopen") as mock:
        mock.return_value.__enter__ = lambda s: s
        mock.return_value.__exit__ = MagicMock(return_value=False)
        mock.return_value.read.return_value = json.dumps({"results": []}).encode()
        result = client.search("organic eggs")
        assert "results" in result
    print("PASS: test_search_client_search")


# ─── Export Client Tests ───

def test_export_client_json():
    config = ClientConfig(api_url="https://api.test.com", api_key="mk_key")
    client = ExportClient(config)
    with patch("urllib.request.urlopen") as mock:
        mock.return_value.__enter__ = lambda s: s
        mock.return_value.__exit__ = MagicMock(return_value=False)
        mock.return_value.read.return_value = json.dumps({"data": []}).encode()
        result = client.json()
        assert "data" in result
    print("PASS: test_export_client_json")


def test_export_client_csv():
    config = ClientConfig(api_url="https://api.test.com", api_key="mk_key")
    client = ExportClient(config)
    with patch("urllib.request.urlopen") as mock:
        mock.return_value.__enter__ = lambda s: s
        mock.return_value.__exit__ = MagicMock(return_value=False)
        mock.return_value.read.return_value = b"id,name\n1,test"
        result = client.csv("coins")
        assert "id,name" in result
    print("PASS: test_export_client_csv")


# ─── Team Client Tests ───

def test_team_client_list():
    config = ClientConfig(api_url="https://api.test.com", api_key="mk_key")
    client = TeamClient(config)
    with patch("urllib.request.urlopen") as mock:
        mock.return_value.__enter__ = lambda s: s
        mock.return_value.__exit__ = MagicMock(return_value=False)
        mock.return_value.read.return_value = json.dumps({"teams": [{"name": "alpha"}]}).encode()
        result = client.list()
        assert len(result) == 1
        assert result[0]["name"] == "alpha"
    print("PASS: test_team_client_list")


def test_team_client_create():
    config = ClientConfig(api_url="https://api.test.com", api_key="mk_key")
    client = TeamClient(config)
    with patch("urllib.request.urlopen") as mock:
        mock.return_value.__enter__ = lambda s: s
        mock.return_value.__exit__ = MagicMock(return_value=False)
        mock.return_value.read.return_value = json.dumps({"name": "beta", "id": "2"}).encode()
        result = client.create("beta")
        assert result["name"] == "beta"
    print("PASS: test_team_client_create")


# ─── AI Client Tests ───

def test_ai_client_ask():
    config = ClientConfig(api_url="https://api.test.com", api_key="mk_key")
    client = AIClient(config)
    with patch("urllib.request.urlopen") as mock:
        mock.return_value.__enter__ = lambda s: s
        mock.return_value.__exit__ = MagicMock(return_value=False)
        mock.return_value.read.return_value = json.dumps({"response": "Hello!"}).encode()
        result = client.ask("Say hello")
        assert result["response"] == "Hello!"
    print("PASS: test_ai_client_ask")


# ─── Error Handling Tests ───

def test_client_handles_connection_error():
    config = ClientConfig(api_url="https://invalid.example.com", api_key="mk_key")
    client = MermicornClient(api_url=config.api_url, api_key=config.api_key)
    result = client.health()
    assert "error" in result
    print("PASS: test_client_handles_connection_error")


def test_base_client_handles_http_error():
    import urllib.error
    config = ClientConfig(api_url="https://api.test.com", api_key="mk_key")
    client = _BaseClient(config, "/api/items")
    with patch("urllib.request.urlopen") as mock:
        error_resp = MagicMock()
        error_resp.read.return_value = b'{"detail": "not found"}'
        error = urllib.error.HTTPError(
            "https://api.test.com", 404, "Not Found", {}, error_resp
        )
        mock.side_effect = error
        result = client._request("GET")
        assert "error" in result
    print("PASS: test_base_client_handles_http_error")


# ─── Package Structure Tests ───

def test_package_has_init():
    init = ROOT / "mermicorn_client" / "__init__.py"
    assert init.exists(), "Package __init__.py missing"
    print("PASS: test_package_has_init")


def test_setup_exists():
    setup = ROOT / "setup.py"
    assert setup.exists(), "setup.py missing"
    content = setup.read_text()
    assert "mermicorn-client" in content
    print("PASS: test_setup_exists")


def test_readme_exists():
    readme = ROOT / "README.md"
    assert readme.exists(), "README.md missing"
    print("PASS: test_readme_exists")


def test_no_secrets_in_code():
    import re
    secret_patterns = [r"ghp_[A-Za-z0-9]{36}", r"sk-[A-Za-z0-9]{48}", r"API_KEY\s*=\s*['\"][^'\"]{10,}['\"]"]
    for py_file in ROOT.rglob("*.py"):
        if "test_" in py_file.name or "__pycache__" in str(py_file):
            continue
        content = py_file.read_text()
        for pattern in secret_patterns:
            assert not re.search(pattern, content), f"Secret found in {py_file.name}"
    print("PASS: test_no_secrets_in_code")


# ─── Run All ───

def run_all():
    tests = [
        test_client_config_defaults,
        test_client_config_custom,
        test_client_config_env_fallback,
        test_mermicorn_client_init,
        test_mermicorn_client_has_all_services,
        test_client_types,
        test_base_client_init,
        test_base_client_request_url_construction,
        test_base_client_headers,
        test_coin_client_base_path,
        test_coin_client_add_signature,
        test_vehicle_client_base_path,
        test_vehicle_client_add_signature,
        test_deal_client_base_path,
        test_deal_client_add_signature,
        test_champion_client_base_path,
        test_product_client_base_path,
        test_product_client_add_default_tags,
        test_search_client_search,
        test_export_client_json,
        test_export_client_csv,
        test_team_client_list,
        test_team_client_create,
        test_ai_client_ask,
        test_client_handles_connection_error,
        test_base_client_handles_http_error,
        test_package_has_init,
        test_setup_exists,
        test_readme_exists,
        test_no_secrets_in_code,
    ]
    passed = failed = 0
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"FAIL: {test.__name__}: {e}")
            failed += 1
    print(f"\n{'='*50}")
    print(f"Results: {passed} passed, {failed} failed, {len(tests)} total")
    return failed == 0


if __name__ == "__main__":
    sys.exit(0 if run_all() else 1)
