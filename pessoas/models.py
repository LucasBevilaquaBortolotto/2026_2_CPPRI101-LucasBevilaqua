from django.db import models


class Pessoa(models.Model):
    nome = models.CharField(max_length=100, verbose_name='Nome')
    email = models.EmailField(verbose_name='E-mail')
    telefone = models.CharField(max_length=20, verbose_name='Telefone')
    foto = models.ImageField(upload_to='fotos/', blank=True, null=True, verbose_name='Foto')
    ativo = models.BooleanField(default=True, verbose_name='Ativo')
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name='Data de Cadastro')

    class Meta:
        abstract = True

    def __str__(self):
        return self.nome


class Cliente(Pessoa):
    documento = models.CharField(max_length=20, blank=True, null=True, verbose_name='Documento')

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['nome']


class Funcionario(Pessoa):
    cargo = models.CharField(max_length=50, verbose_name='Cargo')
    data_admissao = models.DateField(verbose_name='Data de Admissão')

    class Meta:
        verbose_name = 'Funcionário'
        verbose_name_plural = 'Funcionários'
        ordering = ['nome']