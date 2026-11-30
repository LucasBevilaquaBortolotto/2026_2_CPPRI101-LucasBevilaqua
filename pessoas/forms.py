from django import forms
from .models import Cliente, Funcionario


class ClienteModelForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nome', 'email', 'telefone', 'documento', 'ativo', 'foto']


class FuncionarioModelForm(forms.ModelForm):
    class Meta:
        model = Funcionario
        fields = ['nome', 'email', 'telefone', 'cargo', 'data_admissao', 'ativo', 'foto']
        widgets = {
            'data_admissao': forms.DateInput(attrs={'type': 'date'}),
        }