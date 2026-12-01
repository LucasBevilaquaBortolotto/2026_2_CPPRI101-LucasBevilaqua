from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import ProtectedError
from django.shortcuts import redirect
from django.template.loader import render_to_string
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.contrib.messages.views import SuccessMessageMixin
from django.utils import timezone
from .models import Caixa, Transacao, CompraVendaFilme
from .forms import CaixaModelForm, TransacaoModelForm, CompraVendaFilmeModelForm
from locacoes.models import Locacao, Multa


class CaixaListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Caixa
    template_name = 'caixas.html'
    context_object_name = 'caixas'
    paginate_by = 10
    permission_required = 'caixa.view_caixa'


class CaixaCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    model = Caixa
    form_class = CaixaModelForm
    template_name = 'caixa_form.html'
    success_url = reverse_lazy('caixas')
    success_message = 'Caixa aberto com sucesso!'
    permission_required = 'caixa.add_caixa'


class CaixaUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Caixa
    form_class = CaixaModelForm
    template_name = 'caixa_form.html'
    success_url = reverse_lazy('caixas')
    success_message = 'Caixa atualizado com sucesso!'
    permission_required = 'caixa.change_caixa'


class CaixaDeleteView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Caixa
    template_name = 'caixa_delete.html'
    success_url = reverse_lazy('caixas')
    success_message = 'Caixa excluído com sucesso!'
    permission_required = 'caixa.delete_caixa'

    def post(self, request, *args, **kwargs):
        try:
            return super().post(request, *args, **kwargs)
        except ProtectedError:
            messages.error(request, 'Não é possível excluir este caixa porque ele possui compras/vendas ou transações vinculadas.')
            return redirect('caixas')


class CaixaDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Caixa
    template_name = 'caixa_detalhe.html'
    context_object_name = 'caixa'
    permission_required = 'caixa.view_caixa'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        caixa = self.object
        total_entradas = 0
        total_saidas = 0
        for t in caixa.transacoes.all():
            if t.tipo == 'E':
                total_entradas = total_entradas + t.valor
            else:
                total_saidas = total_saidas + t.valor
        context['total_entradas'] = total_entradas
        context['total_saidas'] = total_saidas
        context['saldo_atual'] = caixa.saldo_inicial + total_entradas - total_saidas
        context['transacoes'] = caixa.transacoes.all()
        return context


class CaixaFecharView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Caixa
    fields = []
    template_name = 'caixa_fechar.html'
    success_url = reverse_lazy('caixas')
    permission_required = 'caixa.change_caixa'

    def form_valid(self, form):
        caixa = self.object
        if caixa.data_fechar:
            return self.form_invalid(form)

        total_entradas = 0
        total_saidas = 0
        for t in caixa.transacoes.all():
            if t.tipo == 'E':
                total_entradas = total_entradas + t.valor
            else:
                total_saidas = total_saidas + t.valor

        caixa.data_fechar = timezone.now().date()
        caixa.saldo_final = caixa.saldo_inicial + total_entradas - total_saidas
        caixa.save()
        return super().form_valid(form)


# Transações
class TransacaoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Transacao
    template_name = 'transacoes.html'
    context_object_name = 'transacoes'
    paginate_by = 15
    permission_required = 'caixa.view_transacao'

    def get_queryset(self):
        qs = super().get_queryset().select_related('caixa')
        tipo = self.request.GET.get('tipo')
        data_inicio = self.request.GET.get('data_inicio')
        data_fim = self.request.GET.get('data_fim')
        buscar = self.request.GET.get('buscar')

        if tipo:
            qs = qs.filter(tipo=tipo)
        if data_inicio:
            qs = qs.filter(data__gte=data_inicio)
        if data_fim:
            qs = qs.filter(data__lte=data_fim)
        if buscar:
            qs = qs.filter(descricao__icontains=buscar)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Filtros
        context['tipo'] = self.request.GET.get('tipo', '')
        context['data_inicio'] = self.request.GET.get('data_inicio', '')
        context['data_fim'] = self.request.GET.get('data_fim', '')
        context['buscar'] = self.request.GET.get('buscar', '')

        # Total de locações
        total_locacoes = 0
        for loc in Locacao.objects.filter(registrado_caixa=False):
            total_locacoes = total_locacoes + loc.valor

        # Total de multas
        total_multas = 0
        for multa in Multa.objects.filter(status='Q', registrado_caixa=False):
            total_multas = total_multas + multa.valor

        context['total_locacoes'] = total_locacoes
        context['total_multas'] = total_multas
        context['total_geral'] = total_locacoes + total_multas

        # Caixa aberto
        context['caixa_aberto'] = Caixa.objects.filter(data_fechar__isnull=True).first()

        return context


class TransacaoCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    model = Transacao
    form_class = TransacaoModelForm
    template_name = 'transacao_form.html'
    success_url = reverse_lazy('transacoes')
    success_message = 'Transação criada com sucesso!'
    permission_required = 'caixa.add_transacao'

    VALOR_ALTO = 500

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.object.valor >= self.VALOR_ALTO:
            self.enviar_email_alto_valor(self.object)
        return response

    def enviar_email_alto_valor(self, transacao):
        assunto = f'Alerta: Transação de alto valor - R$ {transacao.valor}'
        mensagem = render_to_string('emails/transacao_alto_valor.txt', {'transacao': transacao})
        html = render_to_string('emails/transacao_alto_valor.html', {'transacao': transacao})

        send_mail(
            subject=assunto,
            message=mensagem,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.DEFAULT_FROM_EMAIL],
            html_message=html,
            fail_silently=True
        )

class TransacaoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Transacao
    form_class = TransacaoModelForm
    template_name = 'transacao_form.html'
    success_url = reverse_lazy('transacoes')
    success_message = 'Transação atualizada com sucesso!'
    permission_required = 'caixa.change_transacao'


class TransacaoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Transacao
    template_name = 'transacao_delete.html'
    success_url = reverse_lazy('transacoes')
    success_message = 'Transação excluída com sucesso!'
    permission_required = 'caixa.delete_transacao'


# Compra/Venda
class CompraVendaListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = CompraVendaFilme
    template_name = 'compras_vendas.html'
    context_object_name = 'compras_vendas'
    paginate_by = 10
    permission_required = 'caixa.view_compravendafilme'


class CompraVendaCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    model = CompraVendaFilme
    form_class = CompraVendaFilmeModelForm
    template_name = 'compra_venda_form.html'
    success_url = reverse_lazy('compras_vendas')
    success_message = 'Registro criado com sucesso!'
    permission_required = 'caixa.add_compravendafilme'

    def form_valid(self, form):
        obj = form.save(commit=False)

        # tipo da transação (Compra = Saída, Venda = Entrada)
        tipo_transacao = 'S' if obj.tipo == 'C' else 'E'
        valor_total = obj.valor * obj.quantidade

        # transação vinculada ao caixa
        transacao = Transacao.objects.create(
            caixa=obj.caixa,
            valor=valor_total,
            data=obj.data,
            descricao=f'{obj.get_tipo_display()} de {obj.quantidade}x {obj.filme.titulo}',
            tipo=tipo_transacao
        )

        obj.save()

        # Atualiza estoque
        filme = obj.filme
        if obj.tipo == 'C':
            filme.estoque = filme.estoque + obj.quantidade
        else:
            filme.estoque = filme.estoque - obj.quantidade

        if filme.estoque <= 0:
            filme.disponivel = False
        else:
            filme.disponivel = True
        filme.save()

        return super().form_valid(form)


class CompraVendaUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CompraVendaFilme
    form_class = CompraVendaFilmeModelForm
    template_name = 'compra_venda_form.html'
    success_url = reverse_lazy('compras_vendas')
    success_message = 'Registro atualizado com sucesso!'
    permission_required = 'caixa.change_compravendafilme'


class CompraVendaDeleteView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    model = CompraVendaFilme
    template_name = 'compra_venda_delete.html'
    success_url = reverse_lazy('compras_vendas')
    success_message = 'Registro excluído com sucesso!'
    permission_required = 'caixa.delete_compravendafilme'

class RegistrarCaixaView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = 'caixa.add_transacao'

    def post(self, request):
        caixa_aberto = Caixa.objects.filter(data_fechar__isnull=True).first()

        if not caixa_aberto:
            messages.error(request, 'Não existe caixa aberto.')
            return redirect('transacoes')

        # Soma locações
        total_locacoes = 0
        locacoes = Locacao.objects.filter(registrado_caixa=False)
        for loc in locacoes:
            total_locacoes = total_locacoes + loc.valor

        # Soma multas pagas
        total_multas = 0
        multas = Multa.objects.filter(status='Q', registrado_caixa=False)
        for multa in multas:
            total_multas = total_multas + multa.valor

        total_geral = total_locacoes + total_multas

        if total_geral <= 0:
            messages.warning(request, 'Não há valores para registrar.')
            return redirect('transacoes')

        # Cria a transação de entrada
        Transacao.objects.create(
            caixa=caixa_aberto,
            valor=total_geral,
            data=timezone.now().date(),
            descricao=f'Recebimento de Locações (R$ {total_locacoes}) + Multas (R$ {total_multas})',
            tipo='E'
        )

        # Marca locações como registradas
        locacoes.update(registrado_caixa=True)

        # Marca multas como pagas
        multas.update(registrado_caixa=True)

        messages.success(request, f'Transação criada com sucesso! Valor: R$ {total_geral}')
        return redirect('transacoes')