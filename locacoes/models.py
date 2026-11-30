from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from pessoas.models import Cliente, Funcionario
from filmes.models import Filme


class Locacao(models.Model):
    STATUS_CHOICES = [
        ('A', 'Aberta'),
        ('F', 'Finalizada'),
        ('C', 'Cancelada'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, verbose_name='Cliente')
    funcionario = models.ForeignKey(Funcionario, on_delete=models.PROTECT, verbose_name='Funcionário')
    data_locacao = models.DateField(verbose_name='Data da Locação')
    data_devolucao = models.DateField(verbose_name='Data Prevista de Devolução')
    real_data_devolucao = models.DateField(null=True, blank=True, verbose_name='Data Real de Devolução')
    valor = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Valor Total')
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='A', verbose_name='Status')
    multa_aplicada = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Multa Aplicada')
    registrado_caixa = models.BooleanField(default=False, verbose_name='Registrado no Caixa')

    class Meta:
        verbose_name = 'Locação'
        verbose_name_plural = 'Locações'
        ordering = ['-data_locacao']

    def __str__(self):
        return f'Locação #{self.id} - {self.cliente.nome}'


class LocacaoFilme(models.Model):
    locacao = models.ForeignKey(Locacao, on_delete=models.CASCADE, related_name='itens', verbose_name='Locação')
    filme = models.ForeignKey(Filme, on_delete=models.PROTECT, verbose_name='Filme')
    quantidade = models.PositiveIntegerField(default=1, verbose_name='Quantidade')

    class Meta:
        verbose_name = 'Item da Locação'
        verbose_name_plural = 'Itens da Locação'

    def __str__(self):
        return f'{self.filme.titulo} (x{self.quantidade})'


class Multa(models.Model):
    STATUS_CHOICES = [
        ('P', 'Pendente'),
        ('Q', 'Paga'),
    ]

    locacao = models.ForeignKey(Locacao, on_delete=models.CASCADE, related_name='multas', verbose_name='Locação')
    valor = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Valor')
    dias_atraso = models.IntegerField(verbose_name='Dias de Atraso')
    data_geracao = models.DateField(auto_now_add=True, verbose_name='Data de Geração')
    data_pagamento = models.DateField(null=True, blank=True, verbose_name='Data de Pagamento')
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='P', verbose_name='Status')
    registrado_caixa = models.BooleanField(default=False, verbose_name='Registrado no Caixa')

    class Meta:
        verbose_name = 'Multa'
        verbose_name_plural = 'Multas'
        ordering = ['-data_geracao']

    def __str__(self):
        return f'Multa da Locação #{self.locacao.id} - R$ {self.valor}'

registrado_caixa = models.BooleanField(default=False, verbose_name='Registrado no Caixa')