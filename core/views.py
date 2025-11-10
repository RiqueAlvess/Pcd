from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django.utils import timezone
from django.db.models import Q
from .models import (User, PCDProfile, EmpresaProfile, Vaga, Matching,
                     Notificacao, Mensagem, RelatorioMetrica)
from .services import MatchingService, RelatorioService, BuscaAvancadaService
from datetime import datetime


def index_view(request):
    """Página inicial do sistema"""
    return render(request, 'index.html')


def cadastro_pcd_view(request):
    """Cadastro inicial de usuário PCD (sem forms.py)"""
    if request.method == 'POST':
        # Validação manual dos dados do request.POST
        email = request.POST.get('email', '').strip()
        telefone = request.POST.get('telefone', '').strip()
        cpf = request.POST.get('cpf', '').strip()
        data_nascimento = request.POST.get('data_nascimento', '').strip()
        senha = request.POST.get('senha', '').strip()
        senha_confirmacao = request.POST.get('senha_confirmacao', '').strip()
        deficiencias = request.POST.getlist('deficiencias')

        errors = {}

        # Validações
        if not email or '@' not in email:
            errors['email'] = 'Email válido é obrigatório'
        if not telefone:
            errors['telefone'] = 'Telefone é obrigatório'
        if not cpf or len(cpf) < 11:
            errors['cpf'] = 'CPF válido é obrigatório'
        if not data_nascimento:
            errors['data_nascimento'] = 'Data de nascimento é obrigatória'
        if not senha or len(senha) < 6:
            errors['senha'] = 'Senha deve ter no mínimo 6 caracteres'
        if senha != senha_confirmacao:
            errors['senha_confirmacao'] = 'Senhas não conferem'
        if not deficiencias:
            errors['deficiencias'] = 'Selecione ao menos uma deficiência'

        # Verificar se email já existe
        if User.objects.filter(email=email).exists():
            errors['email'] = 'Email já cadastrado'

        # Verificar se CPF já existe
        if PCDProfile.objects.filter(cpf=cpf).exists():
            errors['cpf'] = 'CPF já cadastrado'

        if errors:
            return render(request, 'cadastro_pcd.html', {
                'errors': errors,
                'data': request.POST,
                'deficiencia_choices': PCDProfile.DEFICIENCIA_CHOICES
            })

        try:
            # Criar User
            user = User.objects.create_user(
                username=email,
                email=email,
                password=senha,
                role='PCD'
            )
            user.telefone = telefone
            user.save()

            # Criar PCDProfile
            PCDProfile.objects.create(
                user=user,
                cpf=cpf,
                data_nascimento=datetime.strptime(data_nascimento, '%Y-%m-%d').date(),
                deficiencias=deficiencias
            )

            messages.success(request, 'Cadastro realizado com sucesso! Faça login para continuar.')
            return redirect('login')

        except IntegrityError as e:
            messages.error(request, f'Erro ao criar cadastro: {str(e)}')
            return render(request, 'cadastro_pcd.html', {
                'errors': {'geral': 'Erro ao criar cadastro. Tente novamente.'},
                'data': request.POST,
                'deficiencia_choices': PCDProfile.DEFICIENCIA_CHOICES
            })

    return render(request, 'cadastro_pcd.html', {
        'deficiencia_choices': PCDProfile.DEFICIENCIA_CHOICES
    })


