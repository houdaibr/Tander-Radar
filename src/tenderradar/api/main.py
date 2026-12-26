from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from tenderradar.api import tenders, companies
from tenderradar.db.session import get_session

app = FastAPI(title="TenderRadar")


@app.get("/health")
def health(session: Annotated[Session, Depends(get_session)]) -> dict[str, str]:
    session.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}


app.include_router(tenders.router)
app.include_router(companies.router)

