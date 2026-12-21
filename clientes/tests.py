from rest_framework import status
from rest_framework.test import APITestCase

from .models import Cliente


class ClienteAPITests(APITestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(
            nome='Maria Silva', cpf='12345678901', telefone='98999990000', email='maria@email.com'
        )
        self.dados = {
            'nome': 'João Souza',
            'cpf': '98765432100',
            'telefone': '98988880000',
            'email': 'joao@email.com',
        }

    def test_listar_clientes(self):
        resposta = self.client.get('/api/clientes/')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta.data), 1)

    def test_consultar_cliente_por_id(self):
        resposta = self.client.get(f'/api/clientes/{self.cliente.pk}/')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data['cpf'], '12345678901')

    def test_consultar_cliente_inexistente(self):
        resposta = self.client.get('/api/clientes/9999/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_criar_cliente(self):
        resposta = self.client.post('/api/clientes/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Cliente.objects.count(), 2)

    def test_cpf_nao_pode_repetir(self):
        self.dados['cpf'] = '12345678901'
        resposta = self.client.post('/api/clientes/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('cpf', resposta.data)

    def test_cpf_deve_ter_11_digitos_numericos(self):
        for cpf in ('123', '1234567890a', '123.456.789-01', '123456789012'):
            self.dados['cpf'] = cpf
            resposta = self.client.post('/api/clientes/', self.dados, format='json')
            self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST, cpf)
            self.assertIn('cpf', resposta.data)

    def test_email_invalido(self):
        self.dados['email'] = 'isto-nao-e-email'
        resposta = self.client.post('/api/clientes/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', resposta.data)

    def test_nome_aceita_no_maximo_120_caracteres(self):
        self.dados['nome'] = 'n' * 121
        resposta = self.client.post('/api/clientes/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nome', resposta.data)

    def test_telefone_aceita_no_maximo_15_caracteres(self):
        self.dados['telefone'] = '9' * 16
        resposta = self.client.post('/api/clientes/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('telefone', resposta.data)

    def test_campos_obrigatorios(self):
        resposta = self.client.post('/api/clientes/', {}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        for campo in ('nome', 'cpf', 'telefone', 'email'):
            self.assertIn(campo, resposta.data)

    def test_atualizar_cliente_com_put(self):
        resposta = self.client.put(f'/api/clientes/{self.cliente.pk}/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.nome, 'João Souza')

    def test_atualizar_cliente_com_patch(self):
        resposta = self.client.patch(f'/api/clientes/{self.cliente.pk}/', {'telefone': '98977770000'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.telefone, '98977770000')

    def test_atualizar_cliente_mantendo_o_proprio_cpf(self):
        resposta = self.client.patch(f'/api/clientes/{self.cliente.pk}/', {'cpf': '12345678901'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

    def test_excluir_cliente(self):
        resposta = self.client.delete(f'/api/clientes/{self.cliente.pk}/')
        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Cliente.objects.count(), 0)

    def test_excluir_cliente_inexistente(self):
        resposta = self.client.delete('/api/clientes/9999/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)
