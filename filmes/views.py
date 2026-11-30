from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.messages.views import SuccessMessageMixin
from .models import Filme
from .forms import FilmeModelForm


class FilmeListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Filme
    template_name = 'filmes.html'
    context_object_name = 'filmes'
    paginate_by = 10
    permission_required = 'filmes.view_filme'

    def get_queryset(self):
        qs = super().get_queryset()
        buscar = self.request.GET.get('buscar')
        if buscar:
            qs = qs.filter(titulo__icontains=buscar)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['buscar'] = self.request.GET.get('buscar', '')
        return context


class FilmeCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    model = Filme
    form_class = FilmeModelForm
    template_name = 'filme_form.html'
    success_url = reverse_lazy('filmes')
    success_message = 'Filme cadastrado com sucesso!'
    permission_required = 'filmes.add_filme'

    def form_valid(self, form):
        filme = form.save(commit=False)
        # Atualiza disponibilidade com base no estoque
        if filme.estoque <= 0:
            filme.disponivel = False
        else:
            filme.disponivel = True
        filme.save()
        return super().form_valid(form)


class FilmeUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Filme
    form_class = FilmeModelForm
    template_name = 'filme_form.html'
    success_url = reverse_lazy('filmes')
    success_message = 'Filme atualizado com sucesso!'
    permission_required = 'filmes.change_filme'

    def form_valid(self, form):
        filme = form.save(commit=False)
        if filme.estoque <= 0:
            filme.disponivel = False
        else:
            filme.disponivel = True
        filme.save()
        return super().form_valid(form)


class FilmeDeleteView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Filme
    template_name = 'filme_delete.html'
    success_url = reverse_lazy('filmes')
    success_message = 'Filme excluído com sucesso!'
    permission_required = 'filmes.delete_filme'

    def post(self, request, *args, **kwargs):
        try:
            return super().post(request, *args, **kwargs)
        except ProtectedError:
            messages.error(request, 'Não é possível excluir este Filme porque ele possui locações vinculadas.')
            return redirect('filmes')