import logging
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("careerscope")


def custom_exception_handler(exc, context):
    """Return consistent JSON error payloads across all API endpoints."""
    response = exception_handler(exc, context)
    if response is not None:
        detail = response.data
        if isinstance(detail, dict) and "detail" in detail:
            message = str(detail["detail"])
        elif isinstance(detail, list) and detail:
            message = str(detail[0])
        else:
            message = "Request validation or permission error."
        response.data = {
            "error": True,
            "status_code": response.status_code,
            "message": message,
            "details": detail,
        }
        return response

    logger.exception("Unhandled exception in API view: %s", exc)
    return Response(
        {
            "error": True,
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "message": "An unexpected server error occurred.",
            "details": {},
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
