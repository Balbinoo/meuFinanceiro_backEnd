# MeuFinanceiro

Esse é o backend da aplicação web para gerenciamento financeiro pessoal, desenvolvida com o objetivo de permitir o controle de receitas, despesas, contas, investimentos e metas financeiras.

O projeto está em desenvolvimento e busca aplicar boas práticas de desenvolvimento, organização de código, integração entre frontend e backend, autenticação e persistência de dados.

## Tecnologias utilizadas

### Backend
- Python
- Django
- Django REST Framework
- Simple JWT
- Pytest
- Pytest-Django

### Banco de dados e infraestrutura
- PostgreSQL 16
- Docker
- Docker Compose

## Como executar o projeto

### Pré-requisitos
- Python
- Docker e Docker Compose

### Backend

Entre na pasta do backend

Crie e ative um ambiente virtual

Execute as migrations:

```bash
python manage.py migrate
```

Configure as variáveis de ambiente

Execute o docker compose:

```bash
Docker compose up
```

### Docker compose
O docker compose iniciará: o Backend, PgAdming e o Postgresql.

## Testes
Para executar os testes automatizados do backend:

```bash
pytest
```

<img width="1185" height="305" alt="backendTestes" src="https://github.com/user-attachments/assets/e584dc6b-167b-43b9-972b-18163cb02e1c" />

## Modelagem do Banco de Dados

O banco de dados do MeuFinanceiro foi modelado utilizando PostgreSQL, considerando a organização das informações financeiras dos usuários e os relacionamentos entre as entidades.

### Diagrama Entidade-Relacionamento (DER)

O diagrama abaixo apresenta as entidades, seus atributos e os relacionamentos definidos na modelagem do banco de dados.

<img width="1231" height="850" alt="backendDrawio" src="https://github.com/user-attachments/assets/6297da95-0480-4e6c-aa2e-15343a38bade" />

### Entidades e atributos

O banco de dados é composto pelas seguintes entidades:

**1. User (Usuário)**

Armazena as informações dos usuários cadastrados na aplicação.

- `id_user`
- `name`
- `email`
- `phone`
- `lastLoginAt`
- `createdAt`
- `updatedAt`
- `deletedAt`

**2. Goal (Meta)**

Representa os objetivos financeiros definidos pelos usuários.

- `id_goal`
- `name`
- `saved`
- `objective`
- `createdAt`
- `updatedAt`
- `deletedAt`

**3. Account (Conta)**

Representa as contas financeiras dos usuários e armazena o saldo disponível.

- `id_account`
- `name`
- `balance`
- `createdAt`
- `updatedAt`
- `deletedAt`

**4. Income (Receita)**

Registra as entradas financeiras vinculadas a um usuário e a uma conta.

- `id_income`
- `origin`
- `type`
- `amount`
- `date`
- `createdAt`
- `updatedAt`
- `deletedAt`

**5. Expense (Despesa)**

Registra as saídas financeiras, incluindo estabelecimento, categoria e tipo da despesa.

- `id_expense`
- `store`
- `name`
- `category`
- `type`
- `date`
- `amount`
- `createdAt`
- `updatedAt`
- `deletedAt`

**6. Investment (Investimento)**

Armazena os investimentos associados às contas financeiras.

- `id_investment`
- `name`
- `type`
- `invested`
- `createdAt`
- `updatedAt`
- `deletedAt`

**7. AccountHistory (Histórico da Conta)**

Armazena registros históricos dos saldos das contas, permitindo acompanhar sua evolução ao longo do tempo.

- `id_accountHistory`
- `balance`
- `reference_date`
- `createdAt`
- `updatedAt`
- `deletedAt`

### Responsabilidade das entidades

| Entidade | Responsabilidade |
|---|---|
| User | Armazenar os dados dos usuários. |
| Goal | Gerenciar os objetivos financeiros. |
| Account | Gerenciar as contas e seus saldos disponíveis. |
| Income | Registrar as entradas financeiras. |
| Expense | Registrar as saídas financeiras. |
| Investment | Registrar os valores alocados em investimentos. |
| AccountHistory | Manter o histórico dos saldos das contas. |

### Relacionamentos e cardinalidade

Os relacionamentos foram definidos considerando que um usuário pode possuir várias contas, receitas, despesas e metas, enquanto cada registro pertence a um único usuário.

| Relacionamento | Cardinalidade | Descrição |
|---|---|---|
| User → Goal | 1:N | Um usuário pode possuir várias metas financeiras. |
| User → Expense | 1:N | Um usuário pode registrar várias despesas. |
| User → Account | 1:N | Um usuário pode possuir várias contas. |
| User → Income | 1:N | Um usuário pode registrar várias receitas. |
| Account → Expense | 1:N | Uma conta pode possuir várias despesas. |
| Account → Income | 1:N | Uma conta pode receber várias receitas. |
| Account → Investment | 1:N | Uma conta pode possuir vários investimentos. |
| Account → AccountHistory | 1:N | Uma conta pode possuir vários registros históricos de saldo. |

### Regras dos relacionamentos

- Cada Goal pertence a um único User.
- Cada Expense pertence a um único User e a uma única Account.
- Cada Account pertence a um único User.
- Cada Income pertence a um único User e está vinculada a uma única Account.
- Cada Investment pertence a uma única Account.
- Cada AccountHistory pertence a uma única Account.

--------------------------------------------------------
