import httpx
import pytest

from pyb1slayer.exceptions import SLRequestError, parse_sl_error

V1 = {"error": {"code": -10, "message": {"lang": "en-us", "value": "Duplicate key"}}}


def test_parse_sl_error_v1():
    resp = httpx.Response(400, json=V1)
    assert parse_sl_error(resp) == (-10, "Duplicate key")


def test_parse_sl_error_v2():
    resp = httpx.Response(400, json={"error": {"code": "-5006", "message": "Not supported"}})
    assert parse_sl_error(resp) == (-5006, "Not supported")


def test_parse_sl_error_non_json():
    resp = httpx.Response(502, text="Bad gateway")
    assert parse_sl_error(resp) == (None, "Bad gateway")


def test_parse_sl_error_json_without_error_key():
    resp = httpx.Response(400, json={"foo": "bar"})
    assert parse_sl_error(resp) == (None, resp.text)


async def test_request_error_has_code(sl):
    sl.respx.get("https://sl.test/b1s/v1/Items").mock(
        return_value=httpx.Response(400, json=V1)
    )
    with pytest.raises(SLRequestError) as exc:
        await sl._make_request("GET", "Items")
    assert exc.value.code == -10
    assert str(exc.value) == "[SL--10] Duplicate key"
    assert "Duplicate key" in exc.value.raw_response
