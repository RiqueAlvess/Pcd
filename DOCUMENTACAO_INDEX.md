# ÍNDICE DE DOCUMENTAÇÃO - EXPLORAÇÃO DA ARQUITETURA

Documentação completa da estrutura do projeto Django Enquadramento PCD, gerada em 10 de Novembro de 2025.

---

## ARQUIVOS DE DOCUMENTAÇÃO

### 1. **RESUMO_EXECUTIVO.md** (8.1 KB)
**Início recomendado para compreensão rápida**

- Resumo dos 8 pontos-chave do projeto
- Descrição do monolitismo puro
- Sistema de notificações (status crítico)
- Validação de dados
- Estrutura de deficiências em JSON
- Fluxo de vida do sistema
- Estatísticas de código
- Próximos passos recomendados
- FAQ
- Checklist de compreensão

**Tempo de leitura**: 15 minutos

---

### 2. **ARQUITETURA_DETALHADA.md** (15 KB)
**Leitura completa e aprofundada**

13 seções detalhadas:
1. Visão geral do projeto
2. Estrutura de aplicações (apps)
3. Modelos de dados (5 modelos com campos completos)
4. Views e rotas (14 views / 11 rotas)
5. Estrutura de templates (13 HTML)
6. Sistema de notificações e mensagens
7. Padrão de organização de arquivos
8. Configurações importantes (settings.py)
9. Fluxos principais de negócio
10. Responsabilidades por role
11. Fatos importantes (implementado vs não implementado)
12. Dependências do projeto
13. Conclusão

**Tempo de leitura**: 45-60 minutos

---

### 3. **DIAGRAMAS.md** (25 KB)
**Visualizações ASCII dos fluxos e estruturas**

11 diagramas inclusos:
1. Fluxo de Autenticação
2. Estrutura de Modelos e Relacionamentos
3. Fluxo de Dados - Cadastro PCD
4. Fluxo de Avaliação Médica
5. Ciclo de Vida da Vaga
6. Sistema de Matching Atual
7. Proteção e Autorização
8. Hierarquia de Templates
9. Pipeline Request/Response
10. Estado do TODO (Roadmap)
11. Technology Stack

**Uso**: Referência visual durante o desenvolvimento

---

### 4. **README.md** (Original)
Documentação original do projeto com:
- Instalação e execução
- Credenciais de acesso
- Funcionalidades por perfil
- Fluxo de funcionamento
- Modelos de dados (resumo)
- Princípios de desenvolvimento
- URLs principais

---

## COMO USAR ESTA DOCUMENTAÇÃO

### Cenário 1: Compreender rapidamente o projeto
1. Leia: **RESUMO_EXECUTIVO.md** (15 min)
2. Visualize: **DIAGRAMAS.md** - Diagramas 1, 2 e 7 (5 min)
3. Total: ~20 minutos

### Cenário 2: Aprofundar em um aspecto específico
- Notificações: RESUMO_EXECUTIVO.md + ARQUITETURA_DETALHADA.md seção 6
- Modelos: ARQUITETURA_DETALHADA.md seção 3 + DIAGRAMAS.md diagrama 2
- Views: ARQUITETURA_DETALHADA.md seção 4 + DIAGRAMAS.md diagramas 3-5
- Matching: ARQUITETURA_DETALHADA.md seção 9 + DIAGRAMAS.md diagrama 6

### Cenário 3: Implementar uma nova feature
1. Leia RESUMO_EXECUTIVO.md - seção "Próximos Passos"
2. Examine ARQUITETURA_DETALHADA.md - seção "Responsabilidades por Role"
3. Veja DIAGRAMAS.md - diagrama relevante
4. Estude o código em: `/home/user/Pcd/core/`

### Cenário 4: Entender um modelo ou view específico
1. Encontre em ARQUITETURA_DETALHADA.md seção 3 ou 4
2. Veja relacionamento em DIAGRAMAS.md diagrama 2
3. Procure arquivo correspondente em `/home/user/Pcd/core/`

---

## MAPA MENTAL DO PROJETO

