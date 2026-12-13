"""
Mermicorn Client — Shared Python Client
=========================================
Connects all vertical repos to the central platform.
Usage:
    from mermicorn_client import MermicornClient
    client = MermicornClient(api_key="mk_...")
    client.coins.add(name="Morgan", year=1889, grade="VF-30", price=52)
"""

import os
import json
import urllib.request
import urllib.error
from http.client import HTTPException
from urllib.parse import urlencode, quote
from typing import Any, Optional
from dataclasses import dataclass


class MermicornReadError(RuntimeError):
    """Collection or export read failed; no successful empty result was observed."""

    def __init__(self, operation: str, reason: str, status: int | None = None):
        self.operation = operation
        self.status = status
        self.reason = reason
        suffix = f" (HTTP {status})" if status is not None else ""
        super().__init__(f"{operation}: {reason}{suffix}")


def _read_bytes(req, timeout: int, operation: str) -> bytes:
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        raise MermicornReadError(operation, "HTTP request failed", error.code) from None
    except (OSError, HTTPException, ValueError):
        raise MermicornReadError(operation, "transport failed") from None


def _read_collection(config, path: str, resource: str, timeout: int) -> list:
    url = config.api_url.rstrip("/") + path
    req = urllib.request.Request(url, headers={"X-API-Key": config.api_key})
    operation = f"list {resource}"
    body = _read_bytes(req, timeout, operation)
    try:
        result = json.loads(body)
    except (UnicodeError, ValueError):
        raise MermicornReadError(operation, "invalid JSON response") from None
    if not isinstance(result, dict) or "error" in result or not isinstance(result.get(resource), list):
        raise MermicornReadError(operation, "invalid collection response")
    return result[resource]


@dataclass
class ClientConfig:
    api_url: str = ""
    api_key: str = ""
    timeout: int = 30
    
    def __post_init__(self):
        if not self.api_url:
            self.api_url = os.environ.get("MERMICORN_API_URL", "http://localhost:8000")
        if not self.api_key:
            self.api_key = os.environ.get("MERMICORN_API_KEY", "")


class MermicornClient:
    """Unified client for all Mermicorn services."""
    
    def __init__(self, api_url: str = "", api_key: str = ""):
        self.config = ClientConfig(api_url=api_url, api_key=api_key)
        self.coins = CoinClient(self.config)
        self.vehicles = VehicleClient(self.config)
        self.deals = DealClient(self.config)
        self.champions = ChampionClient(self.config)
        self.products = ProductClient(self.config)
        self.search = SearchClient(self.config)
        self.export = ExportClient(self.config)
        self.teams = TeamClient(self.config)
        self.ai = AIClient(self.config)
    
    def health(self) -> dict:
        return self._request("GET", "/health")
    
    def _request(self, method: str, path: str, body: Any = None) -> dict:
        url = self.config.api_url.rstrip("/") + path
        opts = {"method": method, "headers": {"Content-Type": "application/json", "X-API-Key": self.config.api_key}}
        if body is not None:
            opts["data"] = json.dumps(body).encode()
        req = urllib.request.Request(url, **opts)
        try:
            with urllib.request.urlopen(req, timeout=self.config.timeout) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            try:
                return {"error": json.loads(e.read())}
            except (UnicodeError, ValueError):
                return {"error": {"status": e.code, "message": "HTTP request failed"}}
        except Exception as e:
            return {"error": str(e)}


class _BaseClient:
    def __init__(self, config: ClientConfig, base_path: str):
        self.config = config
        self.base = base_path
    
    def _request(self, method: str, path: str = "", body: Any = None) -> dict:
        url = self.config.api_url.rstrip("/") + self.base + path
        opts = {"method": method, "headers": {"Content-Type": "application/json", "X-API-Key": self.config.api_key}}
        if body is not None:
            opts["data"] = json.dumps(body).encode()
        req = urllib.request.Request(url, **opts)
        try:
            with urllib.request.urlopen(req, timeout=self.config.timeout) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            try:
                return {"error": json.loads(e.read())}
            except (UnicodeError, ValueError):
                return {"error": {"status": e.code, "message": "HTTP request failed"}}
        except Exception as e:
            return {"error": str(e)}
    
    def list(self) -> list:
        return _read_collection(self.config, self.base, self.resource, self.config.timeout)
    
    def add(self, **kwargs) -> dict:
        return self._request("POST", "", kwargs)


