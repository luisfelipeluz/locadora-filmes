from django.db import models
from django.utils import timezone


class Locacao(models.Model):
    class Status(models.TextChoices):
        ABERTA = 'aberta', 'Aberta'
        DEVOLVIDA = 'devolvida', 'Devolvida'
        ATRASADA = 'atrasada', 'Atrasada'

    cliente = models.ForeignKey('clientes.Cliente', on_delete=models.PROTECT, related_name='locacoes')
    filme = models.ForeignKey('filmes.Filme', on_delete=models.PROTECT, related_name='locacoes')
    data_locacao = models.DateTimeField(auto_now_add=True)
    data_prevista_devolucao = models.DateField()
    data_devolucao = models.DateField(null=True, blank=True)
    valor_total = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ABERTA)

    class Meta:
        ordering = ["-data_locacao", "-id"]
        verbose_name = "Locação"
        verbose_name_plural = "Locações"

    @classmethod
    def marcar_atrasadas(cls):
        """Passa para "atrasada" as locações abertas cuja data prevista já passou."""
        return cls.objects.filter(
            status=cls.Status.ABERTA,
            data_prevista_devolucao__lt=timezone.localdate(),
        ).update(status=cls.Status.ATRASADA)

    def __str__(self):
        return f"{self.filme.titulo} -> {self.cliente.nome} ({self.status})"
