from django.db import models


class Filme(models.Model):
    titulo = models.CharField(max_length=200, verbose_name='Título')
    genero = models.CharField(max_length=50, verbose_name='Gênero')
    ano_lancamento = models.IntegerField(verbose_name='Ano de Lançamento')
    class_etaria = models.IntegerField(verbose_name='Classificação Etária')
    valor = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Valor da Locação')
    estoque = models.PositiveIntegerField(default=0, verbose_name='Estoque')
    disponivel = models.BooleanField(default=True, verbose_name='Disponível')
    capa = models.ImageField(upload_to='capas/', blank=True, null=True, verbose_name='Capa')
    descricao = models.TextField(blank=True, null=True, verbose_name='Descrição')

    class Meta:
        verbose_name = 'Filme'
        verbose_name_plural = 'Filmes'
        ordering = ['titulo']

    def __str__(self):
        return self.titulo