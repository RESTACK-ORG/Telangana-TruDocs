"""Registered Document Details: bhubharati.telangana.gov.in/RegDocumentDetails, public, no login.

A farm-land document registered on Dharani or Bhu Bharati (since November 2020, by the Tahsildar as
joint sub-registrar), found by its document number, year and office. These registrations are not
in IGRS's EC search, so this is the public part of a Telangana EC for farm land (docs/ec-options.md).

How the page works, read from its own JavaScript on 30 Nov 2026:
- The district list is in the page. Picking one loads its offices with
  GET getSROOffice?district=<id>, an <option> fragment.
- The captcha image is GET captchaKnowYourSro?rand_number=<random>, bound to the session's cookies.
- The page checks the typed captcha with GET checkcaptchaforRegDocDetail?captcha=<enc(captcha)>.
  The answer reads "<enc(result)>#<token>--NotDoEncry" (or "--DoEncry"). The token must be the
  page's own `var uuid`, which changes with every page load (found by the first live search:
  a token copied from one load matches no other), so it is read from the page that opened the
  session. The result decrypts to "true", "false" or "error".
- Then POST getDocDataInfo {DocNo, ryear, SRO, captcha: enc(captcha)}. "1" means no such document;
  anything else is the result's HTML. If its hidden capflag2 equals the page's capflag, the
  portal refused the search ("Something went wrong").
- enc() is AES-128-CBC with the site's fixed key and IV, the same as Land Details: the key
  decrypts the page's token (a 16-digit number) and its capflag (RDDETAILCAPCHA).

The visitor types the captcha (trudocs-state SKILL.md §7): the first call opens a portal session and
returns its captcha image; the second sends the answer on that same session, once.
"""
import base64
import html as html_lib
import json
import random
import re
from datetime import date
from functools import lru_cache

import httpx
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from backend.core import pdf
from backend.core.errors import BAD_INPUT, NOT_FOUND, PORTAL_DOWN, PORTAL_TIMEOUT, PortalError
from backend.core.ttl_store import TTLStore
# Same site as Land Details: one throttle for both (tests/test_merge_guards.py), same cipher.
from backend.scrapers.pattadar_passbook.client import USER_AGENT, _AES_IV, _AES_KEY, _enc, _options
from backend.scrapers.pattadar_passbook.client import _throttle as bhu_bharati_throttle

BASE_URL = "https://bhubharati.telangana.gov.in"
LANDING_PATH = "/RegDocumentDetails"
TITLE = "Registered Document"  # the tool's name, on its PDFs' front page
SOURCE = "Bhu Bharati, the Telangana land records portal (bhubharati.telangana.gov.in)"

_throttle = bhu_bharati_throttle
_TOKEN_RE = re.compile(r'var\s+uuid\s*=\s*"([^"]+)"')  # the page's own check token, new on every load

WRONG_CAPTCHA = "That doesn't match the picture. Here's a new one: please try again."
CAPTCHA_EXPIRED = "The picture has expired. Here's a new one: please try again."

# A captcha session waits for the visitor to type: 5 minutes, then it is gone.
_sessions = TTLStore(ttl=300, max_items=300)

# Checked before anything reaches the portal. [0-9], not \d: \d also matches Telugu digits.
_ID_RE = re.compile(r"[0-9]{1,10}")
_DOC_RE = re.compile(r"[0-9]{1,7}")
_YEAR_RE = re.compile(r"(19|20)[0-9]{2}")
_CAPTCHA_RE = re.compile(r"[A-Za-z0-9]{3,10}")


def _client(cookies: dict | None = None, timeout: float = 45.0) -> httpx.Client:
    return httpx.Client(
        base_url=BASE_URL,
        headers={"User-Agent": USER_AGENT, "X-Requested-With": "XMLHttpRequest", "Referer": BASE_URL + LANDING_PATH},
        cookies=cookies, timeout=timeout, follow_redirects=True,
    )


