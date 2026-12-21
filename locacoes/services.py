from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import APIException

from filmes.models import Filme
from .models import Locacao

# O campo valor_total aceita até 999999.99 (Decimal(8,2))
VALOR_MAXIMO = Decimal('999999.99')
PRAZO_MAXIMO_DIAS = 365


class FilmeIndisponivel(APIException):
    status_code = 409
    default_detail = {'erro': 'Filme já está alugado.'}
    default_code = 'filme_indisponivel'


class LocacaoJaDevolvida(APIException):
    status_code = 409
    default_detail = {'erro': 'Esta locação já foi devolvida.'}
    default_code = 'locacao_ja_devolvida'


def calcular_dias(data_prevista_devolucao):
    """Quantidade de diárias cobradas: de hoje até a data prevista (mínimo de 1)."""
    return max(1, (data_prevista_devolucao - timezone.localdate()).days)


def calcular_valor_total(filme, data_prevista_devolucao):
    return filme.valor_diaria * calcular_dias(data_prevista_devolucao)


@transaction.atomic
def alugar_filme(cliente, filme_id, data_prevista_devolucao):
    """Cria a locação e marca o filme como indisponível (tudo ou nada)."""
    # select_for_update trava a linha do filme: dois pedidos simultâneos não alugam o mesmo filme.
    filme = Filme.objects.select_for_update().get(pk=filme_id)

    if not filme.disponivel:
        raise FilmeIndisponivel()

    filme.disponivel = False
    filme.save(update_fields=['disponivel'])

    return Locacao.objects.create(
        cliente=cliente,
        filme=filme,
        data_prevista_devolucao=data_prevista_devolucao,
        valor_total=calcular_valor_total(filme, data_prevista_devolucao),
        status=Locacao.Status.ABERTA,
    )


@transaction.atomic
def devolver_locacao(locacao_id):
    """Registra a devolução e libera o filme para novas locações."""
    locacao = Locacao.objects.select_for_update().select_related('filme', 'cliente').get(pk=locacao_id)

    if locacao.status == Locacao.Status.DEVOLVIDA:
        raise LocacaoJaDevolvida()

    locacao.data_devolucao = timezone.localdate()
    locacao.status = Locacao.Status.DEVOLVIDA
    locacao.save(update_fields=['data_devolucao', 'status'])

    locacao.filme.disponivel = True
    locacao.filme.save(update_fields=['disponivel'])

    return locacao
