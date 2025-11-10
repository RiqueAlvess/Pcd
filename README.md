# Sistema Enquadramento PCD

Sistema Django monolítico e minimalista para intermediação entre pessoas com deficiência (PCDs), empresas contratantes/capacitadoras e equipe médica especializada.

## Tecnologias Utilizadas

- **Backend**: Django 5.2.8 (Python)
- **Frontend**: HTML5 + Tailwind CSS (via CDN)
- **Banco de Dados**: SQLite (desenvolvimento)
- **Arquitetura**: Monolítica e Minimalista (sem forms.py, validação manual via request.POST)

## Estrutura do Projeto

```
Pcd/
├── manage.py
├── pcd_project/         # Configurações do projeto
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── core/                # App principal
    ├── models.py        # Models (User, PCDProfile, EmpresaProfile, Vaga, Matching)
    ├── views.py         # Views (sem forms.py - validação manual)
    ├── admin.py         # Configuração do Django Admin
    └── templates/       # Templates HTML com Tailwind CDN
        ├── base.html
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

## Instalação e Execução

### 1. Instalar Dependências

```bash
pip install django
```

### 2. Executar Migrations

```bash
python manage.py migrate
```

### 3. Iniciar Servidor

```bash
python manage.py runserver
```

Acesse: http://localhost:8000

## Credenciais de Acesso

### Administrador ROOT
- **Email**: root@pcd.com
- **Senha**: root123
- **Acesso Admin Django**: http://localhost:8000/admin/

### Médico (para testes)
- **Email**: medico@pcd.com
- **Senha**: medico123

## Funcionalidades por Perfil

### 👤 PCD (Pessoa com Deficiência)
- Cadastro inicial com dados básicos e seleção de deficiências
- Complementação de perfil com documentos (CV e laudo médico)
- Visualização de vagas compatíveis após aprovação médica
- Dashboard personalizado com status de avaliação

### 🏢 Empresa
- Cadastro com CNPJ e informações corporativas
- Criação de vagas de emprego ou capacitação
- Visualização de candidatos compatíveis após aprovação médica
- Gerenciamento de vagas publicadas

### 👨‍⚕️ Médico
- Avaliação de perfis PCD (classificação de enquadramento)
- Avaliação de vagas (definição de deficiências elegíveis)
- Dashboard com pendências de avaliação

### 🔐 ROOT (Administrador)
- Acesso total ao sistema
- Estatísticas gerais
- Gerenciamento de usuários médicos
- Acesso ao Django Admin

## Fluxo de Funcionamento

1. **Cadastro**: PCDs e Empresas realizam auto-cadastro
2. **Complementação**: PCD completa perfil com documentos
3. **Avaliação Médica**: Equipe médica avalia perfis PCD e vagas
4. **Matching**: Sistema conecta candidatos compatíveis com vagas elegíveis
5. **Visualização**: Empresas veem candidatos e PCDs veem vagas compatíveis

## Modelos de Dados

### User (Custom)
- Campos: username, email, password, role (ROOT/MEDICO/EMPRESA/PCD), telefone

### PCDProfile
- Dados cadastrais: CPF, data de nascimento, deficiências
- Dados complementares: endereço, formação, experiência
- Documentos: CV e laudo médico
- Status médico: PENDENTE, ENQUADRAVEL, SUGESTIVO, etc.

### EmpresaProfile
- Dados: CNPJ, razão social, CNAE, tamanho, site

### Vaga
- Tipo: Emprego ou Capacitação
- Informações: nome, localidade, modalidade, descrição
- Campos específicos para capacitação
- Deficiências elegíveis (definidas pelo médico)

### Matching
- Relacionamento entre PCD e Vaga
- Score de compatibilidade

## Princípios de Desenvolvimento

- **Minimalista**: Menor número possível de arquivos
- **Sem forms.py**: Validação manual via request.POST
- **HTML + Tailwind CDN**: Estilização inline com classes Tailwind
- **Python puro**: Sem JavaScript adicional
- **Validação manual**: Erros exibidos diretamente nos templates

## URLs Principais

- `/` - Página inicial
- `/cadastro/pcd/` - Cadastro PCD
- `/cadastro/empresa/` - Cadastro Empresa
- `/login/` - Login único
- `/dashboard/` - Dashboard (redirecionado por role)
- `/pcd/completar-perfil/` - Completar perfil PCD
- `/empresa/criar-vaga/` - Criar vaga
- `/medico/avaliar-pcd/<id>/` - Avaliar PCD
- `/medico/avaliar-vaga/<id>/` - Avaliar vaga
- `/admin/` - Painel administrativo Django

## Próximos Passos

- [ ] Implementar sistema de notificações automáticas
- [ ] Criar algoritmo de matching automatizado
- [ ] Adicionar relatórios e métricas
- [ ] Implementar sistema de mensagens entre empresa e PCD
- [ ] Adicionar filtros avançados de busca

## Suporte

Para dúvidas ou suporte, consulte a documentação do Django: https://docs.djangoproject.com/
