import httpx
import pytest_asyncio
import respx

from pyb1slayer import SLConnection

BASE_URL = "https://sl.test/b1s/v1/"


@pytest_asyncio.fixture
async def sl():
    """SLConnection against a mocked Service Layer (login and logout mocked)."""
    with respx.mock(assert_all_called=False) as mock:
        login_route = mock.post(BASE_URL + "Login").mock(
            return_value=httpx.Response(
                200,
                json={"SessionId": "abc"},
                headers=[
                    ("Set-Cookie", "B1SESSION=abc; Path=/"),
                    ("Set-Cookie", "ROUTEID=.node1; Path=/"),
                ],
            )
        )
        mock.post(BASE_URL + "Logout").mock(return_value=httpx.Response(204))
        conn = SLConnection(
            url=BASE_URL, company_db="SBODEMO", username="manager", password="secret"
        )
        conn.respx = mock
        conn.login_route = login_route
        async with conn:
            yield conn
