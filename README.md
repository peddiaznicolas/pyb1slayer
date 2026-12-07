# pyb1slayer

> A clean and fluent Python client for **SAP Business One Service Layer**

Inspired by the .NET library [B1SLayer](https://community.sap.com/t5/enterprise-resource-planning-blog-posts-by-members/b1slayer-a-clean-and-easy-way-to-consume-sap-business-one-service-layer/ba-p/13526121), `pyb1slayer` abstracts the complexity of Service Layer and provides a developer-friendly, fluent API for Python.

✅ Automatic session management  
✅ Fluent request builder (`select`, `filter`, `orderby`, etc.)  
✅ Attachments, Ping Pong, Batch, Query Service, Semantic Layer  
✅ UDO/UDT/UDF helpers  
✅ Async-first with `httpx`  
✅ Pydantic-ready models  
✅ API Gateway friendly

---

## Installation

```bash
pip install pyb1slayer
```


---

## Expanding related entities

Use `expand()` to add `$expand` to a request:

```python
order = await sl.request("Orders", 123).expand("DocumentLines").get()
```

## Reading the service metadata

`get_metadata()` returns the raw XML of the Service Layer `$metadata` document as a string:

```python
xml = await sl.get_metadata()
```

## Errors with a Service Layer code

`SLRequestError` exposes the Service Layer error code in `.code` (an `int`, or `None` if the response has no parsed code) and prints it in its string form as `[SL-<code>] <message>`:

```python
from pyb1slayer.exceptions import SLRequestError

try:
    await sl.request("BusinessPartners").post({"CardCode": "C1"})
except SLRequestError as e:
    print(e.code)  # e.g. -10
    print(e)       # e.g. [SL--10] Duplicate key
```

Note: `str(SLRequestError)` is now `[SL-<code>] <message>` (behavior change vs 0.1.x).

Network errors are retried automatically, but `POST` and `PATCH` are not retried after a read timeout (the request may already have been processed by SAP), to avoid creating duplicate documents. Only connection failures where the request never left (connect errors, connect/pool timeouts) are retried for those methods.
