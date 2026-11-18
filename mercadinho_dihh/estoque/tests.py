from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import ItemVenda, Produto, Venda

User = get_user_model()


class EstoqueFluxoTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(username="proprietario", password="SenhaForte123!abc")
        self.client.force_login(self.user)
        self.produto = Produto.objects.create(
            nome="Café 500 g",
            preco=Decimal("16.90"),
            quantidade_estoque=8,
            estoque_minimo=5,
        )

    def test_pagina_inicial_exige_login(self):
        self.client.logout()
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_login_temporariamente_bloqueado_apos_cinco_erros(self):
        self.client.logout()
        for _ in range(5):
            self.client.post(reverse("login"), {"username": "proprietario", "password": "senha-incorreta"})
        response = self.client.post(reverse("login"), {"username": "proprietario", "password": "senha-incorreta"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tente novamente em 15 minutos")

    def test_cadastro_de_produto(self):
        response = self.client.post(reverse("produtos"), {
            "nome": "Arroz 5 kg",
            "preco": "28.50",
            "quantidade_estoque": "10",
            "estoque_minimo": "5",
        })
        self.assertRedirects(response, reverse("produtos"))
        self.assertTrue(Produto.objects.filter(nome="Arroz 5 kg").exists())

    def test_venda_atualiza_estoque_e_registra_item(self):
        response = self.client.post(reverse("registrar_venda"), {
            "produto": str(self.produto.pk),
            "quantidade": "2",
        })
        self.assertRedirects(response, reverse("estoque"))
        self.produto.refresh_from_db()
        self.assertEqual(self.produto.quantidade_estoque, 6)
        self.assertEqual(Venda.objects.count(), 1)
        item = ItemVenda.objects.get()
        self.assertEqual(item.quantidade, 2)
        self.assertEqual(item.preco_unitario, Decimal("16.90"))

    def test_venda_acima_do_estoque_e_rejeitada(self):
        response = self.client.post(reverse("registrar_venda"), {
            "produto": str(self.produto.pk),
            "quantidade": "9",
        })
        self.assertEqual(response.status_code, 200)
        self.produto.refresh_from_db()
        self.assertEqual(self.produto.quantidade_estoque, 8)
        self.assertEqual(Venda.objects.count(), 0)
        self.assertContains(response, "maior que o estoque disponível")

    def test_entrada_de_mercadoria_soma_ao_estoque(self):
        response = self.client.post(reverse("adicionar_estoque", args=[self.produto.pk]), {
            "quantidade": "10",
        })
        self.assertRedirects(response, reverse("estoque"))
        self.produto.refresh_from_db()
        self.assertEqual(self.produto.quantidade_estoque, 18)

    def test_consulta_de_estoque_identifica_produto_baixo(self):
        self.produto.quantidade_estoque = 5
        self.produto.save(update_fields=["quantidade_estoque"])
        response = self.client.get(reverse("estoque"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Estoque baixo")
        self.assertContains(response, "Café 500 g")
