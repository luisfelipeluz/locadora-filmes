from django.contrib import admin
from .models import Locacao


@admin.register(Locacao)
class LocacaoAdmin(admin.ModelAdmin):
    """Somente consulta: criar/devolver locações é feito pela API (regras de disponibilidade)."""

    list_display = (
        'id',
        'cliente',
        'filme',
        'valor_total',
        'status',
        'data_locacao',
        'data_prevista_devolucao',
        'data_devolucao',
    )
    list_filter = ('status',)
    search_fields = ('cliente__nome', 'filme__titulo')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
