from django.urls import path
from .views import FilmeListView, FilmeCreateView, FilmeUpdateView, FilmeDeleteView

urlpatterns = [
    path('filmes', FilmeListView.as_view(), name='filmes'),
    path('filmes/novo/', FilmeCreateView.as_view(), name='filme_novo'),
    path('<int:pk>/editar/', FilmeUpdateView.as_view(), name='filme_editar'),
    path('<int:pk>/excluir/', FilmeDeleteView.as_view(), name='filme_excluir'),
]