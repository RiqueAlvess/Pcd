# RESUMO EXECUTIVO - ARQUITETURA DJANGO ENQUADRAMENTO PCD

---

## PONTOS-CHAVE

### 1. MONOLITISMO PURO
O projeto segue uma abordagem minimalista com:
- **1 único app Django** (`core`) que centraliza tudo
- **Sem separação por domínio** (não há apps separadas para users, jobs, matching, etc)
- **Validação manual** em views (sem Django Forms)
- **170 linhas** em models.py
- **547 linhas** em views.py
- **13 templates** HTML

Esta abordagem favorece:
- Simplicidade inicial
- Fácil compreensão do código
- Menos arquivos para manter
- Maior dificuldade de escalabilidade futura

### 2. MODELOS BEM ESTRUTURADOS

Existem **5 modelos principais**:

```
User (Custom)
├── PCDProfile (OneToOne)
│   └── Matching (OneToMany)
│       └── Vaga
├── EmpresaProfile (OneToOne)
│   └── Vaga (OneToMany)
│       └── Matching (OneToMany)
│           └── PCDProfile
```

Todos com **timestamps** (criado_em, atualizado_em) para auditoria.

### 3. SISTEMA DE AUTENTICAÇÃO BASEADO EM ROLES

**4 tipos de usuários**:

| Role | Permissões | Dashboard |
|------|-----------|-----------|
| **ROOT** | Acesso total, Admin Django | Estatísticas gerais |
| **MEDICO** | Avaliação de PCDs e vagas | Pendências de avaliação |
| **EMPRESA** | Criar vagas, ver candidatos | Vagas e candidatos |
| **PCD** | Completar perfil, ver vagas | Vagas compatíveis |

**Proteção**: Cada view protegida com `@login_required` + verificação de role.

### 4. SISTEMA DE NOTIFICAÇÕES - ESTADO CRÍTICO

Este é o ponto **mais relevante** para o seu projeto:

#### O que EXISTE:
- Campo `notificado` em Matching (BooleanField)
- Sistema de mensagens Django (Django Messages Framework)
- Exibição de mensagens em base.html

#### O que NÃO EXISTE:
- [ ] Envio de emails
- [ ] Notificações automáticas no banco
- [ ] Sistema de fila (Celery, etc)
- [ ] Preferências de notificação do usuário
- [ ] Histórico de notificações
- [ ] WebSockets para notificação em tempo real
- [ ] Triggers automáticos ao criar Matching

#### Como está estruturado no Admin:
```
Matching Admin:
  - list_display = ['pcd', 'vaga', 'score_compatibilidade', 'notificado', 'criado_em']
  - list_filter = ['notificado', 'criado_em']
  
O campo 'notificado' pode ser:
  - Filtrado (notificado=True/False)
  - Editado manualmente
  - Mas NENHUMA AÇÃO ocorre quando muda
```

#### Recomendação para implementar:
1. Usar Django Signals (`post_save` em Matching)
2. Configurar Email Backend (settings.EMAIL_*)
3. Criar template de email
4. Usar Celery/task queue para envio assíncrono (opcional)
5. Adicionar modelo de Notification para histórico

### 5. VALIDAÇÃO DE DADOS

**Padrão adotado**: Validação manual em cada view

```python
def cadastro_pcd_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        errors = {}
        
        if not email or '@' not in email:
            errors['email'] = 'Email válido é obrigatório'
        
        if User.objects.filter(email=email).exists():
            errors['email'] = 'Email já cadastrado'
        
        if errors:
            return render(request, 'cadastro_pcd.html', {'errors': errors})
        
        # Criar objetos...
```

**Vantagens**:
- Controle total
- Sem overhead de forms.py

**Desvantagens**:
- Repetição de código
- Difícil de manter consistência
- Sem validação no cliente

### 6. ESTRUTURA DE DEFICIÊNCIAS (JSON)

Modelo usa JSONField para armazenar múltiplas deficiências:

```python
# Em PCDProfile
deficiencias = models.JSONField(default=list)

# Exemplo de valor:
["FISICA_MEMBROS_SUP", "AUDITIVA"]

# Em Vaga (deficiências elegíveis)
elegiveis = models.JSONField(default=list)

# Exemplo:
["FISICA_MEMBROS_SUP", "AUDITIVA", "VISUAL_BILATERAL"]
```

**Matching**: O sistema compara se `pcd.deficiencias` possui interseção com `vaga.elegiveis`.

### 7. FLUXO DE VIDA DO SISTEMA

