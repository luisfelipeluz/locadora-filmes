from django.contrib import admin
from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nome', 'cpf', 'telefone', 'email', 'data_cadastro')
    list_filter = ('data_cadastro',)
    search_fields = ('nome', 'cpf', 'email')