def _call(client: httpx.Client, method: str, path: str, **kwargs) -> httpx.Response:
    try:
        _throttle.wait()
        resp = client.request(method, path, **kwargs)
        resp.raise_for_status()
        return resp
    except httpx.TimeoutException as exc:
        raise PortalError(PORTAL_TIMEOUT, str(exc)) from exc
    except httpx.HTTPError as exc:
        raise PortalError(PORTAL_DOWN, str(exc)) from exc


def _dec(value: str) -> str:
    try:
        cipher = AES.new(_AES_KEY, AES.MODE_CBC, _AES_IV)
        return unpad(cipher.decrypt(base64.b64decode(value)), AES.block_size).decode("utf-8")
    except (ValueError, KeyError):
        return ""


def _check(value: str, pattern: re.Pattern, what: str) -> str:
    value = (value or "").strip()
    if not pattern.fullmatch(value):
        raise PortalError(BAD_INPUT, f"bad {what}")
    return value


def _hidden(page: str, name: str) -> str:
    m = re.search(rf'<input[^>]*\bid="{name}"[^>]*\bvalue="([^"]*)"', page) or \
        re.search(rf'<input[^>]*\bvalue="([^"]*)"[^>]*\bid="{name}"', page)
    return m.group(1) if m else ""


# ---------- the lists (public, and they don't change while we run) ----------

@lru_cache(maxsize=1)
def fetch_districts() -> list:
    with _client() as client:
        page = _call(client, "GET", LANDING_PATH).text
    select = re.search(r'<select[^>]*id="districtID".*?</select>', page, re.S)
    if not select:
        raise PortalError(PORTAL_DOWN, "no district list on the page")
    # "Adilabad|ఆదిలాబాద్": the English name first, as the other tools show it.
    return [{"value": o["value"], "label": o["label"].split("|")[0].strip()} for o in _options(select.group(0))]


@lru_cache(maxsize=64)
def fetch_offices(district_id: str) -> list:
    district_id = _check(district_id, _ID_RE, "district")
    with _client() as client:
        _call(client, "GET", LANDING_PATH)  # the session cookie the list needs
        reply = _call(client, "GET", "/getSROOffice", params={"district": district_id}).text
    return _options(reply)


def _name(rows: list, value: str) -> str:
    return next((r["label"] for r in rows if r["value"] == value), "")


# ---------- the search: a captcha session, then the visitor's answer ----------

def _image_mime(data: bytes) -> str:
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:4] == b"GIF8":
        return "image/gif"
    return ""


def start_session() -> dict:
    """A portal session and its captcha image, for the visitor to read."""
    with _client() as client:
        page = _call(client, "GET", LANDING_PATH).text
        image = _call(client, "GET", "/captchaKnowYourSro", params={"rand_number": str(random.random())}).content
        cookies = dict(client.cookies)
    mime = _image_mime(image)
    if not mime:
        raise PortalError(PORTAL_DOWN, "the captcha reply was not an image")
    token = _TOKEN_RE.search(page)
    if not token:
        raise PortalError(PORTAL_DOWN, "no check token on the page")
    session_id = _sessions.put({"cookies": cookies, "capflag": _hidden(page, "capflag"), "token": token.group(1)})
    return {"session_id": session_id, "captcha_b64": base64.b64encode(image).decode("ascii"), "captcha_mime": mime}


def _captcha_verdict(reply: str, token: str) -> str:
    """'true', 'false' or 'error' from the portal's captcha check, as its page reads it: the
    reply must carry the token of the page that opened this session."""
    try:
        text = json.loads(reply)
    except ValueError:
        text = reply
    if not isinstance(text, str) or "--" not in text:
        return "error"
    answer, _, mode = text.rpartition("--")
    parts = answer.split("#")
    if mode not in ("NotDoEncry", "DoEncry") or len(parts) < 2 or parts[1] != token:
        return "error"
    return _dec(parts[0]) or "error"


