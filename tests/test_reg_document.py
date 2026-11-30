"""Registered Document (Bhu Bharati) checks: the reply parser, the captcha check, the single-use
captcha session and the routes. No network: the portal is a fake, and the data is made up
(never a real person's details).

Run from the repo root:  python -m pytest tests
"""
import io
from datetime import date

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pypdf import PdfReader

from backend.core.errors import BAD_INPUT, NOT_FOUND, PORTAL_DOWN, PortalError
from backend.routers import reg_document as router_mod
from backend.scrapers.reg_document import client

ONE_RECORD = """<table><tr><th>Document No</th><th>Year</th><th>Nature of Document</th></tr>
<tr><td>123</td><td>2024</td><td>SALE DEED</td></tr></table>"""
LIST = """<table><tr><th>Survey No</th><th>Extent</th></tr>
<tr><td>12/A</td><td>1.20</td></tr><tr><td>13</td><td>0.10</td></tr></table>"""
PAIRS = """<table><tr><td>Executant</td><td>TEST SELLER</td></tr><tr><td>Claimant</td><td>TEST BUYER</td></tr></table>"""
GIF = b"GIF89a" + b"\x00" * 20


def _raises(user_message, fn, *args, **kwargs):
    with pytest.raises(PortalError) as info:
        fn(*args, **kwargs)
    assert info.value.user_message == user_message


TOKEN = "PAGETOKEN1+abc="  # a made-up page token; a real one changes with every page load


def _verdict_reply(word: str, token: str = TOKEN, mode: str = "NotDoEncry") -> str:
    return f'"{client._enc(word)}#{token}--{mode}"'  # the portal answers a JSON string


# ---------- the reply ----------

def test_one_record_becomes_label_value_pairs():
    r = client._parse_result(ONE_RECORD)
    assert r["fields"] == [("Document No", "123"), ("Year", "2024"), ("Nature of Document", "SALE DEED")]


def test_a_list_stays_a_table():
    r = client._parse_result(LIST)
    assert r["tables"] == [{"headers": ["Survey No", "Extent"], "rows": [["12/A", "1.20"], ["13", "0.10"]]}]


def test_two_column_rows_are_label_value_pairs():
    assert client._parse_result(PAIRS)["fields"] == [("Executant", "TEST SELLER"), ("Claimant", "TEST BUYER")]


def test_1_means_no_such_document():
    _raises(NOT_FOUND, client._parse_result, " 1 ")


def test_the_portals_refusal_is_not_shown_as_a_result():
    refused = '<input type="hidden" id="capflag2" value="SAME==" />' + ONE_RECORD
    _raises(PORTAL_DOWN, client._parse_result, refused, "SAME==")
    assert client._parse_result(refused, "OTHER==")["fields"]  # a different flag is a real result


def test_a_reply_with_no_record_is_the_portals_fault():
    _raises(PORTAL_DOWN, client._parse_result, "<html><body>Maintenance</body></html>")


# ---------- the captcha check, read as the page reads it ----------

def test_captcha_verdicts():
    assert client._captcha_verdict(_verdict_reply("true"), TOKEN) == "true"
    assert client._captcha_verdict(_verdict_reply("false", mode="DoEncry"), TOKEN) == "false"
    assert client._captcha_verdict("<html>error page</html>", TOKEN) == "error"


def test_a_check_with_another_page_loads_token_is_not_accepted():
    """The token changes with every page load: one copied from another load must not pass."""
    assert client._captcha_verdict(_verdict_reply("true", token="OTHERLOAD9+xyz="), TOKEN) == "error"


# ---------- the session, against a fake portal ----------

@pytest.fixture
def portal(monkeypatch):
    """A fake portal: records each call, answers by path."""
    calls, answers = [], {}

    def call(_client, method, path, **kwargs):
        calls.append(path)
        body = answers.get(path, "")
        return httpx.Response(200, content=body if isinstance(body, bytes) else body.encode())

    monkeypatch.setattr(client, "_call", call)
    answers["/RegDocumentDetails"] = ('<input type="hidden" name="capflag" id="capflag" value="PAGEFLAG==" />'
                                      f'<script>var uuid="{TOKEN}"; var c=dec_aes(uuid);</script>')
    answers["/captchaKnowYourSro"] = GIF
    return calls, answers


