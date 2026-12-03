from rest_framework import serializers
from .models import Filme


class FilmeSerializer(serializers.ModelSerializer):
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
        ]
        read_only_fields = ['id']
  