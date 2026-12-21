from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Locacao
from .serializers import LocacaoSerializer
from .services import devolver_locacao


class LocacaoViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Locações: criar, listar, consultar, devolver e excluir (somente as já devolvidas).

    Não há PUT/PATCH: alterar cliente ou filme de uma locação quebraria a
    disponibilidade dos filmes. Para encerrar uma locação use POST /locacoes/{id}/devolver/.
    """

    queryset = Locacao.objects.all()
    serializer_class = LocacaoSerializer

    def initial(self, request, *args, **kwargs):
        # Mantém o status "atrasada" em dia: locações abertas com a data prevista vencida.
        Locacao.marcar_atrasadas()
        super().initial(request, *args, **kwargs)

    # Filtros
    def get_queryset(self):
        queryset = Locacao.objects.select_related('cliente', 'filme')

        cliente = self.request.query_params.get('cliente')
        filme = self.request.query_params.get('filme')
        status_locacao = self.request.query_params.get('status')

        if cliente:
            if not cliente.isdigit():
                raise ValidationError({'cliente': 'Informe um número inteiro.'})
            queryset = queryset.filter(cliente_id=int(cliente))

        if filme:
            if not filme.isdigit():
                raise ValidationError({'filme': 'Informe um número inteiro.'})
            queryset = queryset.filter(filme_id=int(filme))

        if status_locacao:
            if status_locacao not in Locacao.Status.values:
                raise ValidationError({'status': 'Use "aberta", "devolvida" ou "atrasada".'})
            queryset = queryset.filter(status=status_locacao)

        return queryset

    # Ação extra de "Devolver Filme"
    @action(detail=True, methods=['post'])
    def devolver(self, request, pk=None):
        locacao = self.get_object()
        locacao = devolver_locacao(locacao.pk)
        return Response(self.get_serializer(locacao).data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        locacao = self.get_object()
        if locacao.status != Locacao.Status.DEVOLVIDA:
            return Response(
                {'erro': 'Não é possível excluir uma locação em andamento. Devolva o filme antes.'},
                status=status.HTTP_409_CONFLICT,
            )
        return super().destroy(request, *args, **kwargs)