```
┌─ ENQUADRAMENTO PCD (Monolítico)
│
├─ 1 APP: core
│  ├─ 5 MODELOS
│  │  ├─ User (Custom, 4 roles)
│  │  ├─ PCDProfile
│  │  ├─ EmpresaProfile
│  │  ├─ Vaga
│  │  └─ Matching
│  │
│  ├─ 14 VIEWS
│  │  ├─ Públicas (4)
│  │  ├─ Autenticadas (2)
│  │  ├─ Por role (8)
│  │  └─ Dashboards (4 específicos)
│  │
│  ├─ 11 ROTAS
│  ├─ 13 TEMPLATES
│  └─ ADMIN CUSTOMIZADO
│
├─ AUTENTICAÇÃO
│  └─ 4 Roles: ROOT, MEDICO, EMPRESA, PCD
│
├─ DEFICIÊNCIAS (JSON)
│  └─ 13 Tipos categorizados
│
├─ SISTEMA DE MATCHING
│  ├─ Estrutura: Completa
│  ├─ Score: Não implementado (sempre = 0)
│  └─ Notificações: Flag existe, mas sem implementação
│
├─ NOTIFICAÇÕES ⚠️ [CRÍTICO]
│  ├─ Django Messages: Implementado
│  ├─ Email: Não implementado
│  ├─ Automático: Não implementado
│  └─ Histórico: Não implementado
│
├─ FRONTEND
│  ├─ HTML5
│  ├─ Tailwind CSS (CDN)
│  └─ Sem JavaScript
│
└─ BACKEND
   ├─ Django 5.2.8
   ├─ SQLite (dev)
   ├─ ORM Django
   └─ 3 dependências pip
```

---

## ARQUIVOS-CHAVE DO PROJETO

| Arquivo | Linhas | Descrição |
|---------|--------|-----------|
| `/home/user/Pcd/core/models.py` | 170 | 5 modelos principais |
| `/home/user/Pcd/core/views.py` | 547 | 14 views com lógica |
| `/home/user/Pcd/core/admin.py` | 132 | Admin customizado |
| `/home/user/Pcd/pcd_project/settings.py` | 137 | Configurações |
| `/home/user/Pcd/pcd_project/urls.py` | 46 | Roteamento |
| `/home/user/Pcd/core/templates/base.html` | 51 | Template base |
| `/home/user/Pcd/core/templates/*.html` | ~200 | 12 templates específicos |
| `/home/user/Pcd/requirements.txt` | 4 | Dependências |

---

## QUESTÕES-CHAVE RESPONDIDAS

### Quais apps existem e suas responsabilidades?
**Resposta**: 1 app único (`core`) que centraliza modelos, views, templates, admin e lógica.
- Veja: RESUMO_EXECUTIVO.md, seção "Monolitismo Puro"
- Veja: ARQUITETURA_DETALHADA.md, seção 2

### Quais modelos existem (especialmente PCDs, empresas, vagas)?
**Resposta**: 5 modelos: User (Custom), PCDProfile, EmpresaProfile, Vaga, Matching.
- Veja: ARQUITETURA_DETALHADA.md, seção 3
- Veja: DIAGRAMAS.md, diagrama 2

### Qual a estrutura de views e URLs?
**Resposta**: 14 views, 11 rotas, validação manual sem forms.py, 4 dashboards específicos por role.
- Veja: ARQUITETURA_DETALHADA.md, seção 4
- Veja: DIAGRAMAS.md, diagrama 7

### Existe algum sistema de notificações?
**Resposta**: Existe campo `notificado` em Matching e Django Messages Framework, mas SEM implementação de envio automático de emails.
- Veja: RESUMO_EXECUTIVO.md, seção "Sistema de Notificações"
- Veja: ARQUITETURA_DETALHADA.md, seção 6
- Veja: DIAGRAMAS.md, diagrama 6

### Qual o padrão de organização dos arquivos?
**Resposta**: Monolítico minimalista com 1 app, validação manual, templates simples, sem modularização por domínio.
- Veja: RESUMO_EXECUTIVO.md, seção "Padrão de Organização"
- Veja: ARQUITETURA_DETALHADA.md, seção 7

---

## PRÓXIMAS AÇÕES RECOMENDADAS

### Curto prazo (1-2 semanas):
1. Ler RESUMO_EXECUTIVO.md completo
2. Examinar ARQUITETURA_DETALHADA.md seção 6 (notificações)
3. Implementar notificações por email (Django Signals)

### Médio prazo (2-4 semanas):
4. Expandir validação com Django Forms
5. Implementar algoritmo de matching com score real
6. Adicionar sistema de histórico de notificações

### Longo prazo (1+ mês):
7. Refatorar em múltiplos apps
8. Adicionar API REST
9. Implementar testes automatizados
10. Otimizar para produção

---

## CONTATO E SUPORTE

Para dúvidas sobre a arquitetura:
1. Consulte os 3 documentos de arquitetura
2. Visualize os diagramas
3. Examine o código em `/home/user/Pcd/core/`
4. Leia a documentação oficial do Django: https://docs.djangoproject.com/

---

## VERSÃO DA DOCUMENTAÇÃO

- **Data**: 10 de Novembro de 2025
- **Projeto**: Enquadramento PCD
- **Framework**: Django 5.2.8
- **Python**: 3.x
- **Banco**: SQLite
- **Status**: Exploração concluída

---

**Documentação completa gerada com sucesso!**

