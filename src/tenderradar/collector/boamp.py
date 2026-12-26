import json
from collections.abc import Iterator
from datetime import date, datetime
from typing import Any

import httpx

from tenderradar.collector.nuts import to_nuts
from tenderradar.collector.retry import send_with_retry
from tenderradar.domain.tender import Tender

BASE_URL = (
    "https://boamp-datadila.opendatasoft.com"
    "/api/explore/v2.1/catalog/datasets/boamp/records"
)
PAGE_SIZE = 100


class BoampClient:
    def __init__(self, http: httpx.Client) -> None:
        self.http = http

    def fetch_since(self, since: date) -> Iterator[dict[str, Any]]:
        offset = 0
        while True:
            params: dict[str, str | int] = {
                "where": f"dateparution>=date'{since.isoformat()}'",
                "order_by": "dateparution,idweb",
                "limit": PAGE_SIZE,
                "offset": offset,
            }
            request = self.http.build_request("GET", BASE_URL, params=params)
            response = send_with_retry(self.http, request)
            records = response.json()["results"]
            yield from records
            if len(records) < PAGE_SIZE:
                return
            offset += PAGE_SIZE


def walk_cpv(node: Any) -> Iterator[str]:
    if isinstance(node, dict):
        if node.get("@listName") == "cpv" and "#text" in node:
            yield node["#text"]
        if isinstance(node.get("classPrincipale"), str):
            yield node["classPrincipale"]
        for value in node.values():
            yield from walk_cpv(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk_cpv(value)


def read_cpv_codes(record: dict[str, Any]) -> list[str]:
    donnees = record.get("donnees")
    if not donnees:
        return []
    return list(dict.fromkeys(walk_cpv(json.loads(donnees))))


def to_tender(record: dict[str, Any]) -> Tender:
    deadline = record.get("datelimitereponse")
    return Tender(
        source="boamp",
        source_id=record["idweb"],
        title=record["objet"],
        buyer=record["nomacheteur"],
        notice_type=record["nature"],
        published_on=date.fromisoformat(record["dateparution"]),
        url=record["url_avis"],
        deadline=datetime.fromisoformat(deadline) if deadline else None,
        places=to_nuts(record.get("code_departement") or []),
        cpv_codes=read_cpv_codes(record),
        linked_ids=record.get("annonce_lie") or [],
        raw=record,
    )
