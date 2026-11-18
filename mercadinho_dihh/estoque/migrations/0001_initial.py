# Generated for the Mercadinho DIHH MVP.
import decimal
from django.db import migrations, models
import django.core.validators
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Produto",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=120, verbose_name="Nome do produto")),
                ("preco", models.DecimalField(decimal_places=2, max_digits=10, validators=[django.core.validators.MinValueValidator(decimal.Decimal("0.00"))], verbose_name="Preço")),
                ("quantidade_estoque", models.PositiveIntegerField(default=0, verbose_name="Quantidade em estoque")),
                ("estoque_minimo", models.PositiveIntegerField(default=0, verbose_name="Estoque mínimo")),
            ],
            options={"verbose_name": "Produto", "verbose_name_plural": "Produtos", "ordering": ["nome"]},
        ),
        migrations.CreateModel(
            name="Venda",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("data_hora", models.DateTimeField(auto_now_add=True, verbose_name="Data e hora")),
            ],
            options={"verbose_name": "Venda", "verbose_name_plural": "Vendas", "ordering": ["-data_hora"]},
        ),
        migrations.CreateModel(
            name="ItemVenda",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantidade", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name="Quantidade")),
                ("preco_unitario", models.DecimalField(decimal_places=2, max_digits=10, validators=[django.core.validators.MinValueValidator(decimal.Decimal("0.00"))], verbose_name="Preço unitário no momento da venda")),
                ("produto", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="itens_venda", to="estoque.produto")),
                ("venda", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="itens", to="estoque.venda")),
            ],
            options={"verbose_name": "Item da venda", "verbose_name_plural": "Itens da venda"},
        ),
        migrations.AddConstraint(
            model_name="itemvenda",
            constraint=models.CheckConstraint(condition=models.Q(("quantidade__gt", 0)), name="item_venda_quantidade_positiva"),
        ),
    ]
