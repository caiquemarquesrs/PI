AutoHub - Sistema de Pedidos Assíncronos
=======================================

AutoHub é um sistema acadêmico para demonstrar um fluxo completo de processamento assíncrono utilizando mensageria (Kafka), FastAPI, PostgreSQL, WebSocket e uma interface web em React.

### Arquitetura

- **Frontend (React)**: Interface web onde o usuário cria e acompanha pedidos.
- **Backend (FastAPI)**: API REST para criação/listagem de pedidos e canal WebSocket para atualização em tempo real.
- **Banco de dados (PostgreSQL)**: Armazena os pedidos e seus status.
- **Mensageria (Apache Kafka)**: Fila de eventos de pedidos para processamento assíncrono.
- **Worker (Consumer Kafka)**: Serviço separado que consome eventos do Kafka, simula o processamento e atualiza o status do pedido via API.
- **Comunicação em tempo real (WebSocket)**: O backend envia atualizações de status em tempo real para o frontend.
- **Containerização (Docker)**: Todos os serviços são orquestrados via `docker-compose`.

### Fluxo do Sistema

1. **Usuário cria um pedido** na interface web.
2. O frontend envia o pedido para a **API FastAPI**.
3. A API salva o pedido no **PostgreSQL** com status inicial `PROCESSANDO`.
4. A API publica um evento no **Kafka** com o identificador do pedido.
5. O **worker** consome o evento do Kafka e simula o fluxo de processamento:
   - `PROCESSANDO` → `ENVIADO` → `ENTREGUE`
6. A cada mudança de status, o worker chama a API para atualizar o pedido.
7. A API, ao atualizar o status, envia uma mensagem pelo **WebSocket** correspondente ao pedido.
8. O **frontend** recebe a atualização em tempo real e exibe o novo status para o usuário.

### Como subir o ambiente com Docker

1. Certifique-se de ter **Docker** e **Docker Compose** instalados.
2. No diretório raiz do projeto (`PI`), execute:

```bash
docker compose up --build
```

3. Acesse o frontend em: `http://localhost:5173` (porta padrão do Vite).
4. Acesse a documentação da API em: `http://localhost:8000/docs`.

### Estrutura de Pastas (esperada)

- `backend/`
  - `app/`
    - `main.py`
    - `database.py`
    - `models.py`
    - `schemas.py`
    - `kafka_producer.py`
    - `websocket_manager.py`
  - `worker/`
    - `worker.py`
  - `requirements.txt`
  - `Dockerfile`
- `frontend/`
  - `src/`
    - `main.jsx`
    - `App.jsx`
  - `index.html`
  - `package.json`
  - `vite.config.js`
  - `Dockerfile`
- `docker-compose.yml`

### Objetivo Acadêmico

Este projeto foi construído para demonstrar:

- **Processamento assíncrono** com fila de mensageria.
- **Desacoplamento** entre API e processamento via **Kafka**.
- **Atualizações em tempo real** com **WebSocket**.
- **Boas práticas** de separação de responsabilidades (API, worker, frontend, banco, mensageria).

