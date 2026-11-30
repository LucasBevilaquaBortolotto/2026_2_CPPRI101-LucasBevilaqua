from django.db import models
from filmes.models import Filme


class Caixa(models.Model):
    data_abrir = models.DateField(verbose_name='Data de Abertura')
    data_fechar = models.DateField(null=True, blank=True, verbose_name='Data de Fechamento')
    saldo_inicial = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Saldo Inicial')
    saldo_final = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Saldo Final')

    class Meta:
        verbose_name = 'Caixa'
        verbose_name_plural = 'Caixas'
        ordering = ['-data_abrir']

    def __str__(self):
        if self.data_fechar:
            return f'Caixa #{self.id} - Fechado'
        return f'Caixa #{self.id} - Aberto'

    def esta_aberto(self):
        return self.data_fechar is None


class Transacao(models.Model):
    TIPO_CHOICES = [
        ('E', 'Entrada'),
        ('S', 'Saída'),
    ]

    caixa = models.ForeignKey(Caixa, on_delete=models.CASCADE, related_name='transacoes', verbose_name='Caixa')
    valor = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Valor')
    data = models.DateField(verbose_name='Data')
    descricao = models.CharField(max_length=200, verbose_name='Descrição')
    tipo = models.CharField(max_length=1, choices=TIPO_CHOICES, verbose_name='Tipo')

    class Meta:
        verbose_name = 'Transação'
        verbose_name_plural = 'Transações'
        ordering = ['-data']

    def __str__(self):
        return f'{self.get_tipo_display()} - R$ {self.valor}'


class CompraVendaFilme(models.Model):
    TIPO_CHOICES = [
        ('C', 'Compra'),
        ('V', 'Venda'),
    ]

    caixa = models.ForeignKey(Caixa, on_delete=models.PROTECT, verbose_name='Caixa')
    filme = models.ForeignKey(Filme, on_delete=models.PROTECT, verbose_name='Filme')
    tipo = models.CharField(max_length=1, choices=TIPO_CHOICES, verbose_name='Tipo')
    quantidade = models.PositiveIntegerField(verbose_name='Quantidade')
    valor = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Valor Unitário')
    data = models.DateField(verbose_name='Data')
    fornecedor = models.CharField(max_length=100, blank=True, null=True, verbose_name='Fornecedor')

    class Meta:
        verbose_name = 'Compra/Venda de Filme'
        verbose_name_plural = 'Compras/Vendas de Filmes'
        ordering = ['-data']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.filme.titulo}'