from decimal import Decimal

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Filme, Genero


def criar_filme(genero, **extra):
    dados = {
        'titulo': 'Interestelar',
        'diretor': 'Christopher Nolan',
        'genero': genero,
        'duracao_min': 169,
        'classificacao': '12',
        'disponivel': True,
        'valor_diaria': Decimal('10.00'),
    }
    dados.update(extra)
    return Filme.objects.create(**dados)


class GeneroAPITests(APITestCase):
    def setUp(self):
        self.ficcao = Genero.objects.create(nome='Ficção Científica', descricao='Ciência e futuro')

    def test_listar_generos(self):
        resposta = self.client.get('/api/generos/')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta.data), 1)

    def test_criar_genero(self):
        resposta = self.client.post('/api/generos/', {'nome': 'Drama', 'descricao': 'Filmes dramáticos'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data['nome'], 'Drama')

    def test_criar_genero_preenche_ativo_e_criado_em(self):
        resposta = self.client.post('/api/generos/', {'nome': 'Drama', 'descricao': 'Dramas'}, format='json')
        self.assertTrue(resposta.data['ativo'])
        self.assertIn('criado_em', resposta.data)

    def test_criar_genero_inativo(self):
        resposta = self.client.post('/api/generos/', {'nome': 'Drama', 'descricao': 'Dramas', 'ativo': False}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertFalse(resposta.data['ativo'])

    def test_descricao_do_genero_e_obrigatoria(self):
        resposta = self.client.post('/api/generos/', {'nome': 'Drama'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('descricao', resposta.data)

    def test_nome_do_genero_aceita_no_maximo_50_caracteres(self):
        resposta = self.client.post('/api/generos/', {'nome': 'x' * 51, 'descricao': 'd'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nome', resposta.data)

    def test_nome_do_genero_nao_pode_repetir_mesmo_com_caixa_diferente(self):
        resposta = self.client.post('/api/generos/', {'nome': 'ficção científica', 'descricao': 'd'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nome', resposta.data)

    def test_nome_do_genero_nao_pode_ser_vazio(self):
        resposta = self.client.post('/api/generos/', {'nome': '', 'descricao': 'd'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_atualizar_genero(self):
        resposta = self.client.patch(f'/api/generos/{self.ficcao.pk}/', {'descricao': 'Futuro e ciência'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data['descricao'], 'Futuro e ciência')

    def test_consultar_genero_inexistente(self):
        resposta = self.client.get('/api/generos/9999/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_excluir_genero_sem_filmes(self):
        resposta = self.client.delete(f'/api/generos/{self.ficcao.pk}/')
        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)

    def test_nao_exclui_genero_que_possui_filmes(self):
        criar_filme(self.ficcao)
        resposta = self.client.delete(f'/api/generos/{self.ficcao.pk}/')
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertTrue(Genero.objects.filter(pk=self.ficcao.pk).exists())


class FilmeAPITests(APITestCase):
    def setUp(self):
        self.ficcao = Genero.objects.create(nome='Ficção Científica')
        self.acao = Genero.objects.create(nome='Ação')
        self.filme = criar_filme(self.ficcao)
        self.dados = {
            'titulo': 'Avatar',
            'diretor': 'James Cameron',
            'genero': self.ficcao.pk,
            'duracao_min': 162,
            'classificacao': '12',
            'disponivel': True,
            'valor_diaria': '12.00',
        }

    # ---------- CRUD ----------
    def test_listar_filmes(self):
        resposta = self.client.get('/api/filmes/')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta.data), 1)

    def test_consultar_filme_por_id(self):
        resposta = self.client.get(f'/api/filmes/{self.filme.pk}/')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data['titulo'], 'Interestelar')
        self.assertEqual(resposta.data['genero'], self.ficcao.pk)
        self.assertEqual(resposta.data['genero_nome'], 'Ficção Científica')

    def test_consultar_filme_inexistente(self):
        resposta = self.client.get('/api/filmes/9999/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_criar_filme(self):
        resposta = self.client.post('/api/filmes/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data['genero_nome'], 'Ficção Científica')
        self.assertEqual(Filme.objects.count(), 2)

    def test_atualizar_filme_com_put(self):
        self.dados['valor_diaria'] = '15.00'
        resposta = self.client.put(f'/api/filmes/{self.filme.pk}/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.filme.refresh_from_db()
        self.assertEqual(self.filme.valor_diaria, Decimal('15.00'))

    def test_atualizar_filme_com_patch(self):
        resposta = self.client.patch(f'/api/filmes/{self.filme.pk}/', {'disponivel': False}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.filme.refresh_from_db()
        self.assertFalse(self.filme.disponivel)

    def test_atualizar_filme_inexistente(self):
        resposta = self.client.put('/api/filmes/9999/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_excluir_filme(self):
        resposta = self.client.delete(f'/api/filmes/{self.filme.pk}/')
        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Filme.objects.filter(pk=self.filme.pk).exists())

    def test_excluir_filme_inexistente(self):
        resposta = self.client.delete('/api/filmes/9999/')
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    # ---------- validações ----------
    def test_duracao_deve_ser_positiva(self):
        for valor in (0, -10):
            self.dados['duracao_min'] = valor
            resposta = self.client.post('/api/filmes/', self.dados, format='json')
            self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST, valor)
            self.assertIn('duracao_min', resposta.data)

    def test_valor_da_diaria_deve_ser_positivo(self):
        for valor in ('0', '0.00', '-5.00'):
            self.dados['valor_diaria'] = valor
            resposta = self.client.post('/api/filmes/', self.dados, format='json')
            self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST, valor)
            self.assertIn('valor_diaria', resposta.data)

    def test_nao_permite_filme_em_genero_inativo(self):
        inativo = Genero.objects.create(nome='Inativo', ativo=False)
        self.dados['genero'] = inativo.pk
        resposta = self.client.post('/api/filmes/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('genero', resposta.data)

    def test_filme_existente_pode_manter_genero_que_ficou_inativo(self):
        Genero.objects.filter(pk=self.ficcao.pk).update(ativo=False)
        resposta = self.client.patch(f'/api/filmes/{self.filme.pk}/', {'valor_diaria': '11.00'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

    def test_genero_inexistente(self):
        self.dados['genero'] = 9999
        resposta = self.client.post('/api/filmes/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('genero', resposta.data)

    def test_genero_e_obrigatorio(self):
        del self.dados['genero']
        resposta = self.client.post('/api/filmes/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('genero', resposta.data)

    def test_classificacao_invalida(self):
        self.dados['classificacao'] = '99'
        resposta = self.client.post('/api/filmes/', self.dados, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('classificacao', resposta.data)

    def test_campos_obrigatorios(self):
        resposta = self.client.post('/api/filmes/', {}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        for campo in ('titulo', 'diretor', 'genero', 'duracao_min', 'classificacao', 'valor_diaria'):
            self.assertIn(campo, resposta.data)

    def test_metodo_nao_permitido_na_listagem(self):
        resposta = self.client.put('/api/filmes/', {}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    # ---------- filtros ----------
    def test_filtrar_por_nome_do_genero(self):
        criar_filme(self.acao, titulo='Matrix')
        resposta = self.client.get('/api/filmes/?genero=Ação')
        self.assertEqual([f['titulo'] for f in resposta.data], ['Matrix'])

    def test_filtro_por_nome_do_genero_ignora_maiusculas(self):
        resposta = self.client.get('/api/filmes/?genero=ficção científica')
        self.assertEqual(len(resposta.data), 1)

    def test_filtrar_por_id_do_genero(self):
        criar_filme(self.acao, titulo='Matrix')
        resposta = self.client.get(f'/api/filmes/?genero_id={self.acao.pk}')
        self.assertEqual([f['titulo'] for f in resposta.data], ['Matrix'])

    def test_filtro_genero_id_invalido(self):
        resposta = self.client.get('/api/filmes/?genero_id=abc')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filtrar_por_disponibilidade(self):
        criar_filme(self.acao, titulo='Matrix', disponivel=False)
        for valor in ('true', 'True', '1'):
            resposta = self.client.get(f'/api/filmes/?disponivel={valor}')
            self.assertEqual([f['titulo'] for f in resposta.data], ['Interestelar'], valor)
        for valor in ('false', 'False', '0'):
            resposta = self.client.get(f'/api/filmes/?disponivel={valor}')
            self.assertEqual([f['titulo'] for f in resposta.data], ['Matrix'], valor)

    def test_filtro_disponivel_invalido(self):
        resposta = self.client.get('/api/filmes/?disponivel=talvez')
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filtros_combinados(self):
        criar_filme(self.ficcao, titulo='Avatar', disponivel=False)
        resposta = self.client.get('/api/filmes/?genero=Ficção Científica&disponivel=false')
        self.assertEqual([f['titulo'] for f in resposta.data], ['Avatar'])


class MigracaoGeneroTests(TransactionTestCase):
    """Garante que os filmes cadastrados com gênero em texto (Entrega 1) não se perdem."""

    migrar_de = [('filmes', '0004_alter_filme_options_filme_data_cadastro_and_more')]
    migrar_para = [('filmes', '0007_filme_genero_obrigatorio')]

    def tearDown(self):
        # devolve o banco para o estado mais recente para não afetar outros testes
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())

    def test_texto_do_genero_vira_registro_de_genero(self):
        executor = MigrationExecutor(connection)
        executor.migrate(self.migrar_de)
        FilmeAntigo = executor.loader.project_state(self.migrar_de).apps.get_model('filmes', 'Filme')

        def novo(titulo, genero):
            return FilmeAntigo.objects.create(
                titulo=titulo, diretor='X', genero=genero, duracao_min=100,
                classificacao='12', disponivel=True, valor_diaria=Decimal('5.00'),
            ).pk

        id_a = novo('A', 'Ação')
        id_b = novo('B', ' ação ')
        id_c = novo('C', 'Drama')
        id_d = novo('D', '')

        executor = MigrationExecutor(connection)
        executor.migrate(self.migrar_para)
        apps = executor.loader.project_state(self.migrar_para).apps
        Filme = apps.get_model('filmes', 'Filme')
        Genero = apps.get_model('filmes', 'Genero')

        self.assertEqual(Filme.objects.count(), 4)
        self.assertEqual(Filme.objects.get(pk=id_a).genero_id, Filme.objects.get(pk=id_b).genero_id)
        self.assertEqual(Filme.objects.get(pk=id_c).genero.nome, 'Drama')
        self.assertEqual(Filme.objects.get(pk=id_d).genero.nome, 'Sem gênero')
        self.assertEqual(Genero.objects.count(), 3)
        self.assertTrue(all(g.ativo for g in Genero.objects.all()))

    def test_nome_de_genero_muito_longo_e_cortado_em_50_caracteres(self):
        executor = MigrationExecutor(connection)
        executor.migrate(self.migrar_de)
        FilmeAntigo = executor.loader.project_state(self.migrar_de).apps.get_model('filmes', 'Filme')
        FilmeAntigo.objects.create(
            titulo='Z', diretor='X', genero='G' * 80, duracao_min=100,
            classificacao='12', disponivel=True, valor_diaria=Decimal('5.00'),
        )

        executor = MigrationExecutor(connection)
        executor.migrate(self.migrar_para)
        Genero = executor.loader.project_state(self.migrar_para).apps.get_model('filmes', 'Genero')
        self.assertEqual(Genero.objects.get().nome, 'G' * 50)
