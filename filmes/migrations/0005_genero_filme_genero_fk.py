import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Passo 1/3: cria a tabela Genero e uma coluna temporária (genero_fk) em Filme."""

    dependencies = [
        ("filmes", "0004_alter_filme_options_filme_data_cadastro_and_more"),
    ]

    operations = [
        migrations.CreateModel(
            name="Genero",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=50, unique=True)),
                ("descricao", models.TextField()),
                ("ativo", models.BooleanField(default=True)),
                ("criado_em", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "verbose_name": "Gênero",
                "verbose_name_plural": "Gêneros",
                "ordering": ["nome"],
            },
        ),
        migrations.AddField(
            model_name="filme",
            name="genero_fk",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="+",
                to="filmes.genero",
            ),
        ),
    ]
