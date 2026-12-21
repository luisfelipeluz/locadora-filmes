from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator


class Genero(models.Model):
    nome = models.CharField(max_length=50, unique=True)
    descricao = models.TextField()
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Gênero"
        verbose_name_plural = "Gêneros"

    def __str__(self):
        return self.nome


class Filme(models.Model):

    CLASSIFICACOES = [
        ('livre', 'Livre'),
        ('12', '12'),
        ('14', '14'),
        ('16', '16'),
        ('18', '18'),
    ]

    titulo = models.CharField(max_length=200)
    diretor = models.CharField(max_length=200)
    # PROTECT: não deixa apagar um gênero que ainda tem filmes
    genero = models.ForeignKey(Genero, on_delete=models.PROTECT, related_name="filmes")
    duracao_min = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    classificacao = models.CharField(max_length=5, choices=CLASSIFICACOES)
    disponivel = models.BooleanField(default=True)
    valor_diaria = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    data_cadastro = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "Filme"
        verbose_name_plural = "Filmes"

    def __str__(self):
        return f"{self.titulo} - {self.genero} - {self.diretor}"
