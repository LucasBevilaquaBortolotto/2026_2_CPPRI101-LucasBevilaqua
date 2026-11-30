from django.urls import path
from .views import (
    ClienteListView, ClienteCreateView, ClienteUpdateView, ClienteDeleteView,
    FuncionarioListView, FuncionarioCreateView, FuncionarioUpdateView, FuncionarioDeleteView
)

urlpatterns = [
    path('clientes/', ClienteListView.as_view(), name='clientes'),
    path('clientes/novo/', ClienteCreateView.as_view(), name='cliente_novo'),
    path('clientes/<int:pk>/editar/', ClienteUpdateView.as_view(), name='cliente_editar'),
    path('clientes/<int:pk>/excluir/', ClienteDeleteView.as_view(), name='cliente_excluir'),

    path('funcionarios/', FuncionarioListView.as_view(), name='funcionarios'),
    path('funcionarios/novo/', FuncionarioCreateView.as_view(), name='funcionario_novo'),
    path('funcionarios/<int:pk>/editar/', FuncionarioUpdateView.as_view(), name='funcionario_editar'),
    path('funcionarios/<int:pk>/excluir/', FuncionarioDeleteView.as_view(), name='funcionario_excluir'),
]