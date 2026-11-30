from django import forms
from .models import Filme


class FilmeModelForm(forms.ModelForm):
    class Meta:
        model = Filme
        fields = [
            'titulo', 'genero', 'ano_lancamento', 'class_etaria',
            'valor', 'estoque', 'disponivel', 'capa', 'descricao'
        ]