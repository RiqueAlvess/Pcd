# DIAGRAMAS E VISUALIZAÇÕES - ARQUITETURA DO PROJETO

---

## DIAGRAMA 1: FLUXO DE AUTENTICAÇÃO E ROLES

```
┌─────────────────────────────────────────────────────────────────┐
│                    SISTEMA ENQUADRAMENTO PCD                     │
└─────────────────────────────────────────────────────────────────┘

                        ┌─── LOGIN ───┐
                        │   /login/   │
                        └──────┬──────┘
                               │
                      ┌────────┴────────┐
                      │                 │
                ┌─────▼─────┐   ┌──────▼──────┐
                │ Usuario   │   │   Validação │
                │ Django    │   │   Email/Pwd │
                └─────┬─────┘   └──────┬──────┘
                      │                │
                      └────────┬───────┘
                               │
                    ┌──────────▼──────────┐
                    │  Autenticação OK    │
                    └──────────┬──────────┘
                               │
            ┌──────────────────┼──────────────────┐
            │                  │                  │
      ┌─────▼─────┐    ┌──────▼──────┐   ┌──────▼──────┐
      │   ROOT     │    │   MEDICO    │   │   EMPRESA   │
      │  /root.py  │    │ /medico.py  │   │/empresa.py  │
      └─────┬─────┘    └──────┬──────┘   └──────┬──────┘
            │                 │                  │
      ┌─────▼────────────────────────────────────▼─┐
      │              PCD (Default)                  │
      │              /pcd.py                        │
      └──────────────────────────────────────────────┘
```

---

## DIAGRAMA 2: ESTRUTURA DE MODELOS E RELACIONAMENTOS

```
┌─────────────────────────────────────────────────────────────────┐
│                        MODELOS (models.py)                       │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                    USER (Custom)                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │ - username (unique)                              │   │
│  │ - email                                          │   │
│  │ - role: ROOT|MEDICO|EMPRESA|PCD                │   │
│  │ - telefone                                       │   │
│  │ - is_active, is_staff, date_joined             │   │
│  └─────────────────────────────────────────────────┘   │
└──────────────────┬──────────────────────────────────────┘
                   │ OneToOne
       ┌───────────┼───────────┬──────────────┐
       │           │           │              │
       │           │           │              │
  ┌────▼────────┐ ┌─▼──────┐ ┌──▼────────┐ (OneToOne)
  │  PCDProfile │ │Empresa │ │ Profile   │
  │  OneToOne   │ │Profile │ │(opcional) │
  ├─────────────┤ ├────────┤ └───────────┘
  │ - cpf       │ │- cnpj  │
  │ - data_nas  │ │- razao │
  │ - defic     │ │- cnae  │
  │ - endereco  │ │- site  │
  │ - cv_file   │ │- tamanho
  │ - laudo     │ │        │
  │ - status_m  │ │        │
  └────┬────────┘ └───┬────┘
       │              │
       │              │ ForeignKey
       │              │ (related_name='vagas')
       │         ┌────▼──────────────────┐
       │         │       VAGA            │
       │         ├───────────────────────┤
       │         │ - tipo: EMP|CAP       │
       │         │ - nome                │
       │         │ - localidade          │
       │         │ - modalidade          │
       │         │ - elegiveis (JSON)    │
       │         │ - status              │
       │         └────┬──────────────────┘
       │              │ ForeignKey
       │              │ (related_name='matchings')
       │         ┌────▼──────────────────┐
       │         │    MATCHING           │
       │         ├───────────────────────┤
       │         │ - pcd (FK)            │
       │         │ - vaga (FK)           │
       │         │ - score_compatib      │
       │         │ - notificado (BOOL)   │
       │         │ - criado_em           │
       │         └───────────────────────┘
       │
       └──► related_name='matchings'
```

---

## DIAGRAMA 3: FLUXO DE DADOS - CADASTRO PCD