def cadastro_empresa_view(request):
    """Cadastro de empresa (sem forms.py)"""
    if request.method == 'POST':
        # Validação manual
        email = request.POST.get('email', '').strip()
        telefone = request.POST.get('telefone', '').strip()
        telefone_secundario = request.POST.get('telefone_secundario', '').strip()
        cnpj = request.POST.get('cnpj', '').strip()
        razao_social = request.POST.get('razao_social', '').strip()
        cnae_principal = request.POST.get('cnae_principal', '').strip()
        tamanho_empresa = request.POST.get('tamanho_empresa', '').strip()
        site = request.POST.get('site', '').strip()
        senha = request.POST.get('senha', '').strip()
        senha_confirmacao = request.POST.get('senha_confirmacao', '').strip()

        errors = {}

        # Validações
        if not email or '@' not in email:
            errors['email'] = 'Email válido é obrigatório'
        if not telefone:
            errors['telefone'] = 'Telefone é obrigatório'
        if not cnpj or len(cnpj) < 14:
            errors['cnpj'] = 'CNPJ válido é obrigatório'
        if not razao_social:
            errors['razao_social'] = 'Razão social é obrigatória'
        if not tamanho_empresa:
            errors['tamanho_empresa'] = 'Tamanho da empresa é obrigatório'
        if not senha or len(senha) < 6:
            errors['senha'] = 'Senha deve ter no mínimo 6 caracteres'
        if senha != senha_confirmacao:
            errors['senha_confirmacao'] = 'Senhas não conferem'

        # Verificar se email já existe
        if User.objects.filter(email=email).exists():
            errors['email'] = 'Email já cadastrado'

        # Verificar se CNPJ já existe
        if EmpresaProfile.objects.filter(cnpj=cnpj).exists():
            errors['cnpj'] = 'CNPJ já cadastrado'

        if errors:
            return render(request, 'cadastro_empresa.html', {
                'errors': errors,
                'data': request.POST,
                'tamanho_choices': EmpresaProfile.TAMANHO_CHOICES
            })

        try:
            # Criar User
            user = User.objects.create_user(
                username=email,
                email=email,
                password=senha,
                role='EMPRESA'
            )
            user.telefone = telefone
            user.save()

            # Criar EmpresaProfile
            EmpresaProfile.objects.create(
                user=user,
                cnpj=cnpj,
                razao_social=razao_social,
                cnae_principal=cnae_principal,
                tamanho_empresa=tamanho_empresa,
                site=site,
                telefone_secundario=telefone_secundario
            )

            messages.success(request, 'Cadastro de empresa realizado com sucesso! Faça login para continuar.')
            return redirect('login')

        except IntegrityError as e:
            messages.error(request, f'Erro ao criar cadastro: {str(e)}')
            return render(request, 'cadastro_empresa.html', {
                'errors': {'geral': 'Erro ao criar cadastro. Tente novamente.'},
                'data': request.POST,
                'tamanho_choices': EmpresaProfile.TAMANHO_CHOICES
            })

    return render(request, 'cadastro_empresa.html', {
        'tamanho_choices': EmpresaProfile.TAMANHO_CHOICES
    })


def login_view(request):
    """Login único para todos os tipos de usuários"""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        senha = request.POST.get('senha', '').strip()

        if not email or not senha:
            messages.error(request, 'Email e senha são obrigatórios')
            return render(request, 'login.html', {'email': email})

        user = authenticate(request, username=email, password=senha)

        if user is not None:
            login(request, user)
            messages.success(request, f'Bem-vindo(a), {user.email}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Email ou senha inválidos')
            return render(request, 'login.html', {'email': email})

    return render(request, 'login.html')


@login_required
def logout_view(request):
    """Logout do sistema"""
    logout(request)
    messages.success(request, 'Logout realizado com sucesso!')
    return redirect('index')


@login_required
def dashboard_view(request):
    """Dashboard único que redireciona baseado no role do usuário"""
    user = request.user

    if user.role == 'ROOT':
        return dashboard_root(request)
    elif user.role == 'MEDICO':
        return dashboard_medico(request)
    elif user.role == 'EMPRESA':
        return dashboard_empresa(request)
    elif user.role == 'PCD':
        return dashboard_pcd(request)
    else:
        messages.error(request, 'Perfil de usuário não reconhecido')
        return redirect('index')


def dashboard_pcd(request):
    """Dashboard para usuário PCD"""
    try:
        pcd_profile = request.user.pcd_profile
    except PCDProfile.DoesNotExist:
        messages.error(request, 'Perfil PCD não encontrado')
        return redirect('index')

    # Buscar vagas compatíveis (apenas aprovadas e ativas)
    vagas_compativeis = Vaga.objects.filter(status='ATIVA')

    # Filtrar por deficiências elegíveis
    vagas_filtradas = []
    for vaga in vagas_compativeis:
        if any(def_pcd in vaga.elegiveis for def_pcd in pcd_profile.deficiencias):
            vagas_filtradas.append(vaga)

    # Buscar matchings existentes
    matchings = Matching.objects.filter(pcd=pcd_profile)

    return render(request, 'dashboard/pcd.html', {
        'pcd_profile': pcd_profile,
        'vagas': vagas_filtradas,
        'matchings': matchings
    })