def fetch_document(*, session_id: str, captcha: str, office_id: str, doc_no: str, year: str) -> dict:
    # Everything is checked before the session is spent (SKILL.md: validate before consuming).
    office_id = _check(office_id, _ID_RE, "office")
    doc_no = _check(doc_no, _DOC_RE, "document number")
    year = _check(year, _YEAR_RE, "year")
    if int(year) > date.today().year:
        raise PortalError(BAD_INPUT, "a year in the future")
    captcha = _check(captcha, _CAPTCHA_RE, "captcha")
    session = _sessions.pop((session_id or "").strip())
    if session is None:
        raise PortalError(CAPTCHA_EXPIRED, "unknown or expired session")

    secret = _enc(captcha)
    with _client(cookies=session["cookies"]) as client:
        reply = _call(client, "GET", "/checkcaptchaforRegDocDetail", params={"captcha": secret}).text
        verdict = _captcha_verdict(reply, session["token"])
        if verdict == "false":
            raise PortalError(WRONG_CAPTCHA, "the portal said the captcha was wrong")
        if verdict != "true":
            raise PortalError(PORTAL_DOWN, f"captcha check answered {verdict!r}")
        reply = _call(client, "POST", "/getDocDataInfo",
                      data={"DocNo": doc_no, "ryear": year, "SRO": office_id, "captcha": secret}).text
    return _parse_result(reply, session["capflag"])


def _text(cell: str) -> str:
    return " ".join(html_lib.unescape(re.sub(r"<[^>]+>", " ", cell)).split())


def _parse_result(reply: str, capflag: str = "") -> dict:
    """The result as the portal lays it out: label/value pairs, and any tables with headings."""
    if reply.strip() == "1":
        raise PortalError(NOT_FOUND, "the portal found no such document")
    if capflag and _hidden(reply, "capflag2") == capflag:
        raise PortalError(PORTAL_DOWN, "the portal refused the search (capflag2)")
    fields, tables = [], []
    for table in re.findall(r"<table.*?</table>", reply, re.S | re.I):
        rows = [r for r in re.findall(r"<tr.*?</tr>", table, re.S | re.I)]
        head = [_text(c) for r in rows[:1] for c in re.findall(r"<th[^>]*>(.*?)</th>", r, re.S | re.I)]
        body = [[_text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S | re.I)] for r in rows]
        body = [r for r in body if any(r)]
        if head and len(body) == 1 and len(body[0]) == len(head):
            fields += [(h, v) for h, v in zip(head, body[0]) if h]  # one record: label/value
        elif head and body:
            tables.append({"headers": head, "rows": body})
        else:
            fields += [(r[0], " ".join(r[1:])) for r in body if len(r) >= 2 and r[0]]
    if not fields and not tables:
        raise PortalError(PORTAL_DOWN, "no record in the portal's reply")
    return {"fields": fields, "tables": tables}


# ---------- the document as our PDF ----------
# Someone's registration: each PDF is made from its own search and kept nowhere.

def fetch_document_pdf(*, session_id: str, captcha: str, district_id: str, office_id: str, doc_no: str, year: str) -> tuple:
    """(pdf bytes, filename)."""
    record = fetch_document(session_id=session_id, captcha=captcha, office_id=office_id, doc_no=doc_no, year=year)
    doc_no, year = doc_no.strip(), year.strip()
    district = _name(fetch_districts(), district_id.strip()) if _ID_RE.fullmatch(district_id.strip()) else ""
    office = _name(fetch_offices(district_id.strip()), office_id.strip()) if district else ""
    place = ", ".join(p for p in (office, district and f"{district} district") if p)
    searched = f"Document No. {doc_no} of {year}" + (f" · {place}" if place else "")
    story = [pdf.para("Registered Document (Bhu Bharati)", "title"), pdf.para(searched, "sub"), Spacer(0, 5 * mm)]
    if record["fields"]:
        story.append(pdf.fields(record["fields"]))
    for table in record["tables"]:
        n = len(table["headers"])
        rows = [[pdf.para(h, "label") for h in table["headers"]]]
        rows += [[pdf.para(c, "value") for c in (r + [""] * n)[:n]] for r in table["rows"]]
        story += [Spacer(0, 4 * mm), pdf.cells(rows, [180 / n * mm] * n, header=True)]
    content = pdf.build(story, title=f"Registered document: {searched}", source=SOURCE,
                        note="For reference only: not a certified copy of the registered document.")
    return pdf.document(content, TITLE, f"Document No. {doc_no} of {year}", office)
