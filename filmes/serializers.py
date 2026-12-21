from rest_framework import serializers
from .models import Filme, Genero


class GeneroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genero
        fields = ['id', 'nome', 'descricao', 'ativo', 'criado_em']
        read_only_fields = ['id', 'criado_em']


class FilmeSerializer(serializers.ModelSerializer):
    # campos declarados para usar as validações abaixo
    duracao_min = serializers.IntegerField()
    valor_diaria = serializers.DecimalField(max_digits=6, decimal_places=2)
    # mostra o nome do gênero junto do id, para não precisar de outra requisição
    genero_nome = serializers.CharField(source='genero.nome', read_only=True)

    class Meta:
        model = Filme
        fields = [
            'id',
            'titulo',
            'diretor',
            'genero',
            'genero_nome',
            'duracao_min',
            'classificacao',
            'disponivel',
            'valor_diaria',
            'data_cadastro',
        ]
        read_only_fields = ['id', 'genero_nome', 'data_cadastro']

    def validate_duracao_min(self, value):
        if value <= 0:
            raise serializers.ValidationError('A duração deve ser maior que zero.')
        return value

    def validate_valor_diaria(self, value):
        if value <= 0:
            raise serializers.ValidationError('O valor da diária deve ser maior que zero.')
        return value

    def validate_genero(self, genero):
        # não deixa escolher um gênero inativo (filmes antigos mantêm o que já têm)
        mudou = self.instance is None or self.instance.genero_id != genero.pk
        if not genero.ativo and mudou:
            raise serializers.ValidationError('Este gênero está inativo.')
        return genero
