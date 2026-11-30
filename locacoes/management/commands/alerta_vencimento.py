from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from locacoes.models import Locacao


class Command(BaseCommand):
    help = 'Envia e-mail de alerta para locações que vencem em 1 dia'

    def handle(self, *args, **options):
        amanha = timezone.now().date() + timedelta(days=1)

        locacoes = Locacao.objects.filter(
            status='A',
            data_devolucao=amanha
        ).select_related('cliente')

        total = 0
        for locacao in locacoes:
            if not locacao.cliente.email:
                continue

            assunto = f'Lembrete: Locação #{locacao.id} vence amanhã'
            mensagem = render_to_string('emails/alerta_vencimento.txt', {
                'locacao': locacao
            })
            html = render_to_string('emails/alerta_vencimento.html', {
                'locacao': locacao
            })

            send_mail(
                subject=assunto,
                message=mensagem,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[locacao.cliente.email],
                html_message=html,
                fail_silently=False
            )
            total += 1
            self.stdout.write(f'Alerta enviado para {locacao.cliente.email}')

        self.stdout.write(self.style.SUCCESS(f'{total} alerta(s) enviado(s).'))