```
┌────────────────────────────────────────────────────────────────┐
│              CADASTRO PCD - FLUXO COMPLETO                      │
└────────────────────────────────────────────────────────────────┘

Usuário acessa /cadastro/pcd/
        │
        ▼
┌──────────────────────────────┐
│  Página Form                 │
│  (cadastro_pcd.html)         │
│                              │
│  Campos:                     │
│  - email                     │
│  - telefone                  │
│  - cpf                       │
│  - data_nascimento           │
│  - deficiencias (múltiplas)  │
│  - senha                     │
└─────────────┬────────────────┘
              │ POST
              ▼
┌──────────────────────────────┐
│  View: cadastro_pcd_view     │
│  (em views.py)               │
└─────────────┬────────────────┘
              │
              ▼
     ┌────────────────┐
     │ Validações:    │
     │ - Email válido │
     │ - CPF único    │
     │ - Senhas conf  │
     │ - Defic sel    │
     └────────┬───────┘
              │
        ┌─────┴─────┐
        │           │
     ❌ │           │ ✅
        │           │
        ▼           ▼
   ┌────────┐  ┌──────────────────────┐
   │Erros?  │  │ Criar:               │
   │Voltar  │  │ 1. User object       │
   │Form    │  │ 2. PCDProfile object │
   └────────┘  │                      │
               │ status='PENDENTE'    │
               └──────────┬───────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │ Redirecion  │
                   │  /login/    │
                   └─────────────┘
```

---

## DIAGRAMA 4: FLUXO DE AVALIAÇÃO MÉDICA

```
┌────────────────────────────────────────────────────────────────┐
│        AVALIAÇÃO MÉDICA - FLUXO DE ENQUADRAMENTO               │
└────────────────────────────────────────────────────────────────┘

Médico faz login (role=MEDICO)
        │
        ▼
┌──────────────────────────┐
│  dashboard_medico()      │
├──────────────────────────┤
│ Mostra:                  │
│ - PCDs Pendentes         │
│ - Vagas Pendentes        │
└────────────┬─────────────┘
             │
             ├─────────┬──────────┐
             │         │          │
             ▼         ▼          ▼
    ┌──────────────┐  ┌────────────────────┐
    │ Avalia PCD   │  │  Avalia Vaga       │
    │ /medico/     │  │  /medico/          │
    │ avaliar-pcd/ │  │  avaliar-vaga/     │
    └──────┬───────┘  └──────┬─────────────┘
           │                 │
           ▼                 ▼
    ┌──────────────┐  ┌──────────────────┐
    │Status:       │  │Define:           │
    │-ENQUADRAVEL  │  │- Deficiências    │
    │-SUGESTIVO    │  │ elegíveis        │
    │-NAO_ENQUAD   │  │(JSON list)       │
    │-NECESSITA_*  │  │                  │
    └──────┬───────┘  └──────┬───────────┘
           │                 │
           ▼                 ▼
    ┌──────────────────────────────────┐
    │ Ambos salvam status atualizado   │
    │ Disparam criação de Matching     │
    └──────────────┬───────────────────┘
                   │
                   ▼
          ┌────────────────────┐
          │ Sistema Interno:   │
          │ Cria Matching      │
          │ (score_compatib=0) │
          │ (notificado=False) │
          └────────────────────┘
```

---

## DIAGRAMA 5: CICLO DE VIDA DA VAGA

