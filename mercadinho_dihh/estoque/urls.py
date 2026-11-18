from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("produtos/", views.produtos, name="produtos"),
    path("vendas/nova/", views.registrar_venda, name="registrar_venda"),
    path("estoque/", views.estoque, name="estoque"),
    path("estoque/<int:produto_id>/entrada/", views.adicionar_estoque, name="adicionar_estoque"),
]
