from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.views import exception_handler


class ResourceConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = 'The requested operation conflicts with related resources.'
    default_code = 'conflict'


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    details = response.data
    if isinstance(details, dict) and len(details) == 1 and 'detail' in details:
        details = details['detail']

    response_detail = (
        response.data.get('detail')
        if isinstance(response.data, dict)
        else response.data
    )
    code = (
        'validation_error'
        if isinstance(exc, ValidationError)
        else getattr(exc, 'default_code', None)
        or getattr(response_detail, 'code', 'error')
    )
    response.data = {
        'error': {
            'code': code,
            'details': details,
        },
    }
    return response
