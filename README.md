# SecureVault API

API REST completa desenvolvida em Python com FastAPI para simular o backend do projeto **SecureVault**, utilizado na modalidade #08 — Desenvolvimento de Aplicativos Móveis da WorldSkills Brasil.

---

# Tecnologias Utilizadas

- Python 3.11+
- FastAPI
- Uvicorn
- SQLite
- SQLAlchemy
- JWT Authentication

---

# Funcionalidades

## Autenticação

- Login com JWT
- Refresh token
- Rotas protegidas
- Persistência de sessão

## Documentos

- Listagem paginada
- Busca
- Filtro por categoria
- Detalhes do documento
- Download de arquivos
- Upload de PDF/JPG/PNG

## Favoritos

- Adicionar favorito
- Remover favorito

## Downloads

- Listagem de downloads locais

## Extras

- Seed automática
- Banco SQLite automático
- Criação automática da pasta uploads
- Swagger automático

---

# Estrutura

```txt
secure-vault-api/
│
├── main.py
├── securevault.db
├── uploads/
│
└── requirements.txt
```

---

# Requisitos

## Instalar Python

Recomendado:

- Python 3.11
- Python 3.12

Evite Python 3.14 por incompatibilidades recentes em algumas bibliotecas.

Download:

https://www.python.org/downloads/

---

# Instalação

## 1. Clone o projeto

```bash
git clone URL_DO_REPOSITORIO
```

ou apenas baixe os arquivos.

---

## 2. Entre na pasta

```bash
cd secure-vault-api
```

---

## 3. Crie ambiente virtual (opcional mas recomendado)

### Windows

```bash
python -m venv venv
```

Ativar:

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv venv
```

Ativar:

```bash
source venv/bin/activate
```

---

## 4. Instale dependências

```bash
pip install fastapi uvicorn sqlalchemy python-jose python-multipart
```

---

# Executando a API

## Rodar servidor

```bash
python main.py
```

Se tudo estiver correto aparecerá:

```txt
Uvicorn running on http://0.0.0.0:8000
```

---

# Acessando

## Swagger

```txt
http://localhost:8000/docs
```

## API Root

```txt
http://localhost:8000
```

## Status

```txt
http://localhost:8000/status
```

---

# Usuário Seed

Usuário criado automaticamente:

```json
{
  "email": "usuario@empresa.com",
  "password": "senha123"
}
```

---

# Banco de Dados

O banco SQLite é criado automaticamente:

```txt
securevault.db
```

Não é necessário configurar nada.

---

# Uploads

Os arquivos enviados são armazenados em:

```txt
/uploads
```

A pasta é criada automaticamente.

---

# Endpoints

---

## Status

### GET

```txt
/status
```

Resposta:

```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

---

## Login

### POST

```txt
/auth/login
```

Body:

```json
{
  "email": "usuario@empresa.com",
  "password": "senha123"
}
```

Resposta:

```json
{
  "token": "JWT_TOKEN",
  "expires_in": 3600,
  "user": {
    "id": 1,
    "name": "João Silva",
    "email": "usuario@empresa.com"
  }
}
```

---

## Refresh Token

### POST

```txt
/auth/refresh
```

Header obrigatório:

```txt
Authorization: Bearer TOKEN
```

---

## Listar Documentos

### GET

```txt
/documents
```

Query params opcionais:

```txt
?page=1
&limit=20
&category=Contratos
&search=Contrato
```

---

## Detalhes Documento

### GET

```txt
/documents/{id}
```

---

## Download Documento

### GET

```txt
/documents/{id}/file
```

---

## Upload

### POST

```txt
/upload
```

FormData:

```txt
file
title
category
```

Tipos permitidos:

- PDF
- JPG
- PNG

---

## Adicionar Favorito

### POST

```txt
/favorites
```

Body:

```json
{
  "document_id": 1
}
```

---

## Remover Favorito

### DELETE

```txt
/favorites/{id}
```

---

## Downloads

### GET

```txt
/downloads
```

---

# Autenticação

Rotas autenticadas exigem:

```txt
Authorization: Bearer TOKEN
```

---

# Testando pelo Swagger

1. Faça login
2. Copie o token
3. Clique em Authorize
4. Cole:

```txt
Bearer TOKEN
```

5. Execute as rotas protegidas

---

# Produção

Para rodar em rede local:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

---

# Observações

- O projeto é totalmente funcional
- Pode ser consumido diretamente pelo aplicativo Android
- Ideal para treinos WorldSkills
- Backend simples porém completo para JWT + Upload + Offline + Favoritos

---

# Melhorias Futuras

- Refresh token real
- HTTPS
- Docker
- PostgreSQL
- Firebase Push Notifications
- WebSockets
- Biometria integrada ao backend
- Logs estruturados
- Rate limiting

---

# Licença

Projeto educacional para treinamento WorldSkills Brasil.



pip install requests