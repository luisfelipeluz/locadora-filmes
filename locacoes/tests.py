from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from clientes.models import Cliente
from filmes.models import Filme, Genero
from .models import Locacao


def em(dias):
    """Data daqui a N dias, em texto AAAA-MM-DD (formato da API)."""
    return (timezone.localdate() + timedelta(days=dias)).isoformat()


class LocacaoBaseTestCase(APITestCase):
    def setUp(self):
        genero = Genero.objects.create(nome='Ficção Científica')
        self.filme = Filme.objects.create(
            titulo='Interestelar', diretor='Christopher Nolan', genero=genero, duracao_min=169,
            classificacao='12', disponivel=True, valor_diaria=Decimal('10.00'),
        )
        self.outro_filme = Filme.objects.create(
            titulo='Avatar', diretor='James Cameron', genero=genero, duracao_min=162,
            classificacao='12', disponivel=True, valor_diaria=Decimal('12.50'),
        )
        self.cliente = Cliente.objects.create(nome='Maria Silva', cpf='12345678901', telefone='98999990000', email='maria@email.com')
        self.outro_cliente = Cliente.objects.create(nome='João Souza', cpf='98765432100', telefone='98988880000', email='joao@email.com')

    def alugar(self, filme=None, cliente=None, prevista=None, **extra):
        dados = {
            'cliente': (cliente or self.cliente).pk,
            'filme': (filme or self.filme).pk,
            'data_prevista_devolucao': prevista or em(1),
        }
        dados.update(extra)
        return self.client.post('/api/locacoes/', dados, format='json')

    def atrasar(self, locacao_id, dias=2):
        """Simula o tempo passando: move a data prevista para o passado."""
        Locacao.objects.filter(pk=locacao_id).update(
            data_prevista_devolucao=timezone.localdate() - timedelta(days=dias)
        )


