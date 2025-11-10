from django.db.models import Q, Count
from datetime import datetime, timedelta
from .models import PCDProfile, Vaga, Matching, RelatorioMetrica, User


class MatchingService:
    """Serviço para criação e gerenciamento de matchings automáticos"""

    @staticmethod
    def calcular_score_compatibilidade(pcd_profile, vaga):
        """
        Calcula score de compatibilidade entre PCD e Vaga
        Score baseado em:
        - Compatibilidade de deficiências (peso 60%)
        - Perfil completo (peso 20%)
        - Status de enquadramento (peso 20%)
        """
        score = 0

        # 1. Compatibilidade de deficiências (0-60 pontos)
        if not vaga.elegiveis:
            # Se vaga não tem elegíveis definidos, assume compatibilidade média
            score += 30
        else:
            deficiencias_pcd = set(pcd_profile.deficiencias or [])
            elegiveis_vaga = set(vaga.elegiveis)

            if deficiencias_pcd and elegiveis_vaga:
                # Verifica interseção entre deficiências do PCD e elegíveis da vaga
                compatibilidade = deficiencias_pcd.intersection(elegiveis_vaga)
                if compatibilidade:
                    # Score proporcional à quantidade de deficiências compatíveis
                    percentual = len(compatibilidade) / len(deficiencias_pcd)
                    score += int(60 * percentual)

        # 2. Perfil completo (0-20 pontos)
        if pcd_profile.perfil_completo:
            score += 20

        # 3. Status de enquadramento (0-20 pontos)
        status_scores = {
            'ENQUADRAVEL': 20,
            'SUGESTIVO': 15,
            'NECESSITA_AVALIACAO': 10,
            'NECESSITA_LAUDO': 5,
            'PENDENTE': 5,
            'NAO_ENQUADRAVEL': 0,
        }
        score += status_scores.get(pcd_profile.status_medico, 0)

        return min(score, 100)  # Garante que score máximo é 100

    @staticmethod
    def processar_matchings_para_vaga(vaga):
        """
        Processa matchings automáticos para uma vaga específica
        Retorna número de matchings criados
        """
        if vaga.status not in ['APROVADA', 'ATIVA']:
            return 0

        # Busca PCDs elegíveis
        pcds = PCDProfile.objects.filter(
            status_medico__in=['ENQUADRAVEL', 'SUGESTIVO', 'NECESSITA_AVALIACAO']
        ).exclude(
            matchings__vaga=vaga  # Exclui PCDs que já têm matching com esta vaga
        )

        matchings_criados = 0
        for pcd in pcds:
            score = MatchingService.calcular_score_compatibilidade(pcd, vaga)

            # Cria matching apenas se score >= 40%
            if score >= 40:
                Matching.objects.create(
                    pcd=pcd,
                    vaga=vaga,
                    score_compatibilidade=score
                )
                matchings_criados += 1

        return matchings_criados

    @staticmethod
    def processar_matchings_para_pcd(pcd_profile):
        """
        Processa matchings automáticos para um PCD específico
        Retorna número de matchings criados
        """
        if pcd_profile.status_medico not in ['ENQUADRAVEL', 'SUGESTIVO', 'NECESSITA_AVALIACAO']:
            return 0

        # Busca vagas ativas
        vagas = Vaga.objects.filter(
            status__in=['APROVADA', 'ATIVA']
        ).exclude(
            matchings__pcd=pcd_profile  # Exclui vagas que já têm matching com este PCD
        )

        matchings_criados = 0
        for vaga in vagas:
            score = MatchingService.calcular_score_compatibilidade(pcd_profile, vaga)

            # Cria matching apenas se score >= 40%
            if score >= 40:
                Matching.objects.create(
                    pcd=pcd_profile,
                    vaga=vaga,
                    score_compatibilidade=score
                )
                matchings_criados += 1

        return matchings_criados

    @staticmethod
    def processar_todos_matchings():
        """
        Processa matchings para todos os PCDs e vagas elegíveis
        Retorna total de matchings criados
        """
        total_matchings = 0

        # Processa vagas ativas
        vagas_ativas = Vaga.objects.filter(status__in=['APROVADA', 'ATIVA'])
        for vaga in vagas_ativas:
            total_matchings += MatchingService.processar_matchings_para_vaga(vaga)

        return total_matchings