def dashboard_empresa(request):
    """Dashboard para empresa"""
    try:
        empresa_profile = request.user.empresa_profile
    except EmpresaProfile.DoesNotExist:
        messages.error(request, 'Perfil de empresa não encontrado')
        return redirect('index')

    # Buscar vagas da empresa
    vagas = empresa_profile.vagas.all()

    # Buscar candidatos para vagas ativas
    candidatos = {}
    for vaga in vagas.filter(status='ATIVA'):
        candidatos[vaga.id] = Matching.objects.filter(vaga=vaga).select_related('pcd__user')

    return render(request, 'dashboard/empresa.html', {
        'empresa_profile': empresa_profile,
        'vagas': vagas,
        'candidatos': candidatos
    })


def dashboard_medico(request):
    """Dashboard para médico"""
    # PCDs pendentes de avaliação
    pcds_pendentes = PCDProfile.objects.filter(status_medico='PENDENTE').select_related('user')

    # Vagas pendentes de avaliação
    vagas_pendentes = Vaga.objects.filter(status='PENDENTE_AVALIACAO').select_related('empresa__user')

    return render(request, 'dashboard/medico.html', {
        'pcds_pendentes': pcds_pendentes,
        'vagas_pendentes': vagas_pendentes
    })


def dashboard_root(request):
    """Dashboard para ROOT (administrador)"""
    # Estatísticas gerais do sistema
    stats = {
        'total_pcds': PCDProfile.objects.count(),
        'total_empresas': EmpresaProfile.objects.count(),
        'total_vagas': Vaga.objects.count(),
        'total_medicos': User.objects.filter(role='MEDICO').count(),
        'pcds_pendentes': PCDProfile.objects.filter(status_medico='PENDENTE').count(),
        'vagas_pendentes': Vaga.objects.filter(status='PENDENTE_AVALIACAO').count(),
        'matchings_total': Matching.objects.count(),
    }

    # Últimos cadastros
    ultimos_pcds = PCDProfile.objects.select_related('user').order_by('-criado_em')[:5]
    ultimas_empresas = EmpresaProfile.objects.select_related('user').order_by('-criado_em')[:5]
    ultimas_vagas = Vaga.objects.select_related('empresa').order_by('-criado_em')[:5]

    return render(request, 'dashboard/root.html', {
        'stats': stats,
        'ultimos_pcds': ultimos_pcds,
        'ultimas_empresas': ultimas_empresas,
        'ultimas_vagas': ultimas_vagas
    })


