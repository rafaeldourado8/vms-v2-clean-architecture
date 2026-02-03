# Guia de Contribuição

Obrigado por contribuir com o VMS System Hub!

## 🚀 Como Contribuir

### 1. Fork & Clone

```bash
git clone https://github.com/your-username/vms-system-hub.git
cd vms-system-hub/vms-v2
```

### 2. Crie uma Branch

```bash
git checkout -b feature/minha-feature
# ou
git checkout -b fix/meu-bugfix
```

### 3. Desenvolva

- Siga os padrões de código
- Adicione testes
- Atualize documentação

### 4. Commit

```bash
git commit -m "feat: adiciona feature X"
```

**Padrão de commits** (Conventional Commits):
- `feat:` nova feature
- `fix:` correção de bug
- `docs:` documentação
- `test:` testes
- `refactor:` refatoração
- `perf:` performance
- `chore:` manutenção

### 5. Push & Pull Request

```bash
git push origin feature/minha-feature
```

Abra um PR no GitHub com:
- Descrição clara
- Screenshots (se UI)
- Testes passando
- Cobertura mantida

## 📋 Padrões de Código

### Python

- **Style Guide**: PEP 8
- **Formatter**: Black (line-length=100)
- **Linter**: Ruff
- **Type Hints**: Obrigatório

```bash
# Formatar código
black src/ tests/

# Lint
ruff check src/ tests/

# Type check
mypy src/
```

### Estrutura de Arquivos

```
src/modules/meu_modulo/
├── domain/
│   ├── entities.py
│   ├── value_objects.py
│   └── repositories.py
├── application/
│   └── use_cases.py
└── infrastructure/
    └── repositories_impl.py
```

### Testes

- **Unit**: Testa lógica isolada
- **Integration**: Testa integração com infra
- **E2E**: Testa fluxos completos

```python
# tests/unit/test_example.py
def test_should_do_something():
    # Arrange
    sut = MyClass()
    
    # Act
    result = sut.do_something()
    
    # Assert
    assert result == expected
```

**Cobertura mínima**: 80%

## 🏗️ Arquitetura

### Clean Architecture

- **Domain**: Entidades, Value Objects, Repositories (interfaces)
- **Application**: Use Cases, DTOs
- **Infrastructure**: Implementações (DB, APIs, etc)
- **API**: Controllers, Routes

### Princípios

- **SOLID**
- **DRY** (Don't Repeat Yourself)
- **KISS** (Keep It Simple)
- **YAGNI** (You Aren't Gonna Need It)

## 🔌 Criando Plugins

Veja [docs/04_PLUGIN_DEVELOPMENT.md](docs/04_PLUGIN_DEVELOPMENT.md)

## 📝 Documentação

- Docstrings em todas as classes/funções públicas
- README.md para novos módulos
- Atualize docs/ se necessário

```python
def my_function(param: str) -> int:
    """
    Breve descrição.
    
    Args:
        param: Descrição do parâmetro
        
    Returns:
        Descrição do retorno
        
    Raises:
        ValueError: Quando param é inválido
    """
    pass
```

## 🐛 Reportando Bugs

Abra uma issue com:
- Descrição clara
- Steps to reproduce
- Expected vs Actual behavior
- Screenshots/logs
- Ambiente (OS, Python version, etc)

## 💡 Sugerindo Features

Abra uma issue com:
- Problema que resolve
- Solução proposta
- Alternativas consideradas
- Impacto (breaking changes?)

## ✅ Checklist do PR

- [ ] Código segue padrões
- [ ] Testes adicionados/atualizados
- [ ] Testes passando
- [ ] Cobertura mantida (>80%)
- [ ] Documentação atualizada
- [ ] Commits seguem padrão
- [ ] PR tem descrição clara

## 🔍 Code Review

Todos os PRs passam por code review:
- 1 aprovação mínima
- CI/CD passando
- Sem conflitos

## 📞 Contato

- Issues: GitHub Issues
- Discussões: GitHub Discussions
- Email: dev@vms-system-hub.com

Obrigado! 🎉