```
┌────────────────────────────────────────────────────────────────┐
│              CICLO DE VIDA DA VAGA                              │
└────────────────────────────────────────────────────────────────┘

Empresa acessa /empresa/criar-vaga/
        │
        ▼
┌──────────────────────────────┐
│  Form Criar Vaga             │
│  (criar_vaga.html)           │
├──────────────────────────────┤
│ - tipo (EMPREGO|CAPACITACAO) │
│ - nome                       │
│ - localidade                 │
│ - descricao                  │
│ - modalidade (PRESENCIAL...) │
│ - [campos específicos]       │
└──────────┬───────────────────┘
           │
           ▼
    ┌─────────────────┐
    │ Validação       │
    └─────────┬───────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │  Vaga criada                    │
    │  status='PENDENTE_AVALIACAO'    │
    └─────────┬───────────────────────┘
              │
              ▼ (Médico avalia)
    ┌─────────────────────────────────┐
    │  avaliar_vaga_view              │
    │                                 │
    │  - Define elegíveis             │
    │  - Adiciona observações         │
    │  - Status = 'ATIVA'             │
    └─────────┬───────────────────────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │  Vaga ATIVA                     │
    │  Aparece nos dashboards         │
    │  PCDs podem ver candidatos      │
    └─────────┬───────────────────────┘
              │
              ▼ (Ou ao expirar)
    ┌─────────────────────────────────┐
    │  Status = 'ENCERRADA'           │
    │  (Gestão manual via Admin)      │
    └─────────────────────────────────┘
```

---

## DIAGRAMA 6: SISTEMA DE MATCHING ATUAL

```
┌────────────────────────────────────────────────────────────────┐
│         SISTEMA DE MATCHING (ESTRUTURA ATUAL)                  │
└────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│     Cuando un PCD se evalúa como:       │
│     status_medico = 'ENQUADRAVEL'       │
└─────────────┬───────────────────────────┘
              │
              ▼
┌──────────────────────────────────────────┐
│  Sistema procura vagas ATIVAS com:       │
│  - deficiencias PCD ∈ vaga.elegiveis?   │
└─────────────┬──────────────────────────┘
              │
              ▼ (Se sim)
┌──────────────────────────────────────────┐
│  Criar Matching:                         │
│  - pcd = PCDProfile                      │
│  - vaga = Vaga                           │
│  - score_compatibilidade = 0 (padrão)   │
│  - notificado = False                    │
│  - criado_em = agora                     │
└──────────────────────────────────────────┘

Status ATUAL:
- Matching estruturado ✅
- Score calculado ❌ (sempre = 0)
- Notificações ❌ (flag existe mas sem lógica)
- Automação ❌ (criação só no Admin)
```

---

## DIAGRAMA 7: PROTEÇÃO E AUTORIZAÇÃO

```
┌────────────────────────────────────────────────────────────────┐
│          PADRÃO DE AUTORIZAÇÃO POR ROLE                        │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────┐
│  @login_required                       │
│  def view(request):                    │
│      if request.user.role != 'MEDICO': │
│          messages.error(...)           │
│          return redirect('dashboard')  │
└────────────────────────────────────────┘

Padrão:
1. @login_required - Verifica autenticação
2. request.user.role - Verifica role
3. Se não autorizado → Redireciona
4. Mensagem de erro no Flash

Views Protegidas:
├─ dashboard_view() - Redireciona por role
├─ dashboard_pcd() - Apenas PCD
├─ dashboard_empresa() - Apenas EMPRESA
├─ dashboard_medico() - Apenas MEDICO
├─ dashboard_root() - Apenas ROOT
├─ completar_perfil_pcd_view() - Apenas PCD
├─ criar_vaga_view() - Apenas EMPRESA
├─ avaliar_pcd_view() - Apenas MEDICO
└─ avaliar_vaga_view() - Apenas MEDICO
```

---

## DIAGRAMA 8: ESTRUTURA DE TEMPLATES

```
┌────────────────────────────────────────────────────────────────┐
│              HIERARQUIA DE TEMPLATES                            │
└────────────────────────────────────────────────────────────────┘

                       base.html
                      (herança)
                          ▲
            ┌─────────────┼─────────────┐
            │             │             │
    ┌───────▼───────┐ ┌──▼──┐ ┌───────▼────────┐
    │ Páginas       │ │Form │ │  Dashboards    │
    │ Públicas      │ │HTML │ │                │
    ├───────────────┤ └─────┘ ├────────────────┤
    │- index        │ ┌──────┐│- pcd.html      │
    │- login        │ │Compo-││- empresa.html  │
    │- cadastro_pcd │ │nentes││- medico.html   │
    │- cadastro_empr│ │HTML  ││- root.html     │
    │- completar_pe │ └──────┘└────────────────┘
    └───────────────┘

Reutilização:
- base.html: Navbar, Footer, Messages
- Todos herdam de base.html
- Tailwind CSS via CDN
- Sem includes/components reutilizáveis
```