@login_required
def completar_perfil_pcd_view(request):
    """Complementar perfil do PCD após cadastro inicial"""
    if request.user.role != 'PCD':
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    try:
        pcd_profile = request.user.pcd_profile
    except PCDProfile.DoesNotExist:
        messages.error(request, 'Perfil PCD não encontrado')
        return redirect('dashboard')

    if request.method == 'POST':
        # Validação manual
        nome_completo = request.POST.get('nome_completo', '').strip()
        nome_mae = request.POST.get('nome_mae', '').strip()
        endereco_rua = request.POST.get('endereco_rua', '').strip()
        endereco_numero = request.POST.get('endereco_numero', '').strip()
        endereco_bairro = request.POST.get('endereco_bairro', '').strip()
        endereco_cidade = request.POST.get('endereco_cidade', '').strip()
        endereco_estado = request.POST.get('endereco_estado', '').strip()
        endereco_cep = request.POST.get('endereco_cep', '').strip()
        formacao_academica = request.POST.get('formacao_academica', '').strip()
        experiencia_profissional = request.POST.get('experiencia_profissional', '').strip()

        errors = {}

        # Validações
        if not nome_completo:
            errors['nome_completo'] = 'Nome completo é obrigatório'
        if not nome_mae:
            errors['nome_mae'] = 'Nome da mãe é obrigatório'
        if not endereco_rua:
            errors['endereco_rua'] = 'Endereço é obrigatório'
        if not endereco_cidade:
            errors['endereco_cidade'] = 'Cidade é obrigatória'
        if not endereco_estado:
            errors['endereco_estado'] = 'Estado é obrigatório'
        if not formacao_academica:
            errors['formacao_academica'] = 'Formação acadêmica é obrigatória'

        # Arquivos
        cv_file = request.FILES.get('cv_file')
        laudo_file = request.FILES.get('laudo_file')

        if not cv_file and not pcd_profile.cv_file:
            errors['cv_file'] = 'CV é obrigatório'
        if not laudo_file and not pcd_profile.laudo_file:
            errors['laudo_file'] = 'Laudo médico é obrigatório'

        if errors:
            return render(request, 'completar_perfil_pcd.html', {
                'errors': errors,
                'data': request.POST,
                'pcd_profile': pcd_profile
            })

        # Atualizar perfil
        pcd_profile.nome_completo = nome_completo
        pcd_profile.nome_mae = nome_mae
        pcd_profile.endereco_rua = endereco_rua
        pcd_profile.endereco_numero = endereco_numero
        pcd_profile.endereco_bairro = endereco_bairro
        pcd_profile.endereco_cidade = endereco_cidade
        pcd_profile.endereco_estado = endereco_estado
        pcd_profile.endereco_cep = endereco_cep
        pcd_profile.formacao_academica = formacao_academica
        pcd_profile.experiencia_profissional = experiencia_profissional

        if cv_file:
            pcd_profile.cv_file = cv_file
        if laudo_file:
            pcd_profile.laudo_file = laudo_file

        pcd_profile.perfil_completo = True
        pcd_profile.save()

        messages.success(request, 'Perfil completado com sucesso!')
        return redirect('dashboard')

    return render(request, 'completar_perfil_pcd.html', {
        'pcd_profile': pcd_profile
    })


@login_required
def criar_vaga_view(request):
    """Criar nova vaga (Empresa)"""
    if request.user.role != 'EMPRESA':
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    try:
        empresa_profile = request.user.empresa_profile
    except EmpresaProfile.DoesNotExist:
        messages.error(request, 'Perfil de empresa não encontrado')
        return redirect('dashboard')

    if request.method == 'POST':
        tipo = request.POST.get('tipo', '').strip()
        nome = request.POST.get('nome', '').strip()
        localidade = request.POST.get('localidade', '').strip()
        endereco_completo = request.POST.get('endereco_completo', '').strip()
        descricao = request.POST.get('descricao', '').strip()
        modalidade = request.POST.get('modalidade', '').strip()
        acesso_transporte = request.POST.get('acesso_transporte') == 'on'

        # Campos específicos para capacitação
        escopo_aprendizagem = request.POST.get('escopo_aprendizagem', '').strip()
        numero_vagas = request.POST.get('numero_vagas', '').strip()
        duracao_prevista = request.POST.get('duracao_prevista', '').strip()

        errors = {}

        if not tipo:
            errors['tipo'] = 'Tipo é obrigatório'
        if not nome:
            errors['nome'] = 'Nome é obrigatório'
        if not localidade:
            errors['localidade'] = 'Localidade é obrigatória'
        if not descricao:
            errors['descricao'] = 'Descrição é obrigatória'
        if not modalidade:
            errors['modalidade'] = 'Modalidade é obrigatória'

        if tipo == 'CAPACITACAO':
            if not escopo_aprendizagem:
                errors['escopo_aprendizagem'] = 'Escopo de aprendizagem é obrigatório'
            if not numero_vagas:
                errors['numero_vagas'] = 'Número de vagas é obrigatório'
            if not duracao_prevista:
                errors['duracao_prevista'] = 'Duração prevista é obrigatória'

        if errors:
            return render(request, 'criar_vaga.html', {
                'errors': errors,
                'data': request.POST,
                'tipo_choices': Vaga.TIPO_CHOICES,
                'modalidade_choices': Vaga.MODALIDADE_CHOICES
            })

        # Criar vaga
        vaga = Vaga.objects.create(
            empresa=empresa_profile,
            tipo=tipo,
            nome=nome,
            localidade=localidade,
            endereco_completo=endereco_completo,
            descricao=descricao,
            modalidade=modalidade,
            acesso_transporte=acesso_transporte,
            escopo_aprendizagem=escopo_aprendizagem,
            numero_vagas=int(numero_vagas) if numero_vagas else None,
            duracao_prevista=duracao_prevista
        )

        messages.success(request, 'Vaga criada com sucesso! Aguardando avaliação médica.')
        return redirect('dashboard')

    return render(request, 'criar_vaga.html', {
        'tipo_choices': Vaga.TIPO_CHOICES,
        'modalidade_choices': Vaga.MODALIDADE_CHOICES
    })


