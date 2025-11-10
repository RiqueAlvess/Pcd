from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    """Custom User Model com role para diferentes tipos de usuários"""
    ROLE_CHOICES = [
        ('ROOT', 'Root'),
        ('MEDICO', 'Médico'),
        ('EMPRESA', 'Empresa'),
        ('PCD', 'PCD'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='PCD')
    telefone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class PCDProfile(models.Model):
    """Perfil completo do usuário PCD"""
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente de Avaliação'),
        ('ENQUADRAVEL', 'Enquadrável'),
        ('SUGESTIVO', 'Sugestivo de Enquadrável'),
        ('NAO_ENQUADRAVEL', 'Não Enquadrável'),
        ('NECESSITA_AVALIACAO', 'Necessita Avaliação Adicional'),
        ('NECESSITA_LAUDO', 'Necessita Laudo Detalhado'),
    ]

    DEFICIENCIA_CHOICES = [
        ('FISICA_MEMBROS_SUP', 'Física/Motora - Membros Superiores'),
        ('FISICA_MEMBROS_INF', 'Física/Motora - Membros Inferiores'),
        ('FISICA_TRONCO', 'Física/Motora - Tronco'),
        ('FISICA_CADEIRANTE', 'Física/Motora - Cadeirante'),
        ('FISICA_FALA', 'Física/Motora - Fala/Comunicação'),
        ('FISICA_OSTOMIAS', 'Física/Motora - Ostomias'),
        ('AUDITIVA', 'Auditiva'),
        ('VISUAL_BILATERAL', 'Visual - Bilateral'),
        ('VISUAL_MONOCULAR', 'Visual - Monocular'),
        ('INTELECTUAL_LEVE', 'Intelectual/Psicossocial - Leve'),
        ('INTELECTUAL_MODERADA', 'Intelectual/Psicossocial - Moderada'),
        ('INTELECTUAL_ALTA', 'Intelectual/Psicossocial - Alta'),
        ('MULTIPLA', 'Múltipla'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='pcd_profile')

    # Dados cadastrais iniciais
    cpf = models.CharField(max_length=14, unique=True)
    data_nascimento = models.DateField()
    deficiencias = models.JSONField(default=list)  # Lista de deficiências selecionadas

    # Dados complementares do perfil
    nome_completo = models.CharField(max_length=200, blank=True)
    nome_mae = models.CharField(max_length=200, blank=True)
    endereco_rua = models.CharField(max_length=200, blank=True)
    endereco_numero = models.CharField(max_length=20, blank=True)
    endereco_bairro = models.CharField(max_length=100, blank=True)
    endereco_cidade = models.CharField(max_length=100, blank=True)
    endereco_estado = models.CharField(max_length=2, blank=True)
    endereco_cep = models.CharField(max_length=10, blank=True)

    formacao_academica = models.TextField(blank=True)
    experiencia_profissional = models.TextField(blank=True)

    # Uploads
    cv_file = models.FileField(upload_to='cvs/', blank=True, null=True)
    laudo_file = models.FileField(upload_to='laudos/', blank=True, null=True)

    # Status médico
    status_medico = models.CharField(max_length=30, choices=STATUS_CHOICES, default='PENDENTE')
    observacoes_medico = models.TextField(blank=True)
    perfil_completo = models.BooleanField(default=False)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"PCD: {self.user.email} - {self.get_status_medico_display()}"


class EmpresaProfile(models.Model):
    """Perfil da empresa contratante ou capacitadora"""
    TAMANHO_CHOICES = [
        ('1-10', '1 a 10 funcionários'),
        ('11-50', '11 a 50 funcionários'),
        ('51-200', '51 a 200 funcionários'),
        ('200+', 'Mais de 200 funcionários'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='empresa_profile')

    cnpj = models.CharField(max_length=18, unique=True)
    razao_social = models.CharField(max_length=200)
    cnae_principal = models.CharField(max_length=10, blank=True)
    tamanho_empresa = models.CharField(max_length=10, choices=TAMANHO_CHOICES)
    site = models.URLField(blank=True)
    telefone_secundario = models.CharField(max_length=20, blank=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.razao_social} ({self.cnpj})"


class Vaga(models.Model):
    """Vaga de emprego ou capacitação criada pela empresa"""
    TIPO_CHOICES = [
        ('EMPREGO', 'Emprego'),
        ('CAPACITACAO', 'Capacitação'),
    ]

    MODALIDADE_CHOICES = [
        ('PRESENCIAL', 'Presencial'),
        ('REMOTO', 'Remoto'),
        ('HIBRIDO', 'Híbrido'),
    ]

    STATUS_CHOICES = [
        ('PENDENTE_AVALIACAO', 'Pendente de Avaliação Médica'),
        ('APROVADA', 'Aprovada'),
        ('ATIVA', 'Ativa'),
        ('ENCERRADA', 'Encerrada'),
    ]

    empresa = models.ForeignKey(EmpresaProfile, on_delete=models.CASCADE, related_name='vagas')

    tipo = models.CharField(max_length=15, choices=TIPO_CHOICES)
    nome = models.CharField(max_length=200)
    localidade = models.CharField(max_length=100)
    endereco_completo = models.TextField(blank=True)
    descricao = models.TextField()
    modalidade = models.CharField(max_length=15, choices=MODALIDADE_CHOICES)
    acesso_transporte = models.BooleanField(default=False, verbose_name="Acesso facilitado a transporte público")

    # Específico para capacitação
    escopo_aprendizagem = models.TextField(blank=True)
    numero_vagas = models.IntegerField(null=True, blank=True)
    duracao_prevista = models.CharField(max_length=100, blank=True)

    # Deficiências elegíveis (definidas pelo médico após avaliação)
    elegiveis = models.JSONField(default=list)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDENTE_AVALIACAO')
    observacoes_medico = models.TextField(blank=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-criado_em']

    def __str__(self):
        return f"{self.get_tipo_display()}: {self.nome} - {self.empresa.razao_social}"


class Matching(models.Model):
    """Registro de matching entre PCD e Vaga"""
    pcd = models.ForeignKey(PCDProfile, on_delete=models.CASCADE, related_name='matchings')
    vaga = models.ForeignKey(Vaga, on_delete=models.CASCADE, related_name='matchings')
    score_compatibilidade = models.IntegerField(default=0)
    notificado = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['pcd', 'vaga']
        ordering = ['-score_compatibilidade', '-criado_em']

    def __str__(self):
        return f"Match: {self.pcd.user.email} - {self.vaga.nome}"


class Notificacao(models.Model):
    """Sistema de notificações automáticas para usuários"""
    TIPO_CHOICES = [
        ('NOVO_MATCHING', 'Novo Matching Disponível'),
        ('VAGA_APROVADA', 'Vaga Aprovada'),
        ('STATUS_ALTERADO', 'Status Alterado'),
        ('NOVA_MENSAGEM', 'Nova Mensagem'),
        ('SISTEMA', 'Notificação do Sistema'),
    ]

    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notificacoes')
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    titulo = models.CharField(max_length=200)
    mensagem = models.TextField()
    lida = models.BooleanField(default=False)
    link = models.CharField(max_length=200, blank=True)

    # Referências opcionais
    matching = models.ForeignKey(Matching, on_delete=models.CASCADE, null=True, blank=True)
    vaga = models.ForeignKey(Vaga, on_delete=models.CASCADE, null=True, blank=True)

    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']
        verbose_name_plural = 'Notificações'

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.usuario.email}"


class Mensagem(models.Model):
    """Sistema de mensagens entre empresa e PCD"""
    remetente = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mensagens_enviadas')
    destinatario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mensagens_recebidas')
    matching = models.ForeignKey(Matching, on_delete=models.CASCADE, related_name='mensagens', null=True, blank=True)

    assunto = models.CharField(max_length=200)
    conteudo = models.TextField()
    lida = models.BooleanField(default=False)
    arquivo = models.FileField(upload_to='mensagens/', blank=True, null=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    lida_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-criado_em']

    def __str__(self):
        return f"De {self.remetente.email} para {self.destinatario.email} - {self.assunto}"


class RelatorioMetrica(models.Model):
    """Armazena métricas e relatórios do sistema"""
    TIPO_CHOICES = [
        ('DIARIO', 'Diário'),
        ('SEMANAL', 'Semanal'),
        ('MENSAL', 'Mensal'),
        ('ANUAL', 'Anual'),
    ]

    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    data_inicio = models.DateField()
    data_fim = models.DateField()

    # Métricas gerais
    total_pcds = models.IntegerField(default=0)
    total_empresas = models.IntegerField(default=0)
    total_vagas = models.IntegerField(default=0)
    total_matchings = models.IntegerField(default=0)
    total_mensagens = models.IntegerField(default=0)

    # Métricas de status
    pcds_enquadraveis = models.IntegerField(default=0)
    vagas_ativas = models.IntegerField(default=0)
    matchings_notificados = models.IntegerField(default=0)

    # Métricas por deficiência
    metricas_deficiencias = models.JSONField(default=dict)

    # Taxa de conversão
    taxa_matching = models.FloatField(default=0.0)
    taxa_resposta_mensagens = models.FloatField(default=0.0)

    gerado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-data_fim']
        verbose_name_plural = 'Relatórios e Métricas'

    def __str__(self):
        return f"Relatório {self.get_tipo_display()} - {self.data_inicio} a {self.data_fim}"
