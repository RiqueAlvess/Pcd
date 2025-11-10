# ARQUITETURA DO PROJETO DJANGO - ENQUADRAMENTO PCD

## 1. VISÃO GERAL DO PROJETO

**Nome**: Sistema de Enquadramento PCD
**Descrição**: Plataforma Django monolítica para intermediação entre Pessoas com Deficiência (PCDs), empresas contratantes/capacitadoras e equipe médica especializada.

**Características Principais**:
- Arquitetura monolítica e minimalista
- Sem uso de `forms.py` - validação manual via `request.POST`
- HTML5 + Tailwind CSS via CDN
- Banco de dados SQLite (desenvolvimento)
- Django 5.2.8
- Configuração em Português Brasileiro (pt-BR)
- Timezone: America/Sao_Paulo

---

## 2. ESTRUTURA DE APLICAÇÕES (APPS)

### Único App: `core`

O projeto possui apenas **1 app Django principal** chamado `core` que centraliza toda a lógica de negócio:

```
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",  # ← App monolítico único
]
```

**Responsabilidade do app `core`**:
- Modelos de usuários (User, PCDProfile, EmpresaProfile, Vaga, Matching)
- Toda lógica de views (sem formulários)
- Toda estrutura de templates
- Configuração do Django Admin
- Gerenciamento de autenticação e autorização
- Sistema de matching entre PCDs e vagas

---

## 3. MODELOS DE DADOS (Models)

### 3.1 User (Custom User Model)

Estende `AbstractUser` com campos adicionais:

```python
class User(AbstractUser):
    ROLE_CHOICES = [
        ('ROOT', 'Root'),
        ('MEDICO', 'Médico'),
        ('EMPRESA', 'Empresa'),
        ('PCD', 'PCD'),
    ]
    
    role = CharField(max_length=10, choices=ROLE_CHOICES, default='PCD')
    telefone = CharField(max_length=20, blank=True)
```

**Roles disponíveis**:
1. **ROOT**: Administrador do sistema - acesso total
2. **MEDICO**: Equipe médica - avalia PCDs e vagas
3. **EMPRESA**: Empresas contratantes/capacitadoras
4. **PCD**: Pessoas com Deficiência

---

### 3.2 PCDProfile

Perfil completo de uma Pessoa com Deficiência.

**Campos principais**:
- **Dados Cadastrais**:
  - `cpf` (CharField, único)
  - `data_nascimento` (DateField)
  - `deficiencias` (JSONField) - lista de deficiências selecionadas

- **Dados Complementares**:
  - `nome_completo`, `nome_mae`
  - Endereço completo (rua, número, bairro, cidade, estado, CEP)
  - `formacao_academica` (TextField)
  - `experiencia_profissional` (TextField)

- **Documentos**:
  - `cv_file` (FileField) - upload de CV
  - `laudo_file` (FileField) - upload de laudo médico

- **Status Médico**:
  - Status: PENDENTE, ENQUADRAVEL, SUGESTIVO, NAO_ENQUADRAVEL, NECESSITA_AVALIACAO, NECESSITA_LAUDO
  - `observacoes_medico` (TextField)
  - `perfil_completo` (BooleanField)

- **Timestamps**:
  - `criado_em` (auto_now_add)
  - `atualizado_em` (auto_now)

**Tipos de Deficiência Suportadas**:
- Física/Motora (Membros Superiores, Inferiores, Tronco, Cadeirante, Fala, Ostomias)
- Auditiva
- Visual (Bilateral, Monocular)
- Intelectual/Psicossocial (Leve, Moderada, Alta)
- Múltipla

**Relacionamento**: OneToOne com User (`related_name='pcd_profile'`)

---

### 3.3 EmpresaProfile

Perfil de uma empresa contratante ou capacitadora.

**Campos**:
- `cnpj` (CharField, único)
- `razao_social` (CharField)
- `cnae_principal` (CharField) - classificação fiscal
- `tamanho_empresa` (CharField) - choices: 1-10, 11-50, 51-200, 200+
- `site` (URLField)
- `telefone_secundario` (CharField)
- `criado_em`, `atualizado_em` (timestamps)

