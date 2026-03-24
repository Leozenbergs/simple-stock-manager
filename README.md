# Stock API — API de Gerenciamento de Estoque

API RESTful para gerenciamento completo de estoque, construída com Python moderno seguindo os princípios S.O.L.I.D.

## Índice

- [Tecnologias](#tecnologias)
- [Arquitetura](#arquitetura)
- [Princípios S.O.L.I.D](#princípios-solid)
- [Pré-requisitos](#pré-requisitos)
- [Instalação e Execução](#instalação-e-execução)
- [Endpoints da API](#endpoints-da-api)
- [Regras de Negócio](#regras-de-negócio)
- [Testes](#testes)
- [Estrutura do Projeto](#estrutura-do-projeto)

---

## Tecnologias

| Tecnologia       | Versão   | Propósito                         |
| ---------------- | -------- | --------------------------------- |
| Python           | >= 3.12  | Linguagem principal               |
| FastAPI          | >= 0.115 | Framework web assíncrono          |
| SQLAlchemy       | >= 2.0   | ORM com suporte async             |
| Alembic          | >= 1.13  | Migrações de banco de dados       |
| PostgreSQL       | 16       | Banco de dados relacional         |
| Docker Compose   | v2       | Orquestração de contêineres       |
| Pydantic         | >= 2.9   | Validação de dados e schemas      |
| Pytest           | >= 8.3   | Framework de testes               |
| Ruff             | >= 0.6   | Linter e formatador               |
| UV / pip         | —        | Gerenciador de pacotes            |

---

## Arquitetura

O projeto segue uma **arquitetura em camadas** (Layered Architecture):

```
API Routes (Apresentação)
    ↓
Services (Lógica de Negócio)
    ↓
Repositories (Acesso a Dados)
    ↓
Models (Domínio)
    ↓
Database (Infraestrutura)
```

### Camadas

- **Models** — Entidades do domínio mapeadas via SQLAlchemy ORM
- **Repositories** — Abstrações (interfaces) e implementações para acesso a dados
- **Services** — Regras de negócio isoladas, sem dependência direta do framework
- **Schemas** — DTOs de entrada/saída validados com Pydantic
- **Routes** — Controllers HTTP do FastAPI
- **Core** — Configurações, banco de dados e exceções customizadas

---

## Princípios S.O.L.I.D

### S — Single Responsibility (Responsabilidade Única)
Cada classe tem uma única responsabilidade:
- `CategoryService` → regras de negócio de categorias
- `CategoryRepository` → acesso a dados de categorias
- `category_routes` → endpoints HTTP de categorias

### O — Open/Closed (Aberto/Fechado)
- Os repositórios base (`CrudRepository`) são extensíveis sem modificar o código existente
- Novos tipos de movimentação podem ser adicionados ao `MovementType` sem alterar a lógica existente

### L — Liskov Substitution (Substituição de Liskov)
- `CategoryRepository` pode ser substituído por qualquer implementação de `CategoryRepositoryInterface`
- `SQLAlchemyRepository` pode ser trocado por outro ORM sem impacto nas camadas superiores

### I — Interface Segregation (Segregação de Interface)
- `ReadRepository` e `WriteRepository` são interfaces separadas
- `CrudRepository` compõe ambas para quem precisa de leitura e escrita

### D — Dependency Inversion (Inversão de Dependência)
- Services dependem de interfaces (`CategoryRepositoryInterface`), não de implementações concretas
- A injeção de dependência é feita via FastAPI `Depends()`

---

## Pré-requisitos

- [Python 3.12+](https://www.python.org/downloads/)
- [Docker](https://docs.docker.com/get-docker/) e [Docker Compose](https://docs.docker.com/compose/install/)
- [UV](https://docs.astral.sh/uv/) (recomendado) ou pip

---

## Instalação e Execução

### 1. Clone e configure o ambiente

```bash
# Copie o arquivo de variáveis de ambiente
cp .env.example .env

# Crie o ambiente virtual e instale dependências (com UV)
uv venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate       # Windows

uv pip install -e ".[dev]"
```

**Ou com pip:**

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate       # Windows

pip install -e ".[dev]"
```

### 2. Inicie o banco de dados

```bash
docker compose up -d
```

### 3. Execute as migrações (opcional — o app cria as tabelas automaticamente)

```bash
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

### 4. Inicie a API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Acesse a documentação interativa

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## Endpoints da API

Todos os endpoints estão sob o prefixo `/api/v1`.

### Categorias (`/api/v1/categories`)

| Método   | Rota                  | Descrição                 |
| -------- | --------------------- | ------------------------- |
| `GET`    | `/categories`         | Listar categorias         |
| `GET`    | `/categories/{id}`    | Buscar categoria por ID   |
| `POST`   | `/categories`         | Criar nova categoria      |
| `PATCH`  | `/categories/{id}`    | Atualizar categoria       |
| `DELETE` | `/categories/{id}`    | Remover categoria         |

### Produtos (`/api/v1/products`)

| Método   | Rota                    | Descrição                    |
| -------- | ----------------------- | ---------------------------- |
| `GET`    | `/products`             | Listar produtos              |
| `GET`    | `/products/low-stock`   | Listar produtos com estoque baixo |
| `GET`    | `/products/{id}`        | Buscar produto por ID        |
| `POST`   | `/products`             | Criar novo produto           |
| `PATCH`  | `/products/{id}`        | Atualizar produto            |
| `DELETE` | `/products/{id}`        | Remover produto              |

### Movimentações (`/api/v1/movements`)

| Método   | Rota                           | Descrição                              |
| -------- | ------------------------------ | -------------------------------------- |
| `GET`    | `/movements`                   | Listar todas as movimentações          |
| `GET`    | `/movements/product/{id}`      | Listar movimentações de um produto     |
| `POST`   | `/movements`                   | Registrar nova movimentação            |

---

## Regras de Negócio

### Categorias
- O nome da categoria é **único** (não permite duplicatas)
- O nome deve ter entre 1 e 100 caracteres

### Produtos
- O **SKU** (Stock Keeping Unit) é único por produto
- O preço deve ser maior que zero
- A quantidade em estoque não pode ser negativa
- O campo `min_quantity` define o limite mínimo para alerta de estoque baixo

### Movimentações de Estoque

| Tipo         | Comportamento                                              |
| ------------ | ---------------------------------------------------------- |
| `inbound`    | **Entrada** — soma a quantidade ao estoque do produto      |
| `outbound`   | **Saída** — subtrai do estoque (valida se há saldo)        |
| `adjustment` | **Ajuste** — define o estoque para a quantidade informada  |

- Movimentações de **saída** (`outbound`) são rejeitadas se a quantidade solicitada exceder o estoque disponível (HTTP 422)
- Toda movimentação é registrada com data/hora automática para rastreabilidade
- O campo `reason` é opcional e serve para documentar o motivo da movimentação

### Estoque Baixo
- Produtos com `quantity <= min_quantity` aparecem no endpoint `/products/low-stock`

---

## Testes

Os testes utilizam **SQLite em memória** para não depender de banco externo.

```bash
# Instale a dependência de teste do SQLite async
uv pip install aiosqlite

# Execute todos os testes
pytest

# Com cobertura
pytest --cov=app --cov-report=term-missing

# Testes específicos
pytest tests/test_categories.py -v
pytest tests/test_products_and_movements.py -v
```

---

## Estrutura do Projeto

```
python-api/
├── alembic/                    # Migrações de banco de dados
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── app/
│   ├── api/
│   │   ├── dependencies.py     # Injeção de dependência (FastAPI Depends)
│   │   ├── router.py           # Registro das rotas
│   │   └── routes/
│   │       ├── category_routes.py
│   │       ├── product_routes.py
│   │       └── stock_movement_routes.py
│   ├── core/
│   │   ├── config.py           # Configurações via variáveis de ambiente
│   │   ├── database.py         # Engine e sessão do SQLAlchemy async
│   │   └── exceptions.py       # Exceções customizadas do domínio
│   ├── models/
│   │   ├── base.py             # Mixins (UUID, Timestamp) e DeclarativeBase
│   │   ├── category.py         # Modelo de Categoria
│   │   ├── product.py          # Modelo de Produto
│   │   └── stock_movement.py   # Modelo de Movimentação
│   ├── repositories/
│   │   ├── base.py             # Interfaces (Read, Write, CRUD)
│   │   ├── sqlalchemy_repository.py  # Implementação genérica SQLAlchemy
│   │   ├── category_repository.py
│   │   ├── product_repository.py
│   │   └── stock_movement_repository.py
│   ├── schemas/
│   │   ├── category.py         # DTOs de Categoria
│   │   ├── common.py           # Schemas genéricos (paginação, mensagem)
│   │   ├── product.py          # DTOs de Produto
│   │   └── stock_movement.py   # DTOs de Movimentação
│   ├── services/
│   │   ├── category_service.py
│   │   ├── product_service.py
│   │   └── stock_movement_service.py
│   └── main.py                 # Ponto de entrada da aplicação
├── tests/
│   ├── conftest.py             # Fixtures e configuração de testes
│   ├── test_categories.py
│   └── test_products_and_movements.py
├── .env                        # Variáveis de ambiente (não commitado)
├── .env.example                # Template de variáveis de ambiente
├── .gitignore
├── alembic.ini
├── docker-compose.yml
├── pyproject.toml              # Configuração do projeto e dependências
└── README.md
```

---

## Comandos Úteis

```bash
# Iniciar banco de dados
docker compose up -d

# Parar banco de dados
docker compose down

# Limpar volumes (reset do banco)
docker compose down -v

# Lint e formatação
ruff check .
ruff format .

# Type checking
mypy app/
```
