import json
import re
from collections.abc import Iterator
from typing import Any

from tenderradar.db.models import TenderRow

MAX_CHARS = 4000
PROJECT = "cac:ProcurementProject"
DESCRIPTION = "cbc:Description"
# the older BOAMP forms (FNSimple, MAPA, DSP): keys that hold the subject,
# and the branches that only hold legal boilerplate.
LEGACY_KEYS = {"description", "objet", "principales", "intitule"}
LEGACY_SKIP = {
    "communication",
    "procedure",
    "conditions",
    "justifications",
    "criteres",
    "renseignements",
    "organisme",
    "contact",
}
TAG = re.compile(r"<[^>]+>")


def strings(node: Any) -> Iterator[str]:
    """Every sentence under a node, unwrapping the eForms {"#text": ...} boxes."""
    if isinstance(node, dict):
        if isinstance(node.get("#text"), str):
            yield node["#text"]
        else:
            for value in node.values():
                yield from strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from strings(value)
    elif isinstance(node, str):
        yield node


def projects(node: Any) -> Iterator[dict[str, Any]]:
    """Every cac:ProcurementProject: the notice's own, and one per lot."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == PROJECT and isinstance(value, dict):
                yield value
            else:
                yield from projects(value)
    elif isinstance(node, list):
        for value in node:
            yield from projects(value)


def legacy_strings(node: Any) -> Iterator[str]:
    """The subject of an FNSimple, MAPA or DSP notice, without the boilerplate."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in LEGACY_SKIP:
                continue
            if key in LEGACY_KEYS:
                yield from strings(value)
            else:
                yield from legacy_strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from legacy_strings(value)


def join(found: Iterator[str]) -> str:
    unique = dict.fromkeys(part.strip() for part in found)
    return TAG.sub(" ", " ".join(part for part in unique if part))


def boamp_description(raw: dict[str, Any]) -> str:
    donnees = raw.get("donnees")
    if not donnees:
        return ""
    document = json.loads(donnees)
    eforms: list[str] = []
    for project in projects(document):
        eforms.extend(strings(project.get(DESCRIPTION)))
    return join(iter(eforms)) or join(legacy_strings(document))


def ted_text(raw: dict[str, Any]) -> str:
    title = pick_language(raw.get("title-lot"))
    body = pick_language(raw.get("description-lot")) or pick_language(
        raw.get("description-proc")
    )
    return " ".join([*title, *body])


def pick_language(texts: Any) -> list[str]:
    if not isinstance(texts, dict):
        return []
    for language in ("fra", "eng"):
        if language in texts:
            return list(texts[language])
    return list(next(iter(texts.values()), []))


def tender_text(row: TenderRow) -> str:
    if row.source == "boamp":
        description = boamp_description(row.raw)
    else:
        description = ted_text(row.raw)
    return f"{row.title}. {description}".strip()[:MAX_CHARS]