class CriarLocacaoTests(LocacaoBaseTestCase):
    def test_criar_locacao(self):
        resposta = self.alugar(prevista=em(3))
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data['status'], 'aberta')
        self.assertEqual(resposta.data['cliente_nome'], 'Maria Silva')
        self.assertEqual(resposta.data['filme_titulo'], 'Interestelar')
        self.assertIsNone(resposta.data['data_devolucao'])
        self.assertIn('data_locacao', resposta.data)

    def test_valor_total_e_calculado_pelos_dias_ate_a_data_prevista(self):
        resposta = self.alugar(filme=self.outro_filme, prevista=em(4))
        self.assertEqual(Decimal(resposta.data['valor_total']), Decimal('50.00'))

    def test_devolucao_prevista_para_hoje_cobra_uma_diaria(self):
        resposta = self.alugar(prevista=em(0))
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Decimal(resposta.data['valor_total']), Decimal('10.00'))

    def test_filme_fica_indisponivel_apos_alugar(self):
        self.alugar()
        self.filme.refresh_from_db()
        self.assertFalse(self.filme.disponivel)

    def test_nao_aluga_filme_indisponivel(self):
        self.alugar()
        resposta = self.alugar(cliente=self.outro_cliente)
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(Locacao.objects.count(), 1)

    def test_nao_aluga_filme_marcado_como_indisponivel(self):
        Filme.objects.filter(pk=self.filme.pk).update(disponivel=False)
        resposta = self.alugar()
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(Locacao.objects.count(), 0)

    def test_data_prevista_nao_pode_estar_no_passado(self):
        resposta = self.alugar(prevista=em(-1))
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('data_prevista_devolucao', resposta.data)
        self.filme.refresh_from_db()
        self.assertTrue(self.filme.disponivel)

    def test_prazo_maximo_de_365_dias(self):
        resposta = self.alugar(prevista=em(366))
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('data_prevista_devolucao', resposta.data)

    def test_valor_total_acima_do_limite_do_banco_e_recusado(self):
        Filme.objects.filter(pk=self.filme.pk).update(valor_diaria=Decimal('9999.99'))
        resposta = self.alugar(prevista=em(365))
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Locacao.objects.count(), 0)

    def test_data_em_formato_invalido(self):
        resposta = self.alugar(prevista='amanha')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('data_prevista_devolucao', resposta.data)

    def test_cliente_inexistente(self):
        resposta = self.client.post(
            '/api/locacoes/',
            {'cliente': 9999, 'filme': self.filme.pk, 'data_prevista_devolucao': em(1)},
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('cliente', resposta.data)

    def test_filme_inexistente(self):
        resposta = self.client.post(
            '/api/locacoes/',
            {'cliente': self.cliente.pk, 'filme': 9999, 'data_prevista_devolucao': em(1)},
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('filme', resposta.data)

    def test_campos_obrigatorios(self):
        resposta = self.client.post('/api/locacoes/', {}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        for campo in ('cliente', 'filme', 'data_prevista_devolucao'):
            self.assertIn(campo, resposta.data)

    def test_campos_calculados_enviados_pelo_cliente_sao_ignorados(self):
        resposta = self.alugar(valor_total='0.01', status='devolvida', data_devolucao=em(0))
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Decimal(resposta.data['valor_total']), Decimal('10.00'))
        self.assertEqual(resposta.data['status'], 'aberta')
        self.assertIsNone(resposta.data['data_devolucao'])

    def test_o_valor_cobrado_nao_muda_se_o_preco_do_filme_mudar(self):
        resposta = self.alugar(prevista=em(2))
        Filme.objects.filter(pk=self.filme.pk).update(valor_diaria=Decimal('99.00'))
        consulta = self.client.get(f"/api/locacoes/{resposta.data['id']}/")
        self.assertEqual(Decimal(consulta.data['valor_total']), Decimal('20.00'))


class DevolverLocacaoTests(LocacaoBaseTestCase):
    def setUp(self):
        super().setUp()
        self.locacao_id = self.alugar().data['id']

    def test_devolver_locacao(self):
        resposta = self.client.post(f'/api/locacoes/{self.locacao_id}/devolver/')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data['status'], 'devolvida')
        self.assertEqual(resposta.data['data_devolucao'], timezone.localdate().isoformat())

    def test_filme_volta_a_ficar_disponivel(self):
        self.client.post(f'/api/locacoes/{self.locacao_id}/devolver/')
        self.filme.refresh_from_db()
        self.assertTrue(self.filme.disponivel)

    def test_filme_pode_ser_alugado_de_novo_apos_devolucao(self):
        self.client.post(f'/api/locacoes/{self.locacao_id}/devolver/')
        resposta = self.alugar(cliente=self.outro_cliente)
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)

    def test_devolver_locacao_atrasada(self):
        self.atrasar(self.locacao_id)
        resposta = self.client.post(f'/api/locacoes/{self.locacao_id}/devolver/')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data['status'], 'devolvida')
        self.filme.refresh_from_db()
        self.assertTrue(self.filme.disponivel)

    def test_nao_devolve_duas_vezes(self):
        self.client.post(f'/api/locacoes/{self.locacao_id}/devolver/')
        resposta = self.client.post(f'/api/locacoes/{self.locacao_id}/devolver/')
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)

    def test_devolver_locacao_inexistente(self):
        resposta = self.client.post('/api/locacoes/9999/devolver/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)


class StatusAtrasadaTests(LocacaoBaseTestCase):
    def test_locacao_aberta_com_data_vencida_vira_atrasada(self):
        locacao_id = self.alugar().data['id']
        self.atrasar(locacao_id)
        resposta = self.client.get(f'/api/locacoes/{locacao_id}/')
        self.assertEqual(resposta.data['status'], 'atrasada')

    def test_locacao_dentro_do_prazo_continua_aberta(self):
        locacao_id = self.alugar(prevista=em(5)).data['id']
        resposta = self.client.get(f'/api/locacoes/{locacao_id}/')
        self.assertEqual(resposta.data['status'], 'aberta')

    def test_locacao_devolvida_nunca_vira_atrasada(self):
        locacao_id = self.alugar().data['id']
        self.client.post(f'/api/locacoes/{locacao_id}/devolver/')
        self.atrasar(locacao_id)
        resposta = self.client.get(f'/api/locacoes/{locacao_id}/')
        self.assertEqual(resposta.data['status'], 'devolvida')

    def test_locacao_atrasada_continua_bloqueando_o_filme(self):
        locacao_id = self.alugar().data['id']
        self.atrasar(locacao_id)
        resposta = self.alugar(cliente=self.outro_cliente)
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)