**Relacionamento**: OneToOne com User (`related_name='empresa_profile'`)

---

### 3.4 Vaga

Vagas de emprego ou capacitação criadas por empresas.

**Campos principais**:
- **Tipo**:
  - `tipo`: EMPREGO ou CAPACITACAO
  - `modalidade`: PRESENCIAL, REMOTO ou HIBRIDO
  - `acesso_transporte`: Boolean

- **Descrição**:
  - `nome` (CharField)
  - `localidade` (CharField)
  - `endereco_completo` (TextField)
  - `descricao` (TextField)

- **Específico para Capacitação**:
  - `escopo_aprendizagem` (TextField)
  - `numero_vagas` (IntegerField)
  - `duracao_prevista` (CharField)

- **Status Médico**:
  - Status: PENDENTE_AVALIACAO, APROVADA, ATIVA, ENCERRADA
  - `elegiveis` (JSONField) - lista de deficiências elegíveis
  - `observacoes_medico` (TextField)

- **Timestamps**:
  - `criado_em`, `atualizado_em`

**Relacionamento**: ForeignKey para EmpresaProfile (`related_name='vagas'`)

---

### 3.5 Matching

Registro de matching entre PCD e Vaga.

**Campos**:
- `pcd` (ForeignKey para PCDProfile)
- `vaga` (ForeignKey para Vaga)
- `score_compatibilidade` (IntegerField)
- `notificado` (BooleanField) - flag para controle de notificações
- `criado_em` (auto_now_add)

**Constraints**:
- Unique together: ['pcd', 'vaga']
- Ordering: `-score_compatibilidade`, `-criado_em`

---

## 4. VIEWS E ESTRUTURA DE ROTAS

### 4.1 URLs Configuradas

**Arquivo**: `/home/user/Pcd/pcd_project/urls.py`

```
ROTA                              | VIEW                      | ACESSO
==========================================================================================
/                                 | index_view                | Público
/cadastro/pcd/                    | cadastro_pcd_view         | Público
/cadastro/empresa/                | cadastro_empresa_view     | Público
/login/                           | login_view                | Público
/logout/                          | logout_view               | Autenticado
/dashboard/                       | dashboard_view            | Autenticado (redireciona)
/pcd/completar-perfil/            | completar_perfil_pcd_view | PCD autenticado
/empresa/criar-vaga/              | criar_vaga_view           | Empresa autenticada
/medico/avaliar-pcd/<id>/         | avaliar_pcd_view          | Médico autenticado
/medico/avaliar-vaga/<id>/        | avaliar_vaga_view         | Médico autenticado
/admin/                           | Django Admin              | Superusuário
```

### 4.2 Estrutura de Views

**Total de views**: 10 funções de view

#### Views Públicas:
1. **index_view()** - Página inicial
2. **cadastro_pcd_view()** - Cadastro de PCD (POST com validação manual)
3. **cadastro_empresa_view()** - Cadastro de Empresa (POST com validação manual)
4. **login_view()** - Login único para todos os roles

#### Views Autenticadas - Dashboard:
5. **logout_view()** - Logout
6. **dashboard_view()** - Redireciona baseado no role do usuário
7. **dashboard_pcd()** - Dashboard específico para PCD
8. **dashboard_empresa()** - Dashboard para Empresa
9. **dashboard_medico()** - Dashboard para Médico
10. **dashboard_root()** - Dashboard para Administrador (ROOT)

#### Views Específicas:
11. **completar_perfil_pcd_view()** - Completação de perfil PCD
12. **criar_vaga_view()** - Criação de vagas por empresa
13. **avaliar_pcd_view()** - Avaliação de PCD por médico
14. **avaliar_vaga_view()** - Avaliação de vaga e definição de deficiências elegíveis

### 4.3 Padrão de Validação

**Sem forms.py** - Validação manual em cada view:

```python
errors = {}

# Validações
if not email or '@' not in email:
    errors['email'] = 'Email válido é obrigatório'
# ... mais validações

if errors:
    return render(request, 'template.html', {
        'errors': errors,
        'data': request.POST,
    })
```

