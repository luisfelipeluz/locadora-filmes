from django.db import migrations

GENERO_PADRAO = "Sem gênero"


def texto_para_genero(apps, schema_editor):
    """Cria um Genero para cada texto distinto de Filme.genero e liga os filmes a ele."""
    Filme = apps.get_model("filmes", "Filme")
    Genero = apps.get_model("filmes", "Genero")

    for filme in Filme.objects.all():
        # Genero.nome aceita 50 caracteres (o texto antigo aceitava 100)
        nome = ((filme.genero or "").strip() or GENERO_PADRAO)[:50]
        genero = Genero.objects.filter(nome__iexact=nome).first()
        if genero is None:
            genero = Genero.objects.create(nome=nome, descricao="Criado na migração dos filmes da Entrega 1")
        filme.genero_fk = genero
        filme.save(update_fields=["genero_fk"])


def genero_para_texto(apps, schema_editor):
    """Operação inversa: copia o nome do Genero de volta para o campo de texto."""
    Filme = apps.get_model("filmes", "Filme")

    for filme in Filme.objects.select_related("genero_fk"):
        filme.genero = filme.genero_fk.nome if filme.genero_fk else ""
        filme.save(update_fields=["genero"])


class Migration(migrations.Migration):
    """Passo 2/3: migração de dados (texto -> Genero)."""

    dependencies = [
        ("filmes", "0005_genero_filme_genero_fk"),
    ]

    operations = [
        migrations.RunPython(texto_para_genero, genero_para_texto),
    ]
