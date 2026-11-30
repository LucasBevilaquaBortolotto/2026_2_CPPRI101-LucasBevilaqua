from django import forms
from .models import Caixa, Transacao, CompraVendaFilme


class CaixaModelForm(forms.ModelForm):
    class Meta:
        model = Caixa
        fields = ['data_abrir', 'saldo_inicial']
        widgets = {
            'data_abrir': forms.DateInput(attrs={'type': 'date'}),
        }


class TransacaoModelForm(forms.ModelForm):
    class Meta:
        model = Transacao
        fields = ['caixa', 'valor', 'data', 'descricao', 'tipo']
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date'}),
        }


class CompraVendaFilmeModelForm(forms.ModelForm):
    class Meta:
        model = CompraVendaFilme
        fields = ['caixa', 'filme', 'tipo', 'quantidade', 'valor', 'data', 'fornecedor']
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date'}),
        }