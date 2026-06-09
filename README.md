# JobMatch - Teste Técnico Django

Sistema simples de vagas e candidaturas desenvolvido em Python e Django.

## Funcionalidades

- Cadastro de usuários com email e senha.
- Login usando email como identificador.
- Dois tipos de usuário:
  - **Empresa**
  - **Candidato**
- **Empresa pode:**
  - Criar vagas;
  - Listar suas vagas;
  - Editar vagas;
  - Deletar vagas;
  - Visualizar candidatos inscritos;
  - Acessar relatórios.
- **Candidato pode:**
  - Visualizar vagas disponíveis;
  - Candidatar-se a vagas;
  - Visualizar seu perfil no dashboard.
- **Vagas possuem:**
  - Nome;
  - Faixa salarial;
  - Requisitos;
  - Escolaridade mínima.
- **Candidatos informam:**
  - Pretensão salarial;
  - Experiência;
  - Última escolaridade.
- **Relatórios com Chart.js:**
  - Vagas criadas por mês;
  - Candidatos recebidos por mês.
- **Bônus:**
  - Pontuação do candidato com base em faixa salarial e escolaridade.

## Tecnologias

- Python 3.11
- Django 5.2
- SQLite
- HTML
- CSS
- Chart.js

## Requisitos Atendidos

### Cadastro

O sistema usa um modelo customizado de usuário, em que o email substitui o username tradicional do Django.

### Empresa

A empresa pode criar uma ou várias vagas.

### Candidato

O candidato pode se candidatar a uma ou mais vagas.

### Tela de vagas com número de candidatos

A tela "Minhas vagas" mostra a quantidade de candidatos por vaga.

### Visualização de candidatos por vaga

Na tela de detalhe da vaga, a empresa consegue visualizar os candidatos inscritos com:

- Email;
- Pretensão salarial;
- Experiência;
- Escolaridade;
- Data da candidatura;
- Pontuação.

### Edição e deleção de vagas

A empresa pode editar e deletar somente as próprias vagas.

### Relatórios

A tela de relatórios exibe gráficos de:

- Vagas criadas por mês;
- Candidatos recebidos por mês.

### Bônus de pontuação

A pontuação funciona assim:

- 0 pontos inicialmente;
- **+1 ponto** se a pretensão salarial do candidato estiver dentro da faixa salarial da vaga;
- **+1 ponto** se a escolaridade do candidato for igual ou superior à escolaridade mínima da vaga.

## Como rodar o projeto

1. Clone o repositório:

```bash
git clone URL_DO_REPOSITORIO
cd jobmatch_test
```

2. Crie e ative o ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Instale as dependências:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. Execute as migrations:

```bash
python manage.py migrate
```

5. Crie um superusuário:

```bash
python manage.py createsuperuser
```

6. Rode o servidor:

```bash
python manage.py runserver
```

Acesse o sistema em: http://127.0.0.1:8000/

### Como rodar os testes

```bash
python manage.py test
```

## Estrutura Principal do Projeto

```text
accounts/
  models.py
  forms.py
  views.py
  tests.py

jobs/
  models.py
  forms.py
  views.py
  tests.py

templates/
  accounts/
  jobs/
  registration/
  base.html
  home.html

static/
  css/
```

## Decisões Técnicas

### Usuário Customizado

O projeto usa um modelo customizado de usuário porque o requisito pede autenticação por email. O campo `username` foi removido e o `email` passou a ser o identificador principal.

### Separação entre Usuário e Perfil do Candidato

Os dados específicos do candidato ficam em `CandidateProfile`, ligado ao usuário por um relacionamento `OneToOneField`. Isso evita colocar campos como pretensão salarial e experiência diretamente no usuário, já que esses dados não fazem sentido para contas do tipo Empresa.

### Modelo Próprio de Candidatura

A candidatura foi modelada com uma tabela própria chamada `Application`, em vez de usar apenas um `ManyToManyField`. Isso foi feito porque a candidatura possui regras de negócio específicas:

- Vinculação de Vaga e Candidato;
- Data da candidatura;
- Regra de unicidade (o candidato não pode se inscrever duas vezes na mesma vaga);
- Execução do cálculo de pontuação.

### Permissões

As views de empresa são protegidas por autenticação e verificação do tipo de usuário. Além disso, nas telas de detalhe, edição e deleção de vagas, a busca filtra por `company=request.user`, impedindo que uma empresa acesse ou manipule vagas de outra.

### Relatórios

Os relatórios usam `TruncMonth` e `Count` para agrupar vagas e candidaturas por mês. Os gráficos são renderizados com Chart.js diretamente no template.

### Observação sobre TDD e BDD

O projeto inclui testes automatizados com `TestCase` do Django para as principais regras de negócio do sistema. Não foi adicionada uma ferramenta BDD (como Behave ou pytest-bdd) para manter o projeto simples e adequado ao escopo do teste técnico.
