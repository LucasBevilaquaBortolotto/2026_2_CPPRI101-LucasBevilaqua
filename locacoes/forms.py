from django import forms
from django.core.exceptions import ValidationError
from django.forms import inlineformset_factory
from .models import Locacao, LocacaoFilme, Multa
from filmes.models import Filme


class LocacaoModelForm(forms.ModelForm):
    data_locacao = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        input_formats=['%Y-%m-%d']
    )
    data_devolucao = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        input_formats=['%Y-%m-%d']
    )

    filme1 = forms.ModelChoiceField(queryset=Filme.objects.filter(disponivel=True), required=False, label='Filme 1')
    qtd1 = forms.IntegerField(min_value=1, required=False, initial=1, label='Quantidade 1')

    filme2 = forms.ModelChoiceField(queryset=Filme.objects.filter(disponivel=True), required=False, label='Filme 2')
    qtd2 = forms.IntegerField(min_value=1, required=False, initial=1, label='Quantidade 2')

    filme3 = forms.ModelChoiceField(queryset=Filme.objects.filter(disponivel=True), required=False, label='Filme 3')
    qtd3 = forms.IntegerField(min_value=1, required=False, initial=1, label='Quantidade 3')

    class Meta:
        model = Locacao
        fields = ['cliente', 'funcionario', 'data_locacao', 'data_devolucao', 'status']

    def clean_cliente(self):
        cliente = self.cleaned_data.get('cliente')
        if cliente:
            tem_pendencia = Multa.objects.filter(locacao__cliente=cliente, status='P').exists()
            if tem_pendencia:
                raise forms.ValidationError('Este cliente possui multas pendentes e não pode realizar novas locações.')
        return cliente

    def clean(self):
        cleaned_data = super().clean()
        cliente = cleaned_data.get('cliente')
        total_filmes = 0

        for i in range(1, 4):
            filme = cleaned_data.get(f'filme{i}')
            qtd = cleaned_data.get(f'qtd{i}') or 0
            if filme:
                # Regra: filme precisa estar disponível
                if not filme.disponivel or filme.estoque <= 0:
                    raise forms.ValidationError(f'O filme "{filme.titulo}" não está disponível para locação.')

                total_filmes += qtd

                # Regra: classificação etária > 16 exige documento
                if filme.class_etaria and filme.class_etaria >= 16:
                    if cliente and not cliente.documento:
                        raise forms.ValidationError(
                            f'O filme "{filme.titulo}" tem classificação {filme.class_etaria} anos. '
                            'O cliente precisa ter documento cadastrado.'
                        )

        if total_filmes > 3:
            raise forms.ValidationError(f'Máximo de 3 filmes por locação. Você selecionou {total_filmes}.')
        if total_filmes == 0:
            raise forms.ValidationError('Selecione pelo menos 1 filme.')

        return cleaned_data


class LocacaoFilmeForm(forms.ModelForm):
    class Meta:
        model = LocacaoFilme
        fields = ['filme', 'quantidade']
        widgets = {
            'filme': forms.Select(attrs={'class': 'form-select'}),
            'quantidade': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }

    def clean_filme(self):
        filme = self.cleaned_data.get('filme')
        if filme:
            # Regra : Filme precisa estar disponível
            if not filme.disponivel or filme.estoque <= 0:
                raise ValidationError(f'O filme "{filme.titulo}" não está disponível para locação.')
        return filme

    def clean_quantidade(self):
        quantidade = self.cleaned_data.get('quantidade')
        filme = self.cleaned_data.get('filme')
        if filme and quantidade:
            if quantidade > filme.estoque:
                raise ValidationError(f'Estoque insuficiente. Disponível: {filme.estoque}')
        return quantidade



LocacaoFilmeFormSet = inlineformset_factory(
    Locacao,
    LocacaoFilme,
    form=LocacaoFilmeForm,
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True,
    max_num=3,          # Regra : Máximo 3 filmes
)

class LocacaoFilmeModelForm(forms.ModelForm):
    class Meta:
        model = LocacaoFilme
        fields = ['filme', 'quantidade']

    def clean(self):
        cleaned_data = super().clean()
        return cleaned_data

    def clean_filme(self):
        filme = self.cleaned_data.get('filme')
        if filme and (not filme.disponivel or filme.estoque <= 0):
            raise forms.ValidationError(f'O filme "{filme.titulo}" não está disponível.')
        return filme

    def clean_quantidade(self):
        quantidade = self.cleaned_data.get('quantidade')
        filme = self.cleaned_data.get('filme')
        if filme and quantidade and quantidade > filme.estoque:
            raise forms.ValidationError(f'Estoque insuficiente. Disponível: {filme.estoque}')
        return quantidade


class MultaModelForm(forms.ModelForm):
    class Meta:
        model = Multa
        fields = ['locacao', 'valor', 'dias_atraso', 'data_pagamento', 'status']
        widgets = {
            'data_pagamento': forms.DateInput(attrs={'type': 'date'}),
        }