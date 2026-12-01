from django import forms
from .models import Cliente, Funcionario


class ClienteModelForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nome', 'email', 'telefone', 'documento', 'ativo', 'foto']


class FuncionarioModelForm(forms.ModelForm):
    data_admissao = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),input_formats=['%Y-%m-%d'])

    class Meta:
        model = Funcionario
        fields = ['nome', 'email', 'telefone', 'cargo', 'data_admissao', 'ativo', 'foto']