@login_required
def avaliar_pcd_view(request, pcd_id):
    """Avaliar perfil PCD (Médico)"""
    if request.user.role != 'MEDICO':
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    pcd = get_object_or_404(PCDProfile, id=pcd_id)

    if request.method == 'POST':
        status_medico = request.POST.get('status_medico', '').strip()
        observacoes_medico = request.POST.get('observacoes_medico', '').strip()

        if not status_medico:
            messages.error(request, 'Status é obrigatório')
            return render(request, 'avaliar_pcd.html', {'pcd': pcd})

        pcd.status_medico = status_medico
        pcd.observacoes_medico = observacoes_medico
        pcd.save()

        messages.success(request, f'Avaliação de {pcd.user.email} salva com sucesso!')
        return redirect('dashboard')

    return render(request, 'avaliar_pcd.html', {
        'pcd': pcd,
        'status_choices': PCDProfile.STATUS_CHOICES
    })


@login_required
def avaliar_vaga_view(request, vaga_id):
    """Avaliar vaga e definir deficiências elegíveis (Médico)"""
    if request.user.role != 'MEDICO':
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    vaga = get_object_or_404(Vaga, id=vaga_id)

    if request.method == 'POST':
        elegiveis = request.POST.getlist('elegiveis')
        observacoes_medico = request.POST.get('observacoes_medico', '').strip()

        if not elegiveis:
            messages.error(request, 'Selecione ao menos uma deficiência elegível')
            return render(request, 'avaliar_vaga.html', {
                'vaga': vaga,
                'deficiencia_choices': PCDProfile.DEFICIENCIA_CHOICES
            })

        vaga.elegiveis = elegiveis
        vaga.observacoes_medico = observacoes_medico
        vaga.status = 'ATIVA'
        vaga.save()

        messages.success(request, f'Vaga "{vaga.nome}" aprovada e ativada!')
        return redirect('dashboard')

    return render(request, 'avaliar_vaga.html', {
        'vaga': vaga,
        'deficiencia_choices': PCDProfile.DEFICIENCIA_CHOICES
    })


# ==================== NOTIFICAÇÕES ====================

@login_required
def notificacoes_view(request):
    """Lista todas as notificações do usuário"""
    notificacoes = Notificacao.objects.filter(usuario=request.user)

    # Filtro por status (lida/não lida)
    filtro_status = request.GET.get('status')
    if filtro_status == 'nao_lidas':
        notificacoes = notificacoes.filter(lida=False)
    elif filtro_status == 'lidas':
        notificacoes = notificacoes.filter(lida=True)

    return render(request, 'notificacoes/lista.html', {
        'notificacoes': notificacoes,
        'total_nao_lidas': Notificacao.objects.filter(usuario=request.user, lida=False).count()
    })


@login_required
def marcar_notificacao_lida(request, notificacao_id):
    """Marca uma notificação como lida"""
    notificacao = get_object_or_404(Notificacao, id=notificacao_id, usuario=request.user)
    notificacao.lida = True
    notificacao.save()

    if request.GET.get('redirect'):
        return redirect(request.GET.get('redirect'))
    return redirect('notificacoes')


@login_required
def marcar_todas_notificacoes_lidas(request):
    """Marca todas as notificações como lidas"""
    Notificacao.objects.filter(usuario=request.user, lida=False).update(lida=True)
    messages.success(request, 'Todas as notificações foram marcadas como lidas.')
    return redirect('notificacoes')