class CoinClient(_BaseClient):
    def __init__(self, config):
        super().__init__(config, "/api/coins")
        self.resource = "coins"
    
    def add(self, name: str, year: int, grade: str, price: float) -> dict:
        return super().add(name=name, year=year, grade=grade, price=price)


class VehicleClient(_BaseClient):
    def __init__(self, config):
        super().__init__(config, "/api/vehicles")
        self.resource = "vehicles"
    
    def add(self, year: int, make: str, model: str, price: float, mileage: int = 0) -> dict:
        return super().add(year=year, make=make, model=model, price=price, mileage=mileage)


class DealClient(_BaseClient):
    def __init__(self, config):
        super().__init__(config, "/api/deals")
        self.resource = "deals"
    
    def add(self, destination: str, price: float, dates: str, source: str = "") -> dict:
        return super().add(destination=destination, price=price, dates=dates, source=source)


class ChampionClient(_BaseClient):
    def __init__(self, config):
        super().__init__(config, "/api/champions")
        self.resource = "champions"
    
    def add(self, name: str, tier: str, win_rate: float) -> dict:
        return super().add(name=name, tier=tier, win_rate=win_rate)


class ProductClient(_BaseClient):
    def __init__(self, config):
        super().__init__(config, "/api/products")
        self.resource = "products"
    
    def add(self, name: str, price: float, description: str = "", tags: list = None) -> dict:
        return super().add(name=name, price=price, description=description, tags=tags or [])


class SearchClient:
    def __init__(self, config):
        self.config = config
    
    def search(self, query: str) -> dict:
        url = self.config.api_url.rstrip("/") + "/api/search?" + urlencode({"q": query})
        req = urllib.request.Request(url, headers={"X-API-Key": self.config.api_key})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read())
        except Exception as e:
            return {"error": str(e)}


class ExportClient:
    def __init__(self, config):
        self.config = config
    
    def json(self) -> dict:
        url = self.config.api_url.rstrip("/") + "/api/export/json"
        req = urllib.request.Request(url, headers={"X-API-Key": self.config.api_key})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read())
        except Exception as e:
            return {"error": str(e)}
    
    def csv(self, table: str) -> str:
        url = self.config.api_url.rstrip("/") + "/api/export/csv/" + quote(table, safe="")
        req = urllib.request.Request(url, headers={"X-API-Key": self.config.api_key})
        body = _read_bytes(req, 30, "CSV export")
        try:
            return body.decode()
        except UnicodeError:
            raise MermicornReadError("CSV export", "invalid text encoding") from None


class TeamClient:
    def __init__(self, config):
        self.config = config
    
    def create(self, name: str) -> dict:
        url = self.config.api_url.rstrip("/") + "/api/teams"
        req = urllib.request.Request(url, data=json.dumps({"name": name}).encode(),
                                     headers={"Content-Type": "application/json", "X-API-Key": self.config.api_key})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read())
        except Exception as e:
            return {"error": str(e)}
    
    def list(self) -> list:
        return _read_collection(self.config, "/api/teams", "teams", 15)


class AIClient:
    def __init__(self, config):
        self.config = config
    
    def ask(self, prompt: str, max_tokens: int = 500) -> dict:
        url = self.config.api_url.rstrip("/") + "/api/ai/ask"
        req = urllib.request.Request(url, data=json.dumps({"prompt": prompt, "max_tokens": max_tokens}).encode(),
                                     headers={"Content-Type": "application/json", "X-API-Key": self.config.api_key})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read())
        except Exception as e:
            return {"error": str(e)}
