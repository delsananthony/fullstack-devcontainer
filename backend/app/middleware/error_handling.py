import logging
from urllib.parse import quote

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger(__name__)


class ErrorHandlingMiddleware:
    """Logs unexpected errors and returns a JSON 500 response."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        response_started = False

        async def send_and_record(message: Message) -> None:
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, receive, send_and_record)
        except Exception:
            logger.exception(
                "Unhandled error on %s %s", scope["method"], quote(scope["path"])
            )
            if response_started:
                # Too late to send a different response.
                raise
            response = JSONResponse({"detail": "Internal server error"}, 500)
            await response(scope, receive, send)