# ==================== MENSAGENS ====================

@login_required
def mensagens_view(request):
    """Lista todas as mensagens do usuário"""
    # Mensagens recebidas
    mensagens_recebidas = Mensagem.objects.filter(destinatario=request.user).select_related('remetente', 'matching')

    # Mensagens enviadas
    mensagens_enviadas = Mensagem.objects.filter(remetente=request.user).select_related('destinatario', 'matching')

    # Filtro por tipo
    tipo = request.GET.get('tipo', 'recebidas')
    if tipo == 'enviadas':
        mensagens = mensagens_enviadas
    else:
        mensagens = mensagens_recebidas

    return render(request, 'mensagens/lista.html', {
        'mensagens': mensagens,
        'tipo': tipo,
        'total_nao_lidas': Mensagem.objects.filter(destinatario=request.user, lida=False).count()
    })


@login_required
def mensagem_detalhes(request, mensagem_id):
    """Visualiza detalhes de uma mensagem"""
    mensagem = get_object_or_404(
        Mensagem.objects.select_related('remetente', 'destinatario', 'matching'),
        Q(remetente=request.user) | Q(destinatario=request.user),
        id=mensagem_id
    )

    # Marca como lida se for o destinatário
    if mensagem.destinatario == request.user and not mensagem.lida:
        mensagem.lida = True
        mensagem.lida_em = timezone.now()
        mensagem.save()

    return render(request, 'mensagens/detalhes.html', {
        'mensagem': mensagem
    })


@login_required
def enviar_mensagem(request, destinatario_id=None, matching_id=None):
    """Envia uma nova mensagem"""
    destinatario = None
    matching = None

    if destinatario_id:
        destinatario = get_object_or_404(User, id=destinatario_id)

    if matching_id:
        matching = get_object_or_404(Matching, id=matching_id)
        # Define destinatário baseado no matching
        if request.user.role == 'PCD':
            destinatario = matching.vaga.empresa.user
        elif request.user.role == 'EMPRESA':
            destinatario = matching.pcd.user

    if request.method == 'POST':
        assunto = request.POST.get('assunto', '').strip()
        conteudo = request.POST.get('conteudo', '').strip()
        destinatario_id = request.POST.get('destinatario_id')
        matching_id = request.POST.get('matching_id')
        arquivo = request.FILES.get('arquivo')

        errors = {}

        if not destinatario_id:
            errors['destinatario'] = 'Destinatário é obrigatório'
        if not assunto:
            errors['assunto'] = 'Assunto é obrigatório'
        if not conteudo:
            errors['conteudo'] = 'Conteúdo é obrigatório'

        if errors:
            return render(request, 'mensagens/enviar.html', {
                'errors': errors,
                'data': request.POST,
                'destinatario': destinatario,
                'matching': matching
            })

        destinatario = get_object_or_404(User, id=destinatario_id)
        matching_obj = None
        if matching_id:
            matching_obj = get_object_or_404(Matching, id=matching_id)

        mensagem = Mensagem.objects.create(
            remetente=request.user,
            destinatario=destinatario,
            matching=matching_obj,
            assunto=assunto,
            conteudo=conteudo,
            arquivo=arquivo
        )

        messages.success(request, 'Mensagem enviada com sucesso!')
        return redirect('mensagens')

    return render(request, 'mensagens/enviar.html', {
        'destinatario': destinatario,
        'matching': matching
    })


@login_required
def responder_mensagem(request, mensagem_id):
    """Responde uma mensagem"""
    mensagem_original = get_object_or_404(
        Mensagem,
        Q(remetente=request.user) | Q(destinatario=request.user),
        id=mensagem_id
    )

    # Destinatário da resposta é o remetente da mensagem original
    destinatario = mensagem_original.remetente if mensagem_original.destinatario == request.user else mensagem_original.destinatario

    if request.method == 'POST':
        assunto = f"Re: {mensagem_original.assunto}"
        conteudo = request.POST.get('conteudo', '').strip()
        arquivo = request.FILES.get('arquivo')

        if not conteudo:
            messages.error(request, 'Conteúdo da resposta é obrigatório')
            return render(request, 'mensagens/responder.html', {
                'mensagem_original': mensagem_original,
                'destinatario': destinatario
            })

        Mensagem.objects.create(
            remetente=request.user,
            destinatario=destinatario,
            matching=mensagem_original.matching,
            assunto=assunto,
            conteudo=conteudo,
            arquivo=arquivo
        )

        messages.success(request, 'Resposta enviada com sucesso!')
        return redirect('mensagens')

    return render(request, 'mensagens/responder.html', {
        'mensagem_original': mensagem_original,
        'destinatario': destinatario
    })


