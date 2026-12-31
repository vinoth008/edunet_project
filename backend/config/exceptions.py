from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Wrap DRF errors in a consistent industry-grade envelope."""
    response = exception_handler(exc, context)
    request = context.get("request")
    request_id = getattr(request, "request_id", None)

    if response is None:
        return Response(
            {
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": "An unexpected server error occurred.",
                    "details": None,
                    "request_id": request_id,
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    code = getattr(exc, "default_code", "API_ERROR")
    if isinstance(code, str):
        code = code.upper()

    message = "Request failed validation or authorization."
    if isinstance(response.data, dict) and "detail" in response.data:
        message = str(response.data["detail"])
    elif isinstance(response.data, list) and response.data:
        message = str(response.data[0])

    response.data = {
        "error": {
            "code": code,
            "message": message,
            "details": response.data,
            "request_id": request_id,
        }
    }
    return response
