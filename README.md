# Sistema de Controle de Vendas e Estoque — Mercadinho DIHH

MVP acadêmico para apoiar o controle de produtos, vendas e estoque de um pequeno comércio.

## Funcionalidades incluídas

- Login restrito ao proprietário (sem cadastro público), com bloqueio temporário após cinco tentativas incorretas.
- Cadastro de produtos: nome, preço, quantidade inicial e estoque mínimo.
- Registro de venda de um produto por operação, com validação de estoque.
- Baixa automática do estoque na mesma transação do registro da venda.
- Consulta de estoque e identificação de produtos no limite ou abaixo do mínimo.
- Entrada de mercadorias para atualizar a quantidade disponível.

O histórico de vendas é armazenado no banco porque faz parte do registro da operação, mas uma tela de consulta de histórico ficou fora do escopo inicial, conforme a priorização do MVP.

## Tecnologias

- Python 3.14.10
- Django 6.1.3
- Bootstrap 5.3.9
- PostgreSQL 18 (banco previsto para hospedagem)
- Psycopg 3.3.9

O arquivo `requirements.txt` fixa as dependências Python utilizadas.

## Executar localmente no Windows

O modo local utiliza SQLite automaticamente quando a variável `DATABASE_URL` não está definida. Isso facilita executar e testar o projeto no computador. A implantação prevista continua utilizando PostgreSQL 18.

1. Instale Python 3.14.10.
2. Abra o terminal na pasta do projeto.
3. Crie um ambiente virtual:

   ```powershell
   py -3.14 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Instale as dependências:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Crie as tabelas:

   ```powershell
   python manage.py migrate
   ```

6. Crie a conta do proprietário (não compartilhe a senha):

   ```powershell
   python manage.py createsuperuser
   ```

7. Inicie o sistema:

   ```powershell
   python manage.py runserver
   ```

8. Abra `http://127.0.0.1:8000/` no navegador e entre com a conta criada.

## Utilizar PostgreSQL 18

Para usar o PostgreSQL hospedado, configure a variável `DATABASE_URL` no ambiente com a URL de conexão fornecida pelo serviço. Exemplo de formato (substitua os valores; não publique credenciais):

```text
postgresql://USUARIO:SENHA@HOST:5432/NOME_DO_BANCO?sslmode=require
```

No PowerShell, a variável pode ser definida para a sessão atual assim:

```powershell
$env:DATABASE_URL = "postgresql://USUARIO:SENHA@HOST:5432/NOME_DO_BANCO?sslmode=require"
$env:DJANGO_SECRET_KEY = "SUA_CHAVE_FORTE"
$env:DEBUG = "False"
$env:ALLOWED_HOSTS = "seu-dominio.com"
$env:CSRF_TRUSTED_ORIGINS = "https://seu-dominio.com"
```

Depois, execute `python manage.py migrate`. Para preparar os arquivos estáticos no ambiente de hospedagem, execute `python manage.py collectstatic --noinput` e configure o provedor para servir a pasta `staticfiles/` na rota `/static/`. O arquivo `Procfile` informa o comando de inicialização Gunicorn. Em hospedagem, configure essas mesmas variáveis no painel do provedor. Não envie `.env`, senhas ou chaves para o GitHub.

## Testes

O login utiliza o hash PBKDF2 do Django, sessão protegida, CSRF e bloqueio temporário de 15 minutos após cinco tentativas incorretas. O bloqueio usa cache local e foi dimensionado para a implantação simples de uma única instância do MVP.

Execute os testes automatizados com:

```powershell
python manage.py test
```

Os testes verificam o acesso autenticado, cadastro de produtos, registro de vendas, baixa de estoque, rejeição de venda acima do saldo e entrada de mercadorias.

## Controle de versão no GitHub

Na pasta do projeto:

```bash
git init
git add .
git commit -m "chore: estrutura inicial do MVP"
git branch -M main
```

Crie no GitHub um repositório público chamado `mercadinho-dihh` e conecte-o (troque SEU_USUARIO pelo seu usuário):

```bash
git remote add origin https://github.com/SEU_USUARIO/mercadinho-dihh.git
git push -u origin main
```

O fluxo de GitHub Actions em `.github/workflows/ci.yml` executa automaticamente a verificação do Django e os testes quando houver `push` ou `pull request` na branch `main`.

## Estrutura do projeto

```text
mercadinho_dihh/
├── .github/workflows/ci.yml
├── .github/PULL_REQUEST_TEMPLATE.md
├── config/                 # Configurações Django
├── estoque/                # Modelos, formulários, views e testes
│   └── migrations/         # Estrutura do banco
├── static/css/app.css      # Identidade visual do protótipo
├── templates/              # Telas HTML
│   ├── registration/       # Login
│   └── estoque/             # Menu, produtos, venda e estoque
├── .env.example
├── .gitignore
├── manage.py
├── Procfile
└── requirements.txt
```

## Limites intencionais do MVP

Não foram incluídos cadastro de clientes, fornecedores, contas financeiras, emissão fiscal, pagamentos, vendas por cartão ou funcionamento offline. Cada registro de venda desta primeira versão contém um produto; várias vendas podem ser registradas separadamente. O modelo mantém a relação Venda–ItemVenda–Produto para preservar o histórico e permitir evolução futura.
