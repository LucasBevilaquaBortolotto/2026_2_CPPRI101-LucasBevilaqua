from django.urls import path
from .views import (
    LocacaoListView, LocacaoCreateView, LocacaoUpdateView, LocacaoDeleteView, LocacaoDetailView, LocacaoDevolverView,
    MultaListView, MultaCreateView, MultaUpdateView, MultaDeleteView, PagarMultaView, AdicionarFilmeLocacaoView
)

urlpatterns = [
    path('locacoes', LocacaoListView.as_view(), name='locacoes'),
    path('locacoes/nova/', LocacaoCreateView.as_view(), name='locacao_nova'),
    path('locacoes/<int:pk>/', LocacaoDetailView.as_view(), name='locacao_detalhe'),
    path('locacoes/<int:pk>/editar/', LocacaoUpdateView.as_view(), name='locacao_editar'),
    path('locacoes/<int:pk>/excluir/', LocacaoDeleteView.as_view(), name='locacao_excluir'),
    path('locacoes/<int:pk>/devolver/', LocacaoDevolverView.as_view(), name='locacao_devolver'),
    path('locacoes/<int:pk>/adicionar-filme/', AdicionarFilmeLocacaoView.as_view(), name='locacao_adicionar_filme'),

    path('multas/', MultaListView.as_view(), name='multas'),
    path('multas/nova/', MultaCreateView.as_view(), name='multa_nova'),
    path('multas/<int:pk>/editar/', MultaUpdateView.as_view(), name='multa_editar'),
    path('multas/<int:pk>/excluir/', MultaDeleteView.as_view(), name='multa_excluir'),
    path('multas/<int:pk>/pagar/', PagarMultaView.as_view(), name='multa_pagar'),
]

