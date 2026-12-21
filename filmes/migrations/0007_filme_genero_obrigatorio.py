import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Passo 3/3: remove o texto antigo e torna a chave estrangeira obrigatória."""

    dependencies = [
        ("filmes", "0006_migrar_generos"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="filme",
            name="genero",
        ),
        migrations.RenameField(
            model_name="filme",
            old_name="genero_fk",
            new_name="genero",
        ),
        migrations.AlterField(
            model_name="filme",
            name="genero",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="filmes",
                to="filmes.genero",
            ),
        ),
    ]
