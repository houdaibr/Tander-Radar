import logging

import httpx
from pydantic import BaseModel, Field

from tenderradar.config import get_settings
from tenderradar.db.models import CompanyRow, TenderRow

log = logging.getLogger(__name__)

SYSTEM = (
    "Tu es un expert des marchés publics français. "
    "Tu juges si un avis correspond au profil d'une entreprise. "
    "Réponds uniquement en JSON avec les clés score (0-100), "
    "reasons (max 3 phrases courtes en français) et red_flags (liste, peut être vide)."
    """

Exemple 1
Entreprise : jardinage, espaces verts. Avis : tonte des pelouses de la ville. Lieu: accepté
{"score": 90, "reasons": ["La tonte fait partie de l'entretien des espaces verts", "Le lieu est accepté"], "red_flags": []}

Exemple 2
Entreprise : jardinage, espaces verts. Avis : tonte des pelouses de la ville. Lieu: trop loin
{"score": 30, "reasons": ["Le métier correspond, mais le lieu est trop loin"], "red_flags": ["Lieu trop loin"]}"""
)


class LlmVerdict(BaseModel):
    score: int = Field(ge=0, le=100)
    reasons: list[str] = Field(default_factory=list, max_length=3)
    red_flags: list[str] = Field(default_factory=list)


def profile_prompt(company: CompanyRow) -> str:
    return (
        f"ENTREPRISE: {company.name}\n"
        f"Activité: {company.services}\n"
        f"Régions acceptées (NUTS): {', '.join(company.regions) or 'toutes'}\n"
        f"Travail à distance possible: {'oui' if company.works_remotely else 'non'}\n"
        f"Budget minimum: {company.value_min or 'non précisé'}\n"
        f"Budget maximum: {company.value_max or 'non précisé'}\n"
        f"Codes CPV visés: {', '.join(company.cpv_codes) or 'non précisés'}\n"
        f"Certifications: {', '.join(company.certifications) or 'aucune'}\n"
        f"Mots à éviter: {', '.join(company.excluded_words) or 'aucun'}"
    )


def place_ok(company: CompanyRow, tender: TenderRow) -> bool:
    if company.works_remotely or not company.regions:
        return True
    if tender.places == ["FRA"] or "FRZZZ" in tender.places:
        return True
    return any(place.startswith(tuple(company.regions)) for place in tender.places)


def tender_prompt(company: CompanyRow, tender: TenderRow) -> str:
    return (
        f"AVIS: {tender.search_text or tender.title}\n"
        f"Acheteur: {tender.buyer or 'non précisé'}\n"
        f"Lieux (NUTS): {', '.join(tender.places) or 'non précisé'}\n"
        f"Lieu: {'accepté' if place_ok(company, tender) else 'trop loin'}\n"
        f"Date limite: {tender.deadline or 'non précisée'}\n"
        f"Montant estimé: {tender.estimated_value or 'non précisé'}"
    )


def ask(http: httpx.Client, company: CompanyRow, tender: TenderRow) -> str:
    settings = get_settings()
    response = http.post(
        f"{settings.llm_base_url}/chat/completions",
        headers={"Authorization": f"Bearer {settings.llm_api_key}"},
        json={
            "model": settings.llm_model,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": SYSTEM},
                {
                    "role": "user",
                    "content": f"{profile_prompt(company)}\n\n{tender_prompt(company, tender)}",
                },
            ],
        },
        timeout=300,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def judge(http, company, tender) -> LlmVerdict | None:
    for attempt in (1, 2):
        try:
            return LlmVerdict.model_validate_json(ask(http, company, tender))
        except Exception:
            log.warning(
                "llm attempt %d failed for tender %s", attempt, tender.id, exc_info=True
            )
    return None
