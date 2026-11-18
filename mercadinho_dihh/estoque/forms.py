from django import forms
from django.core.validators import MinValueValidator
from .models import Produto


class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = ["nome", "preco", "quantidade_estoque", "estoque_minimo"]
        widgets = {
            "nome": forms.TextInput(attrs={"class": "form-control", "maxlength": 120, "autocomplete": "off"}),
            "preco": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01"}),
            "quantidade_estoque": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "1"}),
            "estoque_minimo": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "1"}),
        }


class VendaForm(forms.Form):
    produto = forms.ModelChoiceField(
        label="Produto",
        queryset=Produto.objects.none(),
        empty_label="Selecione um produto",
        widget=forms.Select(attrs={"class": "form-select", "id": "id_produto"}),
    )
    quantidade = forms.IntegerField(
        label="Quantidade vendida",
        min_value=1,
        widget=forms.NumberInput(attrs={"class": "form-control", "min": "1", "step": "1", "id": "id_quantidade"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["produto"].queryset = Produto.objects.all()


class EntradaEstoqueForm(forms.Form):
    quantidade = forms.IntegerField(
        min_value=1,
        label="Quantidade a adicionar",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": "1", "step": "1", "aria-label": "Quantidade a adicionar"}),
    )
