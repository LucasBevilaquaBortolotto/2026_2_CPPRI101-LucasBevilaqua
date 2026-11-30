from django.urls import path
from .views import (
    CaixaListView, CaixaCreateView, CaixaUpdateView, CaixaDeleteView, CaixaDetailView, CaixaFecharView,
    TransacaoListView, TransacaoCreateView, TransacaoUpdateView, TransacaoDeleteView,
    CompraVendaListView, CompraVendaCreateView, CompraVendaUpdateView, CompraVendaDeleteView, RegistrarCaixaView
)

urlpatterns = [
    path('caixas/', CaixaListView.as_view(), name='caixas'),
    path('caixas/novo/', CaixaCreateView.as_view(), name='caixa_novo'),
    path('caixas/<int:pk>/', CaixaDetailView.as_view(), name='caixa_detalhe'),
    path('caixas/<int:pk>/editar/', CaixaUpdateView.as_view(), name='caixa_editar'),
    path('caixas/<int:pk>/excluir/', CaixaDeleteView.as_view(), name='caixa_excluir'),
    path('caixas/<int:pk>/fechar/', CaixaFecharView.as_view(), name='caixa_fechar'),

    path('transacoes/', TransacaoListView.as_view(), name='transacoes'),
    path('transacoes/nova/', TransacaoCreateView.as_view(), name='transacao_nova'),
    path('transacoes/<int:pk>/editar/', TransacaoUpdateView.as_view(), name='transacao_editar'),
    path('transacoes/<int:pk>/excluir/', TransacaoDeleteView.as_view(), name='transacao_excluir'),
    path('transacoes/registrar-caixa/', RegistrarCaixaView.as_view(), name='gerar_transacao_locacoes_multas'),

    path('compras-vendas/', CompraVendaListView.as_view(), name='compras_vendas'),
    path('compras-vendas/nova/', CompraVendaCreateView.as_view(), name='compra_venda_nova'),
    path('compras-vendas/<int:pk>/editar/', CompraVendaUpdateView.as_view(), name='compra_venda_editar'),
    path('compras-vendas/<int:pk>/excluir/', CompraVendaDeleteView.as_view(), name='compra_venda_excluir'),

]