class ConsultaELocacaoTests(LocacaoBaseTestCase):
    def setUp(self):
        super().setUp()
        self.aberta = self.alugar(filme=self.filme, cliente=self.cliente, prevista=em(5)).data['id']
        self.devolvida = self.alugar(filme=self.outro_filme, cliente=self.outro_cliente).data['id']
        self.client.post(f'/api/locacoes/{self.devolvida}/devolver/')

    def ids(self, url):
        resposta = self.client.get(url)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        return {item['id'] for item in resposta.data}

    def test_listar_locacoes(self):
        self.assertEqual(self.ids('/api/locacoes/'), {self.aberta, self.devolvida})

    def test_consultar_locacao_por_id(self):
        resposta = self.client.get(f'/api/locacoes/{self.aberta}/')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data['id'], self.aberta)

    def test_consultar_locacao_inexistente(self):
        resposta = self.client.get('/api/locacoes/9999/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_filtrar_por_status(self):
        self.assertEqual(self.ids('/api/locacoes/?status=aberta'), {self.aberta})
        self.assertEqual(self.ids('/api/locacoes/?status=devolvida'), {self.devolvida})
        self.assertEqual(self.ids('/api/locacoes/?status=atrasada'), set())

    def test_filtrar_atrasadas(self):
        self.atrasar(self.aberta)
        self.assertEqual(self.ids('/api/locacoes/?status=atrasada'), {self.aberta})
        self.assertEqual(self.ids('/api/locacoes/?status=aberta'), set())

    def test_filtrar_por_cliente(self):
        self.assertEqual(self.ids(f'/api/locacoes/?cliente={self.outro_cliente.pk}'), {self.devolvida})

    def test_filtrar_por_filme(self):
        self.assertEqual(self.ids(f'/api/locacoes/?filme={self.filme.pk}'), {self.aberta})

    def test_filtros_invalidos(self):
        for url in ('/api/locacoes/?status=x', '/api/locacoes/?cliente=abc', '/api/locacoes/?filme=abc'):
            self.assertEqual(self.client.get(url).status_code, status.HTTP_400_BAD_REQUEST, url)

    def test_locacao_nao_pode_ser_editada(self):
        self.assertEqual(
            self.client.patch(f'/api/locacoes/{self.aberta}/', {'status': 'devolvida'}, format='json').status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
        self.assertEqual(
            self.client.put(f'/api/locacoes/{self.aberta}/', {}, format='json').status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_nao_exclui_locacao_em_andamento(self):
        resposta = self.client.delete(f'/api/locacoes/{self.aberta}/')
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertTrue(Locacao.objects.filter(pk=self.aberta).exists())

    def test_nao_exclui_locacao_atrasada(self):
        self.atrasar(self.aberta)
        resposta = self.client.delete(f'/api/locacoes/{self.aberta}/')
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)

    def test_exclui_locacao_devolvida(self):
        resposta = self.client.delete(f'/api/locacoes/{self.devolvida}/')
        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Locacao.objects.filter(pk=self.devolvida).exists())

    def test_nao_exclui_cliente_com_locacoes(self):
        resposta = self.client.delete(f'/api/clientes/{self.cliente.pk}/')
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertTrue(Cliente.objects.filter(pk=self.cliente.pk).exists())

    def test_nao_exclui_filme_com_locacoes(self):
        resposta = self.client.delete(f'/api/filmes/{self.filme.pk}/')
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertTrue(Filme.objects.filter(pk=self.filme.pk).exists())


class AlugarPeloFilmeTests(LocacaoBaseTestCase):
    """Atalho da Entrega 1: POST /api/filmes/{id}/alugar/ (agora cria uma locação)."""

    def test_alugar_filme_com_sucesso(self):
        resposta = self.client.post(
            f'/api/filmes/{self.filme.pk}/alugar/',
            {'cliente': self.cliente.pk, 'data_prevista_devolucao': em(2)},
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Locacao.objects.count(), 1)
        self.filme.refresh_from_db()
        self.assertFalse(self.filme.disponivel)

    def test_alugar_exige_cliente_e_data_prevista(self):
        resposta = self.client.post(f'/api/filmes/{self.filme.pk}/alugar/', {}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('cliente', resposta.data)
        self.assertIn('data_prevista_devolucao', resposta.data)

    def test_alugar_filme_indisponivel(self):
        corpo = {'cliente': self.cliente.pk, 'data_prevista_devolucao': em(1)}
        self.client.post(f'/api/filmes/{self.filme.pk}/alugar/', corpo, format='json')
        resposta = self.client.post(
            f'/api/filmes/{self.filme.pk}/alugar/',
            {**corpo, 'cliente': self.outro_cliente.pk},
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(Locacao.objects.count(), 1)

    def test_alugar_filme_inexistente(self):
        resposta = self.client.post(
            '/api/filmes/9999/alugar/',
            {'cliente': self.cliente.pk, 'data_prevista_devolucao': em(1)},
            format='json',
        )
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)
