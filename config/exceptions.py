from django.db.models import ProtectedError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Retorna 409 (em vez de erro 500) ao excluir um registro que está em uso."""
    if isinstance(exc, ProtectedError):
        vinculados = sorted({str(obj._meta.verbose_name) for obj in exc.protected_objects})
        return Response(
            {'erro': 'Não é possível excluir: o registro está vinculado a ' + ', '.join(vinculados) + '.'},
            status=status.HTTP_409_CONFLICT,
        )
    return exception_handler(exc, context)
