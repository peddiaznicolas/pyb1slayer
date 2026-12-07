import httpx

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


def test_version():
    import pyb1slayer

    assert pyb1slayer.__version__ == "0.2.0"
