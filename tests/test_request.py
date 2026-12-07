import httpx

from tests.conftest import BASE_URL


def test_expand_in_query_string(sl):
    qs = sl.request("Orders").expand("DocumentLines").top(5)._build_query_string()
    assert "$expand=DocumentLines" in qs
    assert "$top=5" in qs


async def test_get_metadata_returns_xml(sl):
    xml = '<?xml version="1.0"?><edmx:Edmx Version="1.0"></edmx:Edmx>'
    sl.respx.get(BASE_URL + "$metadata").mock(return_value=httpx.Response(200, text=xml))
    assert await sl.get_metadata() == xml