---

## 5. ESTRUTURA DE TEMPLATES

**Diretório**: `/home/user/Pcd/core/templates/`

### Templates Base:
- `base.html` - Template base com navegação, mensagens e footer

### Páginas Públicas:
- `index.html` - Página inicial
- `login.html` - Login
- `cadastro_pcd.html` - Cadastro PCD
- `cadastro_empresa.html` - Cadastro Empresa
- `completar_perfil_pcd.html` - Complementação de perfil
- `criar_vaga.html` - Criação de vaga

### Páginas de Avaliação:
- `avaliar_pcd.html` - Avaliação de PCD (médico)
- `avaliar_vaga.html` - Avaliação de vaga (médico)

### Dashboards:
- `dashboard/pcd.html` - Dashboard para PCD
- `dashboard/empresa.html` - Dashboard para Empresa
- `dashboard/medico.html` - Dashboard para Médico
- `dashboard/root.html` - Dashboard para Administrador

### Tecnologias de Frontend:
- **HTML5** puro
- **Tailwind CSS** via CDN (https://cdn.tailwindcss.com)
- **Sem JavaScript** adicional (Python puro)

---

## 6. SISTEMA DE NOTIFICAÇÕES E MENSAGENS

### Status ATUAL: **MÍNIMO - EM DESENVOLVIMENTO**

**Análise das notificações existentes**:

1. **Sistema de Mensagens Django (Django Messages Framework)**:
   - Integrado em `base.html`
   - Usado em todas as views para feedback ao usuário
   - Tipos: success, error, info
   - Exibição inline com Tailwind CSS

2. **Flag de Notificação no Matching**:
   - Campo `notificado` em Matching (BooleanField)
   - Atualmente apenas um flag de controle
   - **NÃO há lógica de envio de notificações automáticas**

3. **Em Django Admin**:
   - Campo `notificado` visível na lista de Matching
   - Pode ser filtrado

### **O QUE FALTA**:
- [ ] Sistema de notificações por email
- [ ] Sistema de notificações em-tempo real
- [ ] Envio automático quando matching é criado
- [ ] Template de emails
- [ ] Gerenciamento de preferências de notificação
- [ ] Histórico de notificações

---

## 7. PADRÃO DE ORGANIZAÇÃO DE ARQUIVOS

### Estrutura Geral:

```
/home/user/Pcd/
├── manage.py                          # Django CLI
├── requirements.txt                   # Dependências
├── README.md                          # Documentação
│
├── pcd_project/                       # Configurações do projeto
│   ├── __init__.py
│   ├── settings.py                    # Configurações Django
│   ├── urls.py                        # Roteamento principal
│   ├── asgi.py                        # ASGI (async)
│   └── wsgi.py                        # WSGI (produção)
│
└── core/                              # App único monolítico
    ├── __init__.py
    ├── apps.py                        # Configuração do app
    ├── models.py                      # Modelos (170 linhas)
    ├── views.py                       # Views (547 linhas)
    ├── admin.py                       # Configuração Admin (132 linhas)
    ├── tests.py                       # Testes (vazio)
    │
    ├── migrations/
    │   ├── __init__.py
    │   └── 0001_initial.py            # Migrations iniciais
    │
    └── templates/                     # Templates HTML
        ├── base.html                  # Template base
        ├── index.html
        ├── login.html
        ├── cadastro_pcd.html
        ├── cadastro_empresa.html
        ├── completar_perfil_pcd.html
        ├── criar_vaga.html
        ├── avaliar_pcd.html
        ├── avaliar_vaga.html
        └── dashboard/
            ├── pcd.html
            ├── empresa.html
            ├── medico.html
            └── root.html
```

### Padrões de Organização:

1. **Monolitismo**: Um único app (`core`) centraliza tudo
2. **Minimalismo**: Sem models.py separados, sem apps por domínio
3. **Validação Manual**: Sem Django Forms - `request.POST` direto nas views
4. **Templates por Página**: Um template por view/funcionalidade
5. **Media/Uploads**: Diretório configurado em settings para CVs e laudos
6. **Estático**: Tailwind via CDN (sem arquivos estáticos locais)

---

## 8. CONFIGURAÇÕES IMPORTANTES

### settings.py Highlights:

```python
# Custom User Model
AUTH_USER_MODEL = "core.User"

# Autenticação
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/dashboard/"
LOGOUT_REDIRECT_URL = "/"

# Banco de Dados
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# Internacionalização
LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"

# Media/Uploads
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
```

---

## 9. FLUXOS PRINCIPAIS DE NEGÓCIO

### 1. Cadastro e Autenticação
```
Usuário → Cadastro (PCD/Empresa) → Validação → Usuário criado → Login → Dashboard
```

### 2. Completação de Perfil PCD
```
PCD → Completar Perfil → Upload (CV + Laudo) → Validação → Fila para Médico
```

### 3. Avaliação Médica
```
Médico → Dashboard → Seleciona PCD/Vaga → Avalia → Status atualizado → Possibilita Matching
```

### 4. Criação de Vaga
```
Empresa → Criar Vaga → Validação → Fila para Médico → Médico avalia → Vaga ATIVA → Candidatos veem
```

### 5. Matching (Atual)
```
PCD ativa → Sistema busca vagas compatíveis → Cria Matching (score=0) → Flag notificado=False
```

---

## 10. RESPONSABILIDADES POR ROLE

### ROOT (Administrador)
- Acesso total ao Django Admin
- Gerenciamento de usuários médicos
- Visualização de estatísticas gerais
- Dashboard com: Total PCDs, Empresas, Vagas, Médicos, Pendências, Matchings

### MEDICO
- Avaliação de perfis PCD (status médico)
- Avaliação de vagas (deficiências elegíveis)
- Dashboard mostrando pendências

### EMPRESA
- Criação de vagas (emprego ou capacitação)
- Visualização de candidatos compatíveis
- Dashboard com vagas e candidatos

### PCD
- Complementação de perfil
- Visualização de vagas compatíveis
- Acompanhamento de status médico
- Visualização de seus matchings

---

## 11. FATOS IMPORTANTES

### Implementado:
✅ Autenticação com roles
✅ Modelos de dados completos
✅ CRUD básico via Django Admin
✅ Views com validação manual
✅ Templates com Tailwind
✅ Sistema de matching (estrutura básica)
✅ Deficiências categorizadas

### NÃO Implementado:
❌ Notificações automáticas por email
❌ Sistema de mensagens entre usuários
❌ Algoritmo de matching automatizado (score calculado)
❌ Filtros avançados de busca
❌ Relatórios e métricas
❌ API REST
❌ Autenticação OAuth
❌ Testes unitários

### Em Desenvolvimento:
🔄 Sistema de Enquadramento PCD (commit mais recente)
🔄 Sistema de notificações (listado em TODO)

---

## 12. DEPENDÊNCIAS DO PROJETO

```
Django==5.2.8
asgiref==3.10.0
sqlparse==0.5.3
```

Extremamente minimalista - apenas Django e dependências essenciais.

---

## 13. CRIAÇÃO E EXECUÇÃO

```bash
# Instalar dependências
pip install -r requirements.txt

# Executar migrations
python manage.py migrate

# Iniciar servidor
python manage.py runserver

# Acessar
http://localhost:8000
```

---

## CONCLUSÃO

Trata-se de um projeto Django **monolítico e minimalista** bem estruturado para o domínio de "Enquadramento PCD". 

A arquitetura é clara com:
- **Um único app** que centraliza toda lógica
- **Modelos bem definidos** para PCD, Empresa e Vaga
- **Views com validação manual** (sem Django Forms)
- **Templates simples** com Tailwind
- **Sistema de matching estruturado** mas sem automação
- **Falta de notificações automáticas** (item em TODO)

O projeto está pronto para desenvolvimento de funcionalidades como **notificações por email**, **algoritmo de matching automatizado** e **sistema de mensagens**.

