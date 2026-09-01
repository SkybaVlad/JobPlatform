from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler
from django.core.exceptions import ValidationError

def handle_django_validation_exception(func):
    def wrapper(*args, **kwargs):

        exception = args[0]
        response = None

        if isinstance(exception, ValidationError):
            response = Response(
                status=status.HTTP_400_BAD_REQUEST,
            )

            if hasattr(exception, "error_dict"):
                response.data = exception.error_dict

            elif hasattr(exception, "error_list"):
                data = {
                    'detail': exception.error_list
                }
                response.data = data

            else:
                data = {exception.code: exception.message}
                response.data = data

        if response is None:
            response = func(*args, **kwargs)

        return response

    return wrapper

@handle_django_validation_exception
def custom_exception_handler(exc, context):
    return exception_handler(exc, context)