# ==================== MATCHING AUTOMATIZADO ====================

@login_required
def processar_matching_vaga(request, vaga_id):
    """Processa matchings automáticos para uma vaga (Médico/Empresa)"""
    if request.user.role not in ['MEDICO', 'EMPRESA', 'ROOT']:
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    vaga = get_object_or_404(Vaga, id=vaga_id)

    # Verifica se é empresa dona da vaga ou médico/root
    if request.user.role == 'EMPRESA' and vaga.empresa.user != request.user:
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    matchings_criados = MatchingService.processar_matchings_para_vaga(vaga)

    messages.success(request, f'{matchings_criados} matchings criados para a vaga "{vaga.nome}"!')
    return redirect('dashboard')


@login_required
def processar_matching_pcd(request):
    """Processa matchings automáticos para o PCD logado"""
    if request.user.role != 'PCD':
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    try:
        pcd_profile = request.user.pcd_profile
    except PCDProfile.DoesNotExist:
        messages.error(request, 'Perfil PCD não encontrado')
        return redirect('dashboard')

    matchings_criados = MatchingService.processar_matchings_para_pcd(pcd_profile)

    messages.success(request, f'{matchings_criados} novas vagas compatíveis encontradas!')
    return redirect('dashboard')


@login_required
def processar_todos_matchings(request):
    """Processa todos os matchings do sistema (ROOT/MEDICO)"""
    if request.user.role not in ['ROOT', 'MEDICO']:
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    total_matchings = MatchingService.processar_todos_matchings()

    messages.success(request, f'{total_matchings} matchings criados no total!')
    return redirect('dashboard')


# ==================== RELATÓRIOS E MÉTRICAS ====================

@login_required
def relatorios_view(request):
    """Visualiza relatórios e métricas (ROOT/MEDICO)"""
    if request.user.role not in ['ROOT', 'MEDICO']:
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    # Lista relatórios existentes
    relatorios = RelatorioMetrica.objects.all()[:20]

    return render(request, 'relatorios/lista.html', {
        'relatorios': relatorios
    })


@login_required
def gerar_relatorio(request):
    """Gera novo relatório (ROOT/MEDICO)"""
    if request.user.role not in ['ROOT', 'MEDICO']:
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    if request.method == 'POST':
        tipo = request.POST.get('tipo', 'MENSAL')
        data_inicio = request.POST.get('data_inicio')
        data_fim = request.POST.get('data_fim')

        # Converte datas se fornecidas
        if data_inicio:
            data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
        if data_fim:
            data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()

        relatorio = RelatorioService.gerar_relatorio(tipo, data_inicio, data_fim)

        messages.success(request, 'Relatório gerado com sucesso!')
        return redirect('relatorio_detalhes', relatorio_id=relatorio.id)

    return render(request, 'relatorios/gerar.html', {
        'tipos': RelatorioMetrica.TIPO_CHOICES
    })


@login_required
def relatorio_detalhes(request, relatorio_id):
    """Visualiza detalhes de um relatório (ROOT/MEDICO)"""
    if request.user.role not in ['ROOT', 'MEDICO']:
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    relatorio = get_object_or_404(RelatorioMetrica, id=relatorio_id)

    return render(request, 'relatorios/detalhes.html', {
        'relatorio': relatorio
    })


# ==================== BUSCA AVANÇADA ====================

