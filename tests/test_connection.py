import httpx
import pytest

from pyb1slayer.exceptions import SLConnectionError

BASE_URL = "https://sl.test/b1s/v1/"


async def test_patch_204_returns_none(sl):
    route = sl.respx.patch(BASE_URL + "BusinessPartners('C1')").mock(
        return_value=httpx.Response(204)
    )
    result = await sl.request("BusinessPartners", "C1").patch({"CardName": "X"})
    assert result is None
    assert route.called


async def test_post_no_content_returns_none(sl):
    route = sl.respx.post(BASE_URL + "BusinessPartners").mock(
        return_value=httpx.Response(204)
    )
    result = await (
        sl.request("BusinessPartners").prefer_no_content().post({"CardCode": "C2"})
    )
    assert result is None
    assert route.calls.last.request.headers["Prefer"] == "return-no-content"


async def test_relogin_on_401(sl, monkeypatch):
    async def no_sleep(_):
        return None

    monkeypatch.setattr("asyncio.sleep", no_sleep)
    sl.respx.get(BASE_URL + "BusinessPartners('C1')").mock(
        side_effect=[
            httpx.Response(401, json={"error": {"message": {"value": "expired"}}}),
            httpx.Response(200, json={"CardCode": "C1"}),
        ]
    )
    result = await sl.request("BusinessPartners", "C1").get()
    assert result == {"CardCode": "C1"}
    assert sl.login_route.call_count == 2


@pytest.fixture
def no_sleep(monkeypatch):
    async def _no_sleep(_):
        return None

    monkeypatch.setattr("asyncio.sleep", _no_sleep)


async def test_post_not_retried_on_read_timeout(sl, no_sleep):
    route = sl.respx.post(BASE_URL + "Invoices").mock(
        side_effect=[httpx.ReadTimeout("timeout"), httpx.Response(201, json={"DocEntry": 1})]
    )
    with pytest.raises(SLConnectionError):
        await sl.request("Invoices").post({"CardCode": "C1"})
    assert route.call_count == 1


async def test_patch_not_retried_on_read_timeout(sl, no_sleep):
    route = sl.respx.patch(BASE_URL + "Invoices(1)").mock(
        side_effect=[httpx.ReadTimeout("timeout"), httpx.Response(204)]
    )
    with pytest.raises(SLConnectionError):
        await sl.request("Invoices", 1).patch({"Comments": "x"})
    assert route.call_count == 1


async def test_post_retried_on_connect_error(sl, no_sleep):
    route = sl.respx.post(BASE_URL + "Invoices").mock(
        side_effect=[httpx.ConnectError("refused"), httpx.Response(201, json={"DocEntry": 1})]
    )
    result = await sl.request("Invoices").post({"CardCode": "C1"})
    assert result == {"DocEntry": 1}
    assert route.call_count == 2


async def test_get_retried_on_read_timeout(sl, no_sleep):
    route = sl.respx.get(BASE_URL + "BusinessPartners('C1')").mock(
        side_effect=[httpx.ReadTimeout("timeout"), httpx.Response(200, json={"CardCode": "C1"})]
    )
    result = await sl.request("BusinessPartners", "C1").get()
    assert result == {"CardCode": "C1"}
    assert route.call_count == 2


def test_version():
    import pyb1slayer

    assert pyb1slayer.__version__ == "0.2.0"
