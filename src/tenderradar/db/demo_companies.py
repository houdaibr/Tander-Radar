from decimal import Decimal
from typing import Any

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from tenderradar.db.models import CompanyRow
from tenderradar.db.session import SessionLocal

DEMO_COMPANIES: list[dict[str, Any]] = [
    {
        "name": "Occitanie Numérique",
        "services": (
            "Entreprise de services numériques à Toulouse. Développement "
            "d'applications web et mobiles, maintenance de logiciels, hébergement "
            "cloud et infogérance, assistance technique informatique pour les "
            "collectivités et les hôpitaux."
        ),
        "regions": ["FRJ"],
        "value_min": Decimal(40000),
        "value_max": Decimal(1000000),
        "cpv_codes": ["72000000", "72267000", "72500000", "48000000"],
        "certifications": ["ISO 27001"],
        "excluded_words": ["imprimante", "photocopieur"],
        "works_remotely": True,
    },
    {
        "name": "Propreté Île-de-France",
        "services": (
            "Entreprise de nettoyage en Île-de-France. Nettoyage de bureaux, "
            "d'écoles et de bâtiments publics, vitrerie, entretien des parties "
            "communes, désinfection et gestion des déchets de bureau."
        ),
        "regions": ["FR1"],
        "value_min": Decimal(20000),
        "value_max": Decimal(500000),
        "cpv_codes": ["90910000", "90911200", "90919200", "90911000"],
        "certifications": ["Qualipropre"],
        "excluded_words": ["voirie"],
        "works_remotely": False,
    },
    {
        "name": "Toitures du Rhône",
        "services": (
            "Entreprise de couverture près de Lyon. Réfection et étanchéité de "
            "toitures, charpente, zinguerie, pose de panneaux photovoltaïques en "
            "toiture, désamiantage de toitures pour les bâtiments publics."
        ),
        "regions": ["FRK26", "FRK21", "FRK24"],
        "value_min": Decimal(30000),
        "value_max": Decimal(800000),
        "cpv_codes": ["45261000", "45261210", "45261410", "45260000"],
        "certifications": ["Qualibat"],
        "excluded_words": [],
        "works_remotely": False,
    },
]


def save_demo_companies(session: Session) -> None:
    statement = insert(CompanyRow).values(DEMO_COMPANIES)
    columns_to_update = {
        name: statement.excluded[name] for name in DEMO_COMPANIES[0] if name != "name"
    }
    session.execute(
        statement.on_conflict_do_update(index_elements=["name"], set_=columns_to_update)
    )


def main() -> None:
    with SessionLocal() as session:
        save_demo_companies(session)
        session.commit()