@login_required
def busca_avancada_vagas(request):
    """Busca avançada de vagas"""
    filtros = {}

    if request.method == 'GET' and request.GET:
        if request.GET.get('tipo'):
            filtros['tipo'] = request.GET.get('tipo')
        if request.GET.get('modalidade'):
            filtros['modalidade'] = request.GET.get('modalidade')
        if request.GET.get('localidade'):
            filtros['localidade'] = request.GET.get('localidade')
        if request.GET.get('status'):
            filtros['status'] = request.GET.get('status')
        if request.GET.get('acesso_transporte'):
            filtros['acesso_transporte'] = True
        if request.GET.getlist('deficiencias'):
            filtros['deficiencias'] = request.GET.getlist('deficiencias')

        vagas = BuscaAvancadaService.buscar_vagas(filtros)
    else:
        vagas = Vaga.objects.filter(status='ATIVA')

    return render(request, 'busca/vagas.html', {
        'vagas': vagas,
        'tipo_choices': Vaga.TIPO_CHOICES,
        'modalidade_choices': Vaga.MODALIDADE_CHOICES,
        'status_choices': Vaga.STATUS_CHOICES,
        'deficiencia_choices': PCDProfile.DEFICIENCIA_CHOICES,
        'filtros': filtros
    })


@login_required
def busca_avancada_pcds(request):
    """Busca avançada de PCDs (ROOT/MEDICO/EMPRESA)"""
    if request.user.role not in ['ROOT', 'MEDICO', 'EMPRESA']:
        messages.error(request, 'Acesso não permitido')
        return redirect('dashboard')

    filtros = {}

    if request.method == 'GET' and request.GET:
        if request.GET.get('status_medico'):
            filtros['status_medico'] = request.GET.get('status_medico')
        if request.GET.get('cidade'):
            filtros['cidade'] = request.GET.get('cidade')
        if request.GET.get('estado'):
            filtros['estado'] = request.GET.get('estado')
        if request.GET.get('perfil_completo'):
            filtros['perfil_completo'] = True
        if request.GET.getlist('deficiencias'):
            filtros['deficiencias'] = request.GET.getlist('deficiencias')

        pcds = BuscaAvancadaService.buscar_pcds(filtros)
    else:
        pcds = PCDProfile.objects.all()

    return render(request, 'busca/pcds.html', {
        'pcds': pcds,
        'status_choices': PCDProfile.STATUS_CHOICES,
        'deficiencia_choices': PCDProfile.DEFICIENCIA_CHOICES,
        'filtros': filtros
    })


@login_required
def busca_avancada_matchings(request):
    """Busca avançada de matchings"""
    filtros = {}

    if request.method == 'GET' and request.GET:
        if request.GET.get('score_min'):
            filtros['score_min'] = int(request.GET.get('score_min'))
        if request.GET.get('score_max'):
            filtros['score_max'] = int(request.GET.get('score_max'))
        if request.GET.get('notificado'):
            filtros['notificado'] = request.GET.get('notificado') == 'true'

        # Filtros específicos por role
        if request.user.role == 'PCD':
            try:
                filtros['pcd_id'] = request.user.pcd_profile.id
            except:
                pass
        elif request.user.role == 'EMPRESA':
            # Busca matchings das vagas da empresa
            vagas_ids = request.user.empresa_profile.vagas.values_list('id', flat=True)
            matchings = Matching.objects.filter(vaga_id__in=vagas_ids)
        else:
            matchings = BuscaAvancadaService.buscar_matchings(filtros)
    else:
        # Filtro padrão baseado no role
        if request.user.role == 'PCD':
            try:
                matchings = Matching.objects.filter(pcd=request.user.pcd_profile)
            except:
                matchings = Matching.objects.none()
        elif request.user.role == 'EMPRESA':
            vagas_ids = request.user.empresa_profile.vagas.values_list('id', flat=True)
            matchings = Matching.objects.filter(vaga_id__in=vagas_ids)
        else:
            matchings = Matching.objects.all()

    # Aplica filtros se não for empresa (que já foi filtrado acima)
    if request.user.role != 'EMPRESA' and filtros:
        matchings = BuscaAvancadaService.buscar_matchings(filtros)

    return render(request, 'busca/matchings.html', {
        'matchings': matchings,
        'filtros': filtros
    })
