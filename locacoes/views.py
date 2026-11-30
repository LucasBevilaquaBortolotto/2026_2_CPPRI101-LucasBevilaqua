from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.template.loader import render_to_string
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.contrib.messages.views import SuccessMessageMixin
from django.utils import timezone
from .models import Locacao, Multa, LocacaoFilme
from .forms import LocacaoModelForm, MultaModelForm, LocacaoFilmeModelForm


class LocacaoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Locacao
    template_name = 'locacoes.html'
    context_object_name = 'locacoes'
    paginate_by = 10
    permission_required = 'locacoes.view_locacao'

    def get_queryset(self):
        qs = super().get_queryset().select_related('cliente', 'funcionario')
        buscar = self.request.GET.get('buscar')
        status = self.request.GET.get('status')
        data_inicio = self.request.GET.get('data_inicio')
        data_fim = self.request.GET.get('data_fim')

        if buscar:
            qs = qs.filter(cliente__nome__icontains=buscar)
        if status:
            qs = qs.filter(status=status)
        if data_inicio:
            qs = qs.filter(data_locacao__gte=data_inicio)
        if data_fim:
            qs = qs.filter(data_locacao__lte=data_fim)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['buscar'] = self.request.GET.get('buscar', '')
        context['status'] = self.request.GET.get('status', '')
        context['data_inicio'] = self.request.GET.get('data_inicio', '')
        context['data_fim'] = self.request.GET.get('data_fim', '')
        return context


class LocacaoCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    model = Locacao
    form_class = LocacaoModelForm
    template_name = 'locacao_form.html'
    success_url = reverse_lazy('locacoes')
    success_message = 'Locação cadastrada com sucesso!'
    permission_required = 'locacoes.add_locacao'

    def form_valid(self, form):
        locacao = form.save(commit=False)
        locacao.valor = 0
        locacao.save()

        for i in range(1, 4):
            filme = form.cleaned_data.get(f'filme{i}')
            qtd = form.cleaned_data.get(f'qtd{i}') or 1
            if filme and qtd:
                LocacaoFilme.objects.create(
                    locacao=locacao,
                    filme=filme,
                    quantidade=qtd
                )
                filme.estoque = filme.estoque - qtd
                if filme.estoque <= 0:
                    filme.disponivel = False
                filme.save()
                locacao.valor = locacao.valor + (filme.valor * qtd)

        locacao.save()
        self.enviar_email_locacao(locacao)
        return redirect(self.success_url)

    def enviar_email_locacao(self, locacao):
        if not locacao.cliente.email:
            return

        assunto = f'Confirmação de Locação #{locacao.id}'
        mensagem = render_to_string('emails/locacao_email.txt', {'locacao': locacao})
        html = render_to_string('emails/locacao_email.html', {'locacao': locacao})

        send_mail(
            subject=assunto,
            message=mensagem,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[locacao.cliente.email],
            html_message=html,
            fail_silently=True
        )


class LocacaoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Locacao
    form_class = LocacaoModelForm
    template_name = 'locacao_form.html'
    success_url = reverse_lazy('locacoes')
    success_message = 'Locação atualizada com sucesso!'
    permission_required = 'locacoes.change_locacao'


class LocacaoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Locacao
    template_name = 'locacao_delete.html'
    success_url = reverse_lazy('locacoes')
    success_message = 'Locação excluída com sucesso!'
    permission_required = 'locacoes.delete_locacao'


class LocacaoDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Locacao
    template_name = 'locacao_detalhe.html'
    context_object_name = 'locacao'
    permission_required = 'locacoes.view_locacao'


class LocacaoDevolverView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Locacao
    fields = []
    template_name = 'locacao_devolver.html'
    success_url = reverse_lazy('locacoes')
    permission_required = 'locacoes.change_locacao'

    def form_valid(self, form):
        locacao = self.object
        if locacao.status != 'A':
            return self.form_invalid(form)

        hoje = timezone.now().date()
        locacao.real_data_devolucao = hoje
        locacao.status = 'F'

        # Calcula multa (2 dias de tolerância + R$ 5 por dia)
        if hoje > locacao.data_devolucao:
            dias = (hoje - locacao.data_devolucao).days
            dias_cobrados = dias - 2
            if dias_cobrados > 0:
                valor_multa = dias_cobrados * 5
                locacao.multa_aplicada = valor_multa
                Multa.objects.create(
                    locacao=locacao,
                    valor=valor_multa,
                    dias_atraso=dias,
                    status='P'
                )

        # Devolve o estoque de todos os filmes da locação
        for item in locacao.itens.all():
            filme = item.filme
            filme.estoque = filme.estoque + item.quantidade
            filme.disponivel = True
            filme.save()

        locacao.save()
        return super().form_valid(form)


# Multas
class MultaListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Multa
    template_name = 'multas.html'
    context_object_name = 'multas'
    paginate_by = 10
    permission_required = 'locacoes.view_multa'


class MultaCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    model = Multa
    form_class = MultaModelForm
    template_name = 'multa_form.html'
    success_url = reverse_lazy('multas')
    success_message = 'Multa cadastrada com sucesso!'
    permission_required = 'locacoes.add_multa'


class MultaUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Multa
    form_class = MultaModelForm
    template_name = 'multa_form.html'
    success_url = reverse_lazy('multas')
    success_message = 'Multa atualizada com sucesso!'
    permission_required = 'locacoes.change_multa'


class MultaDeleteView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Multa
    template_name = 'multa_delete.html'
    success_url = reverse_lazy('multas')
    success_message = 'Multa excluída com sucesso!'
    permission_required = 'locacoes.delete_multa'

class PagarMultaView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = 'locacoes.change_multa'

    def post(self, request, pk):
        multa = get_object_or_404(Multa, pk=pk)

        if multa.status == 'Q':
            messages.warning(request, 'Esta multa já está paga.')
            return redirect('multas')

        multa.status = 'Q'
        multa.data_pagamento = timezone.now().date()
        multa.save()

        messages.success(request, f'Multa #{multa.id} paga com sucesso! Valor R$ {multa.valor}')
        return redirect('multas')

class AdicionarFilmeLocacaoView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    model = LocacaoFilme
    form_class = LocacaoFilmeModelForm
    template_name = 'locacao_adicionar_filme.html'
    permission_required = 'locacoes.change_locacao'

    def form_valid(self, form):
        locacao = Locacao.objects.get(pk=self.kwargs['pk'])

        # Regra: máximo 3 filmes por locação
        if locacao.itens.count() >= 3:
            form.add_error(None, 'Não é permitido alugar mais de 3 filmes por locação.')
            return self.form_invalid(form)

        form.instance.locacao = locacao

        filme = form.instance.filme
        qtd = form.instance.quantidade

        # Atualiza estoque
        filme.estoque = filme.estoque - qtd
        if filme.estoque <= 0:
            filme.disponivel = False
        filme.save()

        # Atualiza valor total
        locacao.valor = locacao.valor + (filme.valor * qtd)
        locacao.save()

        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('locacao_detail', kwargs={'pk': self.kwargs['pk']})