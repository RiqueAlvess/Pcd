from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (User, PCDProfile, EmpresaProfile, Vaga, Matching,
                     Notificacao, Mensagem, RelatorioMetrica)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin customizado para User model"""
    list_display = ['username', 'email', 'role', 'is_active', 'is_staff', 'date_joined']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'telefone']
    ordering = ['-date_joined']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Informações Adicionais', {
            'fields': ('role', 'telefone')
        }),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Informações Adicionais', {
            'fields': ('role', 'telefone', 'email')
        }),
    )


@admin.register(PCDProfile)
class PCDProfileAdmin(admin.ModelAdmin):
    """Admin para perfis PCD"""
    list_display = ['user', 'cpf', 'data_nascimento', 'status_medico', 'perfil_completo', 'criado_em']
    list_filter = ['status_medico', 'perfil_completo', 'criado_em']
    search_fields = ['user__email', 'cpf', 'nome_completo']
    readonly_fields = ['criado_em', 'atualizado_em']
    ordering = ['-criado_em']

    fieldsets = (
        ('Usuário', {
            'fields': ('user',)
        }),
        ('Dados Iniciais', {
            'fields': ('cpf', 'data_nascimento', 'deficiencias')
        }),
        ('Dados Complementares', {
            'fields': ('nome_completo', 'nome_mae', 'endereco_rua', 'endereco_numero',
                      'endereco_bairro', 'endereco_cidade', 'endereco_estado', 'endereco_cep')
        }),
        ('Formação e Experiência', {
            'fields': ('formacao_academica', 'experiencia_profissional')
        }),
        ('Documentos', {
            'fields': ('cv_file', 'laudo_file')
        }),
        ('Avaliação Médica', {
            'fields': ('status_medico', 'observacoes_medico', 'perfil_completo')
        }),
        ('Datas', {
            'fields': ('criado_em', 'atualizado_em')
        }),
    )


@admin.register(EmpresaProfile)
class EmpresaProfileAdmin(admin.ModelAdmin):
    """Admin para perfis de Empresa"""
    list_display = ['razao_social', 'cnpj', 'user', 'tamanho_empresa', 'criado_em']
    list_filter = ['tamanho_empresa', 'criado_em']
    search_fields = ['razao_social', 'cnpj', 'user__email']
    readonly_fields = ['criado_em', 'atualizado_em']
    ordering = ['-criado_em']

    fieldsets = (
        ('Usuário', {
            'fields': ('user',)
        }),
        ('Dados da Empresa', {
            'fields': ('cnpj', 'razao_social', 'cnae_principal', 'tamanho_empresa', 'site')
        }),
        ('Contato', {
            'fields': ('telefone_secundario',)
        }),
        ('Datas', {
            'fields': ('criado_em', 'atualizado_em')
        }),
    )


@admin.register(Vaga)
class VagaAdmin(admin.ModelAdmin):
    """Admin para Vagas"""
    list_display = ['nome', 'empresa', 'tipo', 'modalidade', 'localidade', 'status', 'criado_em']
    list_filter = ['tipo', 'modalidade', 'status', 'criado_em', 'acesso_transporte']
    search_fields = ['nome', 'empresa__razao_social', 'localidade', 'descricao']
    readonly_fields = ['criado_em', 'atualizado_em']
    ordering = ['-criado_em']

    fieldsets = (
        ('Empresa', {
            'fields': ('empresa',)
        }),
        ('Informações Básicas', {
            'fields': ('tipo', 'nome', 'localidade', 'endereco_completo', 'modalidade', 'acesso_transporte')
        }),
        ('Descrição', {
            'fields': ('descricao',)
        }),
        ('Específico para Capacitação', {
            'fields': ('escopo_aprendizagem', 'numero_vagas', 'duracao_prevista'),
            'classes': ('collapse',)
        }),
        ('Avaliação Médica', {
            'fields': ('status', 'elegiveis', 'observacoes_medico')
        }),
        ('Datas', {
            'fields': ('criado_em', 'atualizado_em')
        }),
    )


@admin.register(Matching)
class MatchingAdmin(admin.ModelAdmin):
    """Admin para Matchings"""
    list_display = ['pcd', 'vaga', 'score_compatibilidade', 'notificado', 'criado_em']
    list_filter = ['notificado', 'criado_em']
    search_fields = ['pcd__user__email', 'vaga__nome']
    readonly_fields = ['criado_em']
    ordering = ['-score_compatibilidade', '-criado_em']


@admin.register(Notificacao)
class NotificacaoAdmin(admin.ModelAdmin):
    """Admin para Notificações"""
    list_display = ['usuario', 'tipo', 'titulo', 'lida', 'criado_em']
    list_filter = ['tipo', 'lida', 'criado_em']
    search_fields = ['usuario__email', 'titulo', 'mensagem']
    readonly_fields = ['criado_em']
    ordering = ['-criado_em']

    fieldsets = (
        ('Destinatário', {
            'fields': ('usuario',)
        }),
        ('Conteúdo', {
            'fields': ('tipo', 'titulo', 'mensagem', 'link')
        }),
        ('Referências', {
            'fields': ('matching', 'vaga')
        }),
        ('Status', {
            'fields': ('lida',)
        }),
        ('Data', {
            'fields': ('criado_em',)
        }),
    )


@admin.register(Mensagem)
class MensagemAdmin(admin.ModelAdmin):
    """Admin para Mensagens"""
    list_display = ['remetente', 'destinatario', 'assunto', 'lida', 'criado_em']
    list_filter = ['lida', 'criado_em']
    search_fields = ['remetente__email', 'destinatario__email', 'assunto', 'conteudo']
    readonly_fields = ['criado_em', 'lida_em']
    ordering = ['-criado_em']

    fieldsets = (
        ('Participantes', {
            'fields': ('remetente', 'destinatario', 'matching')
        }),
        ('Conteúdo', {
            'fields': ('assunto', 'conteudo', 'arquivo')
        }),
        ('Status', {
            'fields': ('lida', 'lida_em')
        }),
        ('Data', {
            'fields': ('criado_em',)
        }),
    )


@admin.register(RelatorioMetrica)
class RelatorioMetricaAdmin(admin.ModelAdmin):
    """Admin para Relatórios e Métricas"""
    list_display = ['tipo', 'data_inicio', 'data_fim', 'total_matchings', 'taxa_matching', 'gerado_em']
    list_filter = ['tipo', 'gerado_em']
    search_fields = []
    readonly_fields = ['gerado_em']
    ordering = ['-gerado_em']

    fieldsets = (
        ('Período', {
            'fields': ('tipo', 'data_inicio', 'data_fim')
        }),
        ('Métricas Gerais', {
            'fields': ('total_pcds', 'total_empresas', 'total_vagas', 'total_matchings', 'total_mensagens')
        }),
        ('Métricas de Status', {
            'fields': ('pcds_enquadraveis', 'vagas_ativas', 'matchings_notificados')
        }),
        ('Métricas por Deficiência', {
            'fields': ('metricas_deficiencias',)
        }),
        ('Taxas', {
            'fields': ('taxa_matching', 'taxa_resposta_mensagens')
        }),
        ('Data', {
            'fields': ('gerado_em',)
        }),
    )


# Customizar o site admin
admin.site.site_header = "Enquadramento PCD - Administração"
admin.site.site_title = "Enquadramento PCD Admin"
admin.site.index_title = "Painel de Administração"