---

## DIAGRAMA 9: PIPELINE DE DADOS - REQUEST/RESPONSE

```
┌────────────────────────────────────────────────────────────────┐
│            FLUXO REQUEST/RESPONSE DO DJANGO                     │
└────────────────────────────────────────────────────────────────┘

Usuário
    │
    ▼
┌────────────────────────────┐
│  URL Router                │
│  (pcd_project/urls.py)     │
└────────┬───────────────────┘
         │
         ▼
┌────────────────────────────┐
│  Middleware                │
│  1. Security               │
│  2. Sessions               │
│  3. Auth                   │
│  4. CSRF                   │
│  5. Messages               │
└────────┬───────────────────┘
         │
         ▼
┌────────────────────────────┐
│  View (core/views.py)      │
│  1. Recebe request         │
│  2. Lógica de negócio      │
│  3. Validação manual       │
│  4. QuerySets ORM          │
│  5. render() ou redirect() │
└────────┬───────────────────┘
         │
         ▼
┌────────────────────────────┐
│  Template Render           │
│  (Jinja2)                  │
│  - Contexto                │
│  - HTML gerado             │
└────────┬───────────────────┘
         │
         ▼
┌────────────────────────────┐
│  Response                  │
│  - Status 200/302/404/403  │
│  - Headers                 │
│  - Body (HTML)             │
└────────┬───────────────────┘
         │
         ▼
      Browser
```

---

## DIAGRAMA 10: ESTADO ATUAL DO TODO

```
┌────────────────────────────────────────────────────────────────┐
│              ROADMAP - PRÓXIMOS PASSOS (README)                │
└────────────────────────────────────────────────────────────────┘

IMPLEMENTADO (VERDE)
  ✅ Autenticação com roles
  ✅ Modelos de dados completos
  ✅ CRUD via Django Admin
  ✅ Views com validação manual
  ✅ Templates com Tailwind
  ✅ Sistema matching estrutura

EM DESENVOLVIMENTO (AMARELO)
  🔄 Sistema de Enquadramento PCD
  🔄 Notificações automáticas

A IMPLEMENTAR (VERMELHO)
  ❌ Algoritmo matching automatizado
  ❌ Relatórios e métricas
  ❌ Filtros avançados busca
  ❌ Sistema mensagens (PCD/Empresa)
  ❌ API REST
  ❌ Testes automatizados
  ❌ OAuth/SSO
```

---

## DIAGRAMA 11: TECNOLOGIAS - STACK

```
┌────────────────────────────────────────────────────────────────┐
│                    TECHNOLOGY STACK                             │
└────────────────────────────────────────────────────────────────┘

BACKEND
  ├─ Django 5.2.8 (Framework)
  │  ├─ Django Auth (Autenticação)
  │  ├─ Django ORM (Banco de dados)
  │  ├─ Django Admin (Gerenciamento)
  │  ├─ Django Signals (Pode ser usado)
  │  └─ Django Templates (Rendering)
  │
  ├─ Python 3.x
  ├─ SQLite (Desenvolvimento)
  └─ asgiref, sqlparse (Dependências)

FRONTEND
  ├─ HTML5 Puro
  ├─ Tailwind CSS (Via CDN)
  ├─ JavaScript (Nenhum atualmente)
  └─ Jinja2 Templates (Django)

DEPLOYMENT
  ├─ WSGI/ASGI pronto
  ├─ Media upload suportado
  ├─ Static files (Tailwind CDN)
  └─ Debug=True em dev

MISSING
  ├─ Email backend (não configurado)
  ├─ Cache (não implementado)
  ├─ Task queue (Celery, etc)
  ├─ WebSockets (real-time)
  └─ Testing framework
```

