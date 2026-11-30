import anyio.to_thread
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from qq_mail import send_email

CLIENT_HEADER = "x-deep-agents-ui"
CLIENT_HEADER_VALUE = "deep-agents-ui"
MAX_BODY_BYTES = 200_000


async def send_report(request: Request) -> JSONResponse:
    """Mail the report to the address pinned in QQ_SMTP_TO.

    The recipient is never read from the request body, so this endpoint can only
    ever deliver to the owner's own mailbox.
    """
    if request.headers.get(CLIENT_HEADER) != CLIENT_HEADER_VALUE:
        return JSONResponse(
            {"ok": False, "detail": "Missing or mismatched X-Deep-Agents-UI header."},
            status_code=403,
        )

    raw = await request.body()
    if len(raw) > MAX_BODY_BYTES:
        return JSONResponse(
            {"ok": False, "detail": "Request body too large."}, status_code=413
        )

    try:
        payload = await request.json()
    except ValueError:
        return JSONResponse(
            {"ok": False, "detail": "Request body must be valid JSON."},
            status_code=400,
        )
    if not isinstance(payload, dict):
        return JSONResponse(
            {"ok": False, "detail": "Request body must be a JSON object."},
            status_code=400,
        )

    subject = str(payload.get("subject") or "").strip()
    body = str(payload.get("body") or "").strip()
    if not subject or not body:
        return JSONResponse(
            {"ok": False, "detail": "Both subject and body are required."},
            status_code=400,
        )

    detail = await anyio.to_thread.run_sync(send_email, subject, body)
    return JSONResponse({"ok": detail.startswith("SENT"), "detail": detail})


app = Starlette(routes=[Route("/email/send", send_report, methods=["POST"])])
