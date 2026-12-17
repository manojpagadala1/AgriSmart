"""Custom DRF exception handler that prevents leaking internal errors or secrets."""
import logging
from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        return response

    logger.exception("Unhandled server exception in %s", context.get("view"))
    detail = (
        str(exc)
        if settings.DEBUG
        else "An internal server error occurred. Please try again later."
    )
    return Response(
        {"detail": detail, "error": "internal_server_error"},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
