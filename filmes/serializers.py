from rest_framework import serializers
from .models import Filme


class FilmeSerializer(serializers.ModelSerializer):
    # campos declarados para usar as validações abaixo
    duracao_min = serializers.IntegerField()
    valor_diaria = serializers.DecimalField(max_digits=6, decimal_places=2)

    class Meta:
        model = Filme
        fields = [
            'id',
            'titulo',
            'diretor',
            'genero',
            'duracao_min',
            'classificacao',
            'disponivel',
            'valor_diaria',
            'data_cadastro',
        ]
        read_only_fields = ['id', 'data_cadastro']

    def validate_duracao_min(self, value):
        if value <= 0:
            raise serializers.ValidationError('A duração deve ser maior que zero.')
        return value

    def validate_valor_diaria(self, value):
        if value <= 0:
            raise serializers.ValidationError('O valor da diária deve ser maior que zero.')
        return value