```
1. CADASTRO
   PCD/Empresa se registram → User + Profile criados
   Status initial: PCD.status_medico='PENDENTE'

2. AVALIAÇÃO MÉDICA
   Médico avalia PCD → Status muda
   Médico avalia Vaga → Status muda para 'ATIVA'

3. MATCHING
   Sistema verifica compatibilidade de deficiências
   Cria Matching se compatível
   notificado=False inicialmente

4. NOTIFICAÇÃO (EM DESENVOLVIMENTO)
   Deve notificar PCD e Empresa?
   Como? Email, SMS, push, in-app?
   Quando? Na criação? Periodicamente?

5. VISUALIZAÇÃO
   PCD vê vagas compatíveis
   Empresa vê candidatos
```

### 8. PECULIARIDADES DO PROJETO

#### Diretório `media/`
Arquivos de upload (CVs e laudos) vão para:
```
media/
├── cvs/
└── laudos/
```

#### Sem API REST
Tudo é HTML tradicional - sem endpoints JSON.

#### Sem testes
`tests.py` existe mas está vazio.

#### Sem cache
Sem Redis ou memcached configurado.

#### Sem tarefas assíncronas
Sem Celery configurado (será necessário para notificações em escala).

---

## ESTATÍSTICAS DO CÓDIGO

| Métrica | Valor |
|---------|-------|
| Apps Django | 1 |
| Modelos | 5 |
| Views | 14 |
| Templates | 13 |
| URLs | 11 |
| Linhas de código | ~849 |
| Dependências | 3 |
| Dependências pip | 5 |
| Banco de dados | SQLite |
| Framework Frontend | Tailwind CDN |

---

## CHECKLIST DE COMPREENSÃO

Você agora entende:

- [ ] Estrutura monolítica com 1 app
- [ ] 5 modelos principais e seus relacionamentos
- [ ] Sistema de roles (ROOT, MEDICO, EMPRESA, PCD)
- [ ] Fluxo de cadastro e validação manual
- [ ] Sistema de avaliação médica
- [ ] Matching entre PCDs e vagas
- [ ] Flag de notificação (sem implementação de envio)
- [ ] 11 rotas principais
- [ ] 13 templates em Jinja2
- [ ] Django Admin customizado
- [ ] Proteção por roles com @login_required
- [ ] Uso de JSONField para deficiências
- [ ] Falta de email backend
- [ ] Falta de testes
- [ ] TODO listado no README

---

## PRÓXIMOS PASSOS RECOMENDADOS

### CURTO PRAZO (1-2 semanas)
1. **Implementar notificações por email**
   - Adicionar django-environ para variáveis de ambiente
   - Configurar EMAIL_BACKEND no settings
   - Criar signals.py para disparo automático
   - Template de email para Matching

2. **Expandir validação**
   - Criar forms.py (opcional) ou melhorar validações
   - Adicionar validação no cliente (JavaScript)

### MÉDIO PRAZO (2-4 semanas)
3. **Algoritmo de matching**
   - Calcular score real (não sempre 0)
   - Considerar múltiplos fatores
   - Ordenar por compatibilidade

4. **Sistema de mensagens**
   - Modelo Notification
   - Histórico de notificações
   - Preferências do usuário

### LONGO PRAZO (1+ mês)
5. **API REST**
   - Django REST Framework
   - Endpoints para mobile app

6. **Testes**
   - Testes unitários
   - Testes de integração
   - Coverage > 80%

7. **Performance**
   - Cache (Redis)
   - Índices no banco
   - Otimização de queries

---

## PERGUNTAS FREQUENTES

**P: Por que não usar Django Forms?**
R: Simplicidade inicial. Forms.py adicionaria complexidade. Pode ser refatorado depois.

**P: Como adicionar notificações por email?**
R: Criar signals.py com signal post_save, configurar EMAIL_BACKEND, enviar via Celery.

**P: Posso expandir para múltiplos apps?**
R: Sim. Refatore em: users, pcds, empresas, vagas, notifications.

**P: Dados de deficiência em JSON é bom?**
R: Para agora sim. Se precisar de relatórios complexos, considere tabela separada.

**P: Como escalar?**
R: PostgreSQL, Redis, Celery, Docker, load balancer, CDN.

---

## ARQUIVO CHAVE E LINHAS DE CÓDIGO

| Arquivo | Linhas | Responsabilidade |
|---------|--------|------------------|
| settings.py | ~137 | Configuração do projeto |
| models.py | 170 | 5 modelos principais |
| views.py | 547 | 14 views com validação |
| admin.py | 132 | Customização do Admin |
| urls.py | 46 | Roteamento |
| base.html | 51 | Template base com navbar |
| 13 templates | ~200 | Páginas específicas |

---

## CONCLUSÃO

Projeto bem estruturado para seu estágio inicial. Arquitetura monolítica clara, modelos bem definidos, validação manual, sistema de matching estruturado.

**Próxima prioridade**: Implementar notificações automáticas de matching (está no TODO do README).

---

