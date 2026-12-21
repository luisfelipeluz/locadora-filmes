from django.contrib import admin
from .models import Filme, Genero


@admin.register(Genero)
class GeneroAdmin(admin.ModelAdmin):
    list_display = ('nome', 'ativo', 'criado_em')
    list_filter = ('ativo',)
    search_fields = ('nome',)


@admin.register(Filme)
class FilmeAdmin(admin.ModelAdmin):
    list_display = (
        'titulo',
        'diretor',
        'genero',
        'duracao_min',
        'classificacao',
        'disponivel',
        'valor_diaria',
    )

    list_filter = (
        'genero',
        'classificacao',
        'disponivel',
    )

    search_fields = (
        'titulo',
        'diretor',
        'genero__nome',
    )