def _search(session_id, **over):
    fields = {"session_id": session_id, "captcha": "AB12C", "office_id": "45", "doc_no": "123", "year": "2024"}
    return client.fetch_document(**{**fields, **over})


def test_a_session_gives_a_picture_and_is_spent_by_one_answer(portal):
    calls, answers = portal
    s = client.start_session()
    assert s["captcha_mime"] == "image/gif" and s["captcha_b64"]
    answers["/checkcaptchaforRegDocDetail"] = _verdict_reply("true")
    answers["/getDocDataInfo"] = ONE_RECORD
    assert _search(s["session_id"])["fields"][0] == ("Document No", "123")
    _raises(client.CAPTCHA_EXPIRED, _search, s["session_id"])  # single use, win or lose


def test_a_wrong_captcha_spends_the_session_and_never_searches(portal):
    calls, answers = portal
    s = client.start_session()
    answers["/checkcaptchaforRegDocDetail"] = _verdict_reply("false")
    _raises(client.WRONG_CAPTCHA, _search, s["session_id"])
    assert "/getDocDataInfo" not in calls
    _raises(client.CAPTCHA_EXPIRED, _search, s["session_id"])


def test_wrong_input_is_refused_before_the_session_is_spent(portal):
    s = client.start_session()
    before = len(client._sessions)
    for bad in ({"captcha": ""}, {"doc_no": "12a"}, {"year": "24"}, {"year": str(date.today().year + 1)},
                {"office_id": "45&x=1"}):
        _raises(BAD_INPUT, _search, s["session_id"], **bad)
    assert len(client._sessions) == before  # still there for a corrected attempt


def test_an_unknown_session_is_expired():
    _raises(client.CAPTCHA_EXPIRED, _search, "no-such-session")


def test_a_reply_that_is_not_an_image_is_the_portals_fault(portal):
    calls, answers = portal
    answers["/captchaKnowYourSro"] = "<html>Something went wrong</html>"
    _raises(PORTAL_DOWN, client.start_session)


# ---------- the routes ----------

def _app():
    app = FastAPI()
    app.include_router(router_mod.router)
    return TestClient(app)


BODY = {"session_id": "s", "captcha": "AB12C", "district_id": "5", "office_id": "45", "doc_no": "123", "year": "2024"}


@pytest.mark.parametrize("message,status", [(client.WRONG_CAPTCHA, 422), (client.CAPTCHA_EXPIRED, 410),
                                            (NOT_FOUND, 404), (BAD_INPUT, 400), (PORTAL_DOWN, 502)])
def test_errors_reach_the_page_with_their_message(monkeypatch, message, status):
    def fail(**_):
        raise PortalError(message, "test")
    monkeypatch.setattr(client, "fetch_document_pdf", fail)
    r = _app().post("/api/reg-document/pdf", json=BODY)
    assert r.status_code == status and r.json()["detail"] == message


def test_the_result_is_our_pdf_with_its_front_page(monkeypatch):
    monkeypatch.setattr(client, "fetch_document", lambda **_: client._parse_result(ONE_RECORD + LIST))
    monkeypatch.setattr(client, "fetch_districts", lambda: [{"value": "5", "label": "Rangareddy"}])
    monkeypatch.setattr(client, "fetch_offices", lambda d: [{"value": "45", "label": "Test Tahsildar Office"}])
    r = _app().post("/api/reg-document/pdf", json=BODY)
    assert r.status_code == 200 and r.headers["content-type"] == "application/pdf"
    assert 'filename="Registered Document - Document No. 123 of 2024 - Test Tahsildar Office.pdf"' in r.headers["content-disposition"]
    reader = PdfReader(io.BytesIO(r.content))
    assert "TruEstate" in reader.pages[0].extract_text()
    assert "SALE DEED" in "".join(p.extract_text() for p in reader.pages[1:])
