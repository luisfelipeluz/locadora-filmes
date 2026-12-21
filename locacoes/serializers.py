from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import Locacao
from .services import PRAZO_MAXIMO_DIAS, VALOR_MAXIMO, alugar_filme, calcular_valor_total


class LocacaoSerializer(serializers.ModelSerializer):
    cliente_nome = serializers.CharField(source='cliente.nome', read_only=True)
    filme_titulo = serializers.CharField(source='filme.titulo', read_only=True)

    class Meta:
        model = Locacao
        fields = [
            'id',
            'cliente',
            'cliente_nome',
            'filme',
            'filme_titulo',
            'data_locacao',
            'data_prevista_devolucao',
            'data_devolucao',
            'valor_total',
            'status',
        ]
        read_only_fields = [
            'id',
            'data_locacao',
            'data_devolucao',
            'valor_total',
            'status',
        ]

    def validate_data_prevista_devolucao(self, value):
        hoje = timezone.localdate()
        if value < hoje:
            raise serializers.ValidationError('A data prevista de devolução não pode ser anterior a hoje.')
        if value > hoje + timedelta(days=PRAZO_MAXIMO_DIAS):
            raise serializers.ValidationError(f'O prazo máximo de locação é de {PRAZO_MAXIMO_DIAS} dias.')
        return value

    def validate(self, attrs):
        total = calcular_valor_total(attrs['filme'], attrs['data_prevista_devolucao'])
        if total > VALOR_MAXIMO:
            raise serializers.ValidationError(
                {'data_prevista_devolucao': 'O valor total da locação excede o limite permitido.'}
            )
        return attrs

    def create(self, validated_data):
        return alugar_filme(
            cliente=validated_data['cliente'],
            filme_id=validated_data['filme'].pk,
            data_prevista_devolucao=validated_data['data_prevista_devolucao'],
        )