class RelatorioService:
    """Serviço para geração de relatórios e métricas"""

    @staticmethod
    def gerar_relatorio(tipo='MENSAL', data_inicio=None, data_fim=None):
        """
        Gera relatório de métricas para o período especificado
        """
        if not data_fim:
            data_fim = datetime.now().date()

        if not data_inicio:
            if tipo == 'DIARIO':
                data_inicio = data_fim
            elif tipo == 'SEMANAL':
                data_inicio = data_fim - timedelta(days=7)
            elif tipo == 'MENSAL':
                data_inicio = data_fim - timedelta(days=30)
            elif tipo == 'ANUAL':
                data_inicio = data_fim - timedelta(days=365)

        # Métricas gerais
        total_pcds = PCDProfile.objects.filter(
            criado_em__lte=data_fim
        ).count()

        total_empresas = User.objects.filter(
            role='EMPRESA',
            date_joined__lte=data_fim
        ).count()

        total_vagas = Vaga.objects.filter(
            criado_em__range=[data_inicio, data_fim]
        ).count()

        total_matchings = Matching.objects.filter(
            criado_em__range=[data_inicio, data_fim]
        ).count()

        from .models import Mensagem
        total_mensagens = Mensagem.objects.filter(
            criado_em__range=[data_inicio, data_fim]
        ).count()

        # Métricas de status
        pcds_enquadraveis = PCDProfile.objects.filter(
            status_medico='ENQUADRAVEL',
            criado_em__lte=data_fim
        ).count()

        vagas_ativas = Vaga.objects.filter(
            status='ATIVA',
            criado_em__lte=data_fim
        ).count()

        matchings_notificados = Matching.objects.filter(
            notificado=True,
            criado_em__range=[data_inicio, data_fim]
        ).count()

        # Métricas por deficiência
        metricas_deficiencias = {}
        for choice in PCDProfile.DEFICIENCIA_CHOICES:
            codigo, nome = choice
            count = PCDProfile.objects.filter(
                deficiencias__contains=[codigo]
            ).count()
            metricas_deficiencias[nome] = count

        # Taxas
        taxa_matching = (total_matchings / total_pcds * 100) if total_pcds > 0 else 0

        from .models import Mensagem
        mensagens_lidas = Mensagem.objects.filter(
            criado_em__range=[data_inicio, data_fim],
            lida=True
        ).count()
        taxa_resposta_mensagens = (mensagens_lidas / total_mensagens * 100) if total_mensagens > 0 else 0

        # Cria relatório
        relatorio = RelatorioMetrica.objects.create(
            tipo=tipo,
            data_inicio=data_inicio,
            data_fim=data_fim,
            total_pcds=total_pcds,
            total_empresas=total_empresas,
            total_vagas=total_vagas,
            total_matchings=total_matchings,
            total_mensagens=total_mensagens,
            pcds_enquadraveis=pcds_enquadraveis,
            vagas_ativas=vagas_ativas,
            matchings_notificados=matchings_notificados,
            metricas_deficiencias=metricas_deficiencias,
            taxa_matching=round(taxa_matching, 2),
            taxa_resposta_mensagens=round(taxa_resposta_mensagens, 2)
        )

        return relatorio


class BuscaAvancadaService:
    """Serviço para busca avançada com filtros"""

    @staticmethod
    def buscar_vagas(filtros=None):
        """
        Busca vagas com filtros avançados
        Filtros disponíveis:
        - tipo: EMPREGO ou CAPACITACAO
        - modalidade: PRESENCIAL, REMOTO, HIBRIDO
        - localidade: string de busca
        - status: status da vaga
        - deficiencias: lista de deficiências elegíveis
        - empresa_id: ID da empresa
        """
        queryset = Vaga.objects.all()

        if not filtros:
            return queryset

        if 'tipo' in filtros and filtros['tipo']:
            queryset = queryset.filter(tipo=filtros['tipo'])

        if 'modalidade' in filtros and filtros['modalidade']:
            queryset = queryset.filter(modalidade=filtros['modalidade'])

        if 'localidade' in filtros and filtros['localidade']:
            queryset = queryset.filter(
                Q(localidade__icontains=filtros['localidade']) |
                Q(endereco_completo__icontains=filtros['localidade'])
            )

        if 'status' in filtros and filtros['status']:
            queryset = queryset.filter(status=filtros['status'])

        if 'deficiencias' in filtros and filtros['deficiencias']:
            for deficiencia in filtros['deficiencias']:
                queryset = queryset.filter(elegiveis__contains=[deficiencia])

        if 'empresa_id' in filtros and filtros['empresa_id']:
            queryset = queryset.filter(empresa_id=filtros['empresa_id'])

        if 'acesso_transporte' in filtros:
            queryset = queryset.filter(acesso_transporte=filtros['acesso_transporte'])

        return queryset.distinct()

    @staticmethod
    def buscar_pcds(filtros=None):
        """
        Busca PCDs com filtros avançados
        Filtros disponíveis:
        - status_medico: status de enquadramento
        - deficiencias: lista de deficiências
        - perfil_completo: boolean
        - cidade: string de busca
        - estado: sigla do estado
        """
        queryset = PCDProfile.objects.all()

        if not filtros:
            return queryset

        if 'status_medico' in filtros and filtros['status_medico']:
            queryset = queryset.filter(status_medico=filtros['status_medico'])

        if 'deficiencias' in filtros and filtros['deficiencias']:
            for deficiencia in filtros['deficiencias']:
                queryset = queryset.filter(deficiencias__contains=[deficiencia])

        if 'perfil_completo' in filtros:
            queryset = queryset.filter(perfil_completo=filtros['perfil_completo'])

        if 'cidade' in filtros and filtros['cidade']:
            queryset = queryset.filter(endereco_cidade__icontains=filtros['cidade'])

        if 'estado' in filtros and filtros['estado']:
            queryset = queryset.filter(endereco_estado=filtros['estado'])

        return queryset.distinct()

    @staticmethod
    def buscar_matchings(filtros=None):
        """
        Busca matchings com filtros avançados
        Filtros disponíveis:
        - pcd_id: ID do PCD
        - vaga_id: ID da vaga
        - score_min: score mínimo
        - score_max: score máximo
        - notificado: boolean
        """
        queryset = Matching.objects.select_related('pcd', 'vaga', 'pcd__user', 'vaga__empresa')

        if not filtros:
            return queryset

        if 'pcd_id' in filtros and filtros['pcd_id']:
            queryset = queryset.filter(pcd_id=filtros['pcd_id'])

        if 'vaga_id' in filtros and filtros['vaga_id']:
            queryset = queryset.filter(vaga_id=filtros['vaga_id'])

        if 'score_min' in filtros and filtros['score_min']:
            queryset = queryset.filter(score_compatibilidade__gte=filtros['score_min'])

        if 'score_max' in filtros and filtros['score_max']:
            queryset = queryset.filter(score_compatibilidade__lte=filtros['score_max'])

        if 'notificado' in filtros:
            queryset = queryset.filter(notificado=filtros['notificado'])

        return queryset
