from django.contrib import admin
from .models import Filme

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
    )
