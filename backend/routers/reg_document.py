from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.core import pdf
from backend.core.errors import BAD_INPUT, NOT_FOUND, PortalError
from backend.core.tool_threads import ToolThreads
from backend.scrapers.reg_document import client as reg_client

router = APIRouter(prefix="/api/reg-document", tags=["reg-document"])
_threads = ToolThreads()  # this tool waits on its own threads, not the whole site's

# A wrong or expired captcha is the visitor's to fix: the page loads a new picture.
_STATUS = {NOT_FOUND: 404, BAD_INPUT: 400, reg_client.WRONG_CAPTCHA: 422, reg_client.CAPTCHA_EXPIRED: 410}


def _http_error(exc: PortalError) -> HTTPException:
    return HTTPException(status_code=_STATUS.get(exc.user_message, 502), detail=exc.user_message)


@router.get("/districts")
@_threads.route
def districts():
    try:
        return reg_client.fetch_districts()
    except PortalError as exc:
        raise _http_error(exc)


@router.get("/offices")
@_threads.route
def offices(district_id: str):
    try:
        return reg_client.fetch_offices(district_id)
    except PortalError as exc:
        raise _http_error(exc)


# POST: a new picture every time, never a cached one.
@router.post("/captcha")
@_threads.route
def captcha():
    try:
        return reg_client.start_session()
    except PortalError as exc:
        raise _http_error(exc)


class DocumentRequest(BaseModel):
    session_id: str
    captcha: str
    district_id: str
    office_id: str
    doc_no: str
    year: str


# POST so the document number stays out of the access log.
@router.post("/pdf")
@_threads.route
def document_pdf(req: DocumentRequest):
    try:
        return pdf.response(*reg_client.fetch_document_pdf(**req.model_dump()))
    except PortalError as exc:
        raise _http_error(exc)
