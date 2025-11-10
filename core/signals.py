from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Matching, Notificacao, Mensagem, Vaga, PCDProfile


@receiver(post_save, sender=Matching)
def criar_notificacao_matching(sender, instance, created, **kwargs):
    """Cria notificação automática quando um novo matching é criado"""
    if created:
        # Notificação para o PCD
        Notificacao.objects.create(
            usuario=instance.pcd.user,
            tipo='NOVO_MATCHING',
            titulo=f'Nova vaga compatível com seu perfil!',
            mensagem=f'A vaga "{instance.vaga.nome}" da empresa {instance.vaga.empresa.razao_social} é compatível com seu perfil (Score: {instance.score_compatibilidade}%).',
            matching=instance,
            vaga=instance.vaga,
            link=f'/dashboard/'
        )

        # Notificação para a empresa
        Notificacao.objects.create(
            usuario=instance.vaga.empresa.user,
            tipo='NOVO_MATCHING',
            titulo=f'Novo candidato compatível!',
            mensagem=f'O candidato {instance.pcd.user.email} é compatível com a vaga "{instance.vaga.nome}" (Score: {instance.score_compatibilidade}%).',
            matching=instance,
            vaga=instance.vaga,
            link=f'/dashboard/'
        )


@receiver(post_save, sender=Mensagem)
def criar_notificacao_mensagem(sender, instance, created, **kwargs):
    """Cria notificação quando uma nova mensagem é enviada"""
    if created:
        Notificacao.objects.create(
            usuario=instance.destinatario,
            tipo='NOVA_MENSAGEM',
            titulo=f'Nova mensagem de {instance.remetente.email}',
            mensagem=f'Assunto: {instance.assunto}',
            link=f'/mensagens/'
        )


@receiver(pre_save, sender=Vaga)
def notificar_vaga_aprovada(sender, instance, **kwargs):
    """Notifica empresa quando vaga é aprovada pelo médico"""
    if instance.pk:
        try:
            vaga_antiga = Vaga.objects.get(pk=instance.pk)
            if vaga_antiga.status != 'APROVADA' and instance.status == 'APROVADA':
                Notificacao.objects.create(
                    usuario=instance.empresa.user,
                    tipo='VAGA_APROVADA',
                    titulo='Vaga aprovada!',
                    mensagem=f'Sua vaga "{instance.nome}" foi aprovada e está ativa para matchings.',
                    vaga=instance,
                    link='/dashboard/'
                )
        except Vaga.DoesNotExist:
            pass


@receiver(pre_save, sender=PCDProfile)
def notificar_status_medico_alterado(sender, instance, **kwargs):
    """Notifica PCD quando status médico é alterado"""
    if instance.pk:
        try:
            perfil_antigo = PCDProfile.objects.get(pk=instance.pk)
            if perfil_antigo.status_medico != instance.status_medico:
                Notificacao.objects.create(
                    usuario=instance.user,
                    tipo='STATUS_ALTERADO',
                    titulo='Status de enquadramento atualizado',
                    mensagem=f'Seu status foi alterado para: {instance.get_status_medico_display()}',
                    link='/dashboard/'
                )
        except PCDProfile.DoesNotExist:
            pass
