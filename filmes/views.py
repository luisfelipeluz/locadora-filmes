from django.db.models import Count
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from locacoes.serializers import LocacaoSerializer
from .models import Filme, Genero
from .serializers import FilmeSerializer, GeneroSerializer

VALORES_VERDADEIROS = {'true', '1', 't', 'sim'}
VALORES_FALSOS = {'false', '0', 'f', 'nao', 'não'}


def interpretar_booleano(valor, campo):
    """Converte o texto de um parâmetro de URL (true/false/1/0) em booleano."""
    texto = valor.strip().lower()
    if texto in VALORES_VERDADEIROS:
        return True
    if texto in VALORES_FALSOS:
        return False
    raise ValidationError({campo: 'Informe true ou false.'})


class GeneroViewSet(viewsets.ModelViewSet):
    queryset = Genero.objects.all()
    serializer_class = GeneroSerializer


class FilmeViewSet(viewsets.ModelViewSet):
    queryset = Filme.objects.all()
    serializer_class = FilmeSerializer

    # Filtros
    def get_queryset(self):
        queryset = Filme.objects.select_related('genero')

        genero = self.request.query_params.get('genero')
        genero_id = self.request.query_params.get('genero_id')
        disponivel = self.request.query_params.get('disponivel')

        if genero:
            # aceita o id (?genero=1) e também o nome (?genero=Ação), como na Entrega 1
            if genero.isdigit():
                queryset = queryset.filter(genero_id=int(genero))
            else:
                queryset = queryset.filter(genero__nome__iexact=genero)

        if genero_id:
            if not genero_id.isdigit():
                raise ValidationError({'genero_id': 'Informe um número inteiro.'})
            queryset = queryset.filter(genero_id=int(genero_id))

        if disponivel:
            queryset = queryset.filter(
                disponivel=interpretar_booleano(disponivel, 'disponivel')
            )

        return queryset

    # Ação extra de "Alugar Filme": cria uma Locação (atalho para POST /api/locacoes/).
    # Corpo: {"cliente": id, "data_prevista_devolucao": "AAAA-MM-DD"}
    @action(detail=True, methods=['post'])
    def alugar(self, request, pk=None):
        filme = self.get_object()

        dados = request.data.copy()
        dados['filme'] = filme.pk

        serializer = LocacaoSerializer(data=dados)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_201_CREATED)


# rota auxiliar com os totais da locadora
@api_view(['GET'])
def resumo(request):
    total = Filme.objects.count()
    disponiveis = Filme.objects.filter(disponivel=True).count()

    # consulta agregada: quantos filmes cada gênero tem
    por_genero = Genero.objects.annotate(total_filmes=Count('filmes')).values('id', 'nome', 'total_filmes')

    return Response({
        'total': total,
        'disponiveis': disponiveis,
        'alugados': total - disponiveis,
        'por_genero': list(por_genero),
    })
