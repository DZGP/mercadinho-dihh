from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models


class Produto(models.Model):
    nome = models.CharField("Nome do produto", max_length=120)
    preco = models.DecimalField(
        "Preço", max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    quantidade_estoque = models.PositiveIntegerField("Quantidade em estoque", default=0)
    estoque_minimo = models.PositiveIntegerField("Estoque mínimo", default=0)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"

    def __str__(self):
        return self.nome

    @property
    def estoque_baixo(self):
        return self.quantidade_estoque <= self.estoque_minimo


class Venda(models.Model):
    data_hora = models.DateTimeField("Data e hora", auto_now_add=True)

    class Meta:
        ordering = ["-data_hora"]
        verbose_name = "Venda"
        verbose_name_plural = "Vendas"

    def __str__(self):
        return f"Venda #{self.pk}"

    @property
    def total(self):
        return sum((item.subtotal for item in self.itens.all()), Decimal("0.00"))


class ItemVenda(models.Model):
    venda = models.ForeignKey(Venda, on_delete=models.CASCADE, related_name="itens")
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name="itens_venda")
    quantidade = models.PositiveIntegerField("Quantidade", validators=[MinValueValidator(1)])
    preco_unitario = models.DecimalField(
        "Preço unitário no momento da venda", max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    class Meta:
        verbose_name = "Item da venda"
        verbose_name_plural = "Itens da venda"
        constraints = [
            models.CheckConstraint(condition=models.Q(quantidade__gt=0), name="item_venda_quantidade_positiva"),
        ]

    def __str__(self):
        return f"{self.produto.nome} - {self.quantidade} un."

    @property
    def subtotal(self):
        return self.preco_unitario * self.quantidade
