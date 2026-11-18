from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.core.cache import cache
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import EntradaEstoqueForm, ProdutoForm, VendaForm
from .models import ItemVenda, Produto, Venda


class OwnerLoginView(LoginView):
    """Login do proprietário com bloqueio temporário após tentativas repetidas."""
    template_name = "registration/login.html"
    max_attempts = 5
    lockout_seconds = 15 * 60

    def _lockout_key(self):
        ip = self.request.META.get("REMOTE_ADDR", "unknown")
        return f"mercadinho-login-lock:{ip}"

    def dispatch(self, request, *args, **kwargs):
        if request.method == "POST" and cache.get(self._lockout_key()) == "locked":
            form = self.get_form()
            form.add_error(None, "Muitas tentativas incorretas. Tente novamente em 15 minutos.")
            return self.render_to_response(self.get_context_data(form=form))
        return super().dispatch(request, *args, **kwargs)

    def form_invalid(self, form):
        key = self._lockout_key()
        attempts = cache.get(key, 0)
        if not isinstance(attempts, int):
            attempts = 0
        attempts += 1
        if attempts >= self.max_attempts:
            cache.set(key, "locked", timeout=self.lockout_seconds)
        else:
            cache.set(key, attempts, timeout=self.lockout_seconds)
        return super().form_invalid(form)

    def form_valid(self, form):
        cache.delete(self._lockout_key())
        return super().form_valid(form)


@login_required
def dashboard(request):
    hoje = timezone.localdate()
    context = {
        "active_page": "home",
        "total_produtos": Produto.objects.count(),
        "vendas_hoje": Venda.objects.filter(data_hora__date=hoje).count(),
        "estoque_baixo_count": Produto.objects.filter(quantidade_estoque__lte=F("estoque_minimo")).count(),
    }
    return render(request, "estoque/dashboard.html", context)


@login_required
def produtos(request):
    if request.method == "POST":
        form = ProdutoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Produto cadastrado com sucesso.")
            return redirect("produtos")
    else:
        form = ProdutoForm()
    return render(request, "estoque/produtos.html", {
        "active_page": "products",
        "form": form,
        "produtos": Produto.objects.all(),
    })


@login_required
def registrar_venda(request):
    if request.method == "POST":
        form = VendaForm(request.POST)
        if form.is_valid():
            produto_id = form.cleaned_data["produto"].pk
            quantidade = form.cleaned_data["quantidade"]
            try:
                with transaction.atomic():
                    produto = Produto.objects.select_for_update().get(pk=produto_id)
                    if quantidade > produto.quantidade_estoque:
                        form.add_error("quantidade", "A quantidade informada é maior que o estoque disponível.")
                    else:
                        estoque_anterior = produto.quantidade_estoque
                        venda = Venda.objects.create()
                        ItemVenda.objects.create(
                            venda=venda,
                            produto=produto,
                            quantidade=quantidade,
                            preco_unitario=produto.preco,
                        )
                        produto.quantidade_estoque -= quantidade
                        produto.save(update_fields=["quantidade_estoque"])
                        total = produto.preco * quantidade
                        request.session["ultima_venda"] = {
                            "produto": produto.nome,
                            "quantidade": quantidade,
                            "estoque_anterior": estoque_anterior,
                            "estoque_atual": produto.quantidade_estoque,
                            "total": str(total),
                        }
                if not form.errors:
                    messages.success(request, "Venda registrada e estoque atualizado com sucesso.")
                    return redirect("estoque")
            except Produto.DoesNotExist:
                form.add_error("produto", "O produto selecionado não está mais disponível.")
    else:
        form = VendaForm()

    produtos_data = list(Produto.objects.values("id", "nome", "preco", "quantidade_estoque"))
    return render(request, "estoque/venda.html", {
        "active_page": "sales",
        "form": form,
        "produtos_data": produtos_data,
        "tem_produtos": Produto.objects.exists(),
    })


@login_required
def estoque(request):
    produtos_lista = Produto.objects.all()
    context = {
        "active_page": "stock",
        "produtos": produtos_lista,
        "total_produtos": produtos_lista.count(),
        "estoque_baixo_count": produtos_lista.filter(quantidade_estoque__lte=F("estoque_minimo")).count(),
        "ultima_venda": request.session.pop("ultima_venda", None),
    }
    return render(request, "estoque/estoque.html", context)


@login_required
@require_POST
def adicionar_estoque(request, produto_id):
    form = EntradaEstoqueForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Informe uma quantidade inteira maior que zero.")
        return redirect("estoque")

    quantidade = form.cleaned_data["quantidade"]
    with transaction.atomic():
        produto = get_object_or_404(Produto.objects.select_for_update(), pk=produto_id)
        produto.quantidade_estoque = F("quantidade_estoque") + quantidade
        produto.save(update_fields=["quantidade_estoque"])
        produto.refresh_from_db(fields=["quantidade_estoque"])

    messages.success(request, f"Estoque de {produto.nome} atualizado para {produto.quantidade_estoque} unidades.")
    return redirect("estoque")
