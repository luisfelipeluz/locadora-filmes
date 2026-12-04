from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Filme
from .serializers import FilmeSerializer


class FilmeViewSet(viewsets.ModelViewSet):
    queryset = Filme.objects.all()
    serializer_class = FilmeSerializer

    # Filtros
    def get_queryset(self):
        queryset = Filme.objects.all()

        genero = self.request.query_params.get('genero')
        disponivel = self.request.query_params.get('disponivel')

        if genero:
            queryset = queryset.filter(genero=genero)

        if disponivel:
            queryset = queryset.filter(disponivel=disponivel.lower() == 'true')

        return queryset

    # Ação extra de "Alugar Filme"
    @action(detail=True, methods=['post'])
    def alugar(self, request, pk=None):
        filme = self.get_object()

        if not filme.disponivel:
            return Response(
                {'erro': 'Filme já está alugado.'},
                status=status.HTTP_409_CONFLICT
            )

        filme.disponivel = False
        filme.save()

        return Response(
            {'mensagem': 'Filme alugado com sucesso.'},
            status=status.HTTP_200_OK
        )


# rota auxiliar com os totais da locadora
@api_view(['GET'])
def resumo(request):
    total = Filme.objects.count()
    disponiveis = Filme.objects.filter(disponivel=True).count()

    return Response({
        'total': total,
        'disponiveis': disponiveis,
        'alugados': total - disponiveis,
    })
