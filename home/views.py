from django.views.generic import TemplateView
from django.db.models import Sum, Count, Q
from decimal import Decimal
from django.utils import timezone
from pessoas.models import Cliente, Funcionario
from filmes.models import Filme
from locacoes.models import Locacao, Multa
from caixa.models import Caixa, Transacao


class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Pessoas
        context['total_clientes'] = Cliente.objects.count()
        context['clientes_ativos'] = Cliente.objects.filter(ativo=True).count()
        context['total_funcionarios'] = Funcionario.objects.count()

        # Filmes
        context['total_filmes'] = Filme.objects.count()
        context['filmes_disponiveis'] = Filme.objects.filter(disponivel=True).count()
        context['estoque_total'] = 0
        for filme in Filme.objects.all():
            context['estoque_total'] = context['estoque_total'] + filme.estoque

        # Locações
        context['locacoes_abertas'] = Locacao.objects.filter(status='A').count()
        context['locacoes_finalizadas'] = Locacao.objects.filter(status='F').count()
        context['locacoes_atrasadas'] = 0
        for loc in Locacao.objects.filter(status='A'):
            if loc.data_devolucao < timezone.now().date():
                context['locacoes_atrasadas'] = context['locacoes_atrasadas'] + 1

        # Multas
        context['multas_pendentes'] = Multa.objects.filter(status='P').count()
        context['valor_multas_pendentes'] = 0
        for multa in Multa.objects.filter(status='P'):
            context['valor_multas_pendentes'] = context['valor_multas_pendentes'] + multa.valor

        # Caixa aberto
        caixa_aberto = Caixa.objects.filter(data_fechar__isnull=True).first()
        context['caixa_aberto'] = caixa_aberto

        if caixa_aberto:
            total_entradas = 0
            total_saidas = 0
            for t in caixa_aberto.transacoes.all():
                if t.tipo == 'E':
                    total_entradas = total_entradas + t.valor
                else:
                    total_saidas = total_saidas + t.valor
            context['saldo_caixa_atual'] = caixa_aberto.saldo_inicial + total_entradas - total_saidas
        else:
            context['saldo_caixa_atual'] = 0

        # Últimas locações
        context['ultimas_locacoes'] = Locacao.objects.select_related('cliente').order_by('-data_locacao')[:5]

        # Filmes com estoque baixo
        context['filmes_estoque_baixo'] = Filme.objects.filter(estoque__lte=2)

        return context