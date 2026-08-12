# ⚙️ Async Batch Report Engine (Bovespa / Nasdaq Financial Processing)

[![Python Django CI](https://github.com/GeovaneParedes/async-batch-report-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/GeovaneParedes/async-batch-report-engine/actions/workflows/ci.yml)
![Python Version](https://img.shields.io/badge/python-3.12-blue.svg)
![Django Version](https://img.shields.io/badge/django-5.0-green.svg)
![Celery](https://img.shields.io/badge/celery-5.3-green.svg)
![Redis](https://img.shields.io/badge/redis-7.0-red.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

Motor de processamento assíncrono em lote de alta performance em **Python 3.12 / Django**, capaz de ingerir, validar e analisar grandes volumes de dados financeiros (Bovespa / Nasdaq) de milhões de linhas de forma streaming (*chunk-by-chunk*), com **Celery**, **Redis** e notificações em tempo real via **WebSockets (Django Channels)**.

---

## 🎯 Objetivo & Cenário de Arquitetura

1. **Inscrição & Resposta Instantânea (`202 Accepted`):**
   - O cliente envia um arquivo volumoso de cotações/transações via API REST (`POST /api/v1/reports/upload`).
   - O servidor registra a tarefa no banco de dados, despacha um job assíncrono para o **Celery** e responde imediatamente em poucos milissegundos com HTTP `202 Accepted` e o `task_id`.
2. **Processamento Assíncrono Streaming (Low Memory Footprint):**
   - Os workers do Celery utilizam **Pandas Streaming** (`chunksize=10_000`) para ler e processar o arquivo em partes sem carregar todo o arquivo na RAM.
   - Cálculo de métricas em lote (Média móvel, Maior/Menor cotação, Volume negociado e Alertas de volatilidade).
3. **Notificação de Progresso em Tempo Real (WebSockets / Channels):**
   - Conforme cada chunk é processado, o Celery dispara atualizações via **Redis Channel Layer** diretamente para a conexão WebSocket do usuário (`ws/reports/{task_id}/`).
   - Barra de progresso ao vivo na interface de frontend (0% ➔ 25% ➔ 50% ➔ 100%).
4. **Relatório Final & Download (`200 OK`):**
   - Ao concluir, o status da tarefa é alterado para `COMPLETED` e o resumo do relatório é serializado e salvo, ficando disponível para download em CSV/JSON.

---

## 🛠️ Stack Tecnológica

- **Backend Framework:** Python 3.12+ com Django 5.x & Django REST Framework (DRF)
- **ASGI WebSockets Server:** Django Channels + Daphne
- **Fila Assíncrona & Tasks:** Celery 5.x
- **Message Broker & In-Memory Store:** Redis 7.x
- **Processamento de Dados:** Pandas / NumPy (Batch Processing)
- **Banco de Dados:** PostgreSQL 16
- **Ambiente Containerizado:** Docker & Docker Compose

---

## 🏗️ Estrutura do Projeto

```text
async-batch-report-engine/
├── .github/
│   └── workflows/
│       └── ci.yml                 # Pipeline CI/CD com Linting e Testes
├── docker/
│   ├── entrypoint.sh              # Script de entrada para migrações e workers
│   └── Dockerfile                 # Multi-stage Dockerfile
├── engine_project/                # Configurações do Django & ASGI Channels
│   ├── __init__.py
│   ├── asgi.py                    # Suporte a WebSockets
│   ├── celery.py                  # Configuração do Celery
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── reports/                       # Aplicação Django Principal
│   ├── consumers.py               # WebSocket Consumer (Progresso em tempo real)
│   ├── models.py                  # ReportJob, ReportMetric, TransactionData
│   ├── routing.py                 # Roteamento WebSocket
│   ├── serializers.py             # DRF Serializers
│   ├── tasks.py                   # Celery Batch Processing Jobs
│   ├── urls.py
│   └── views.py                   # Upload & Status endpoints
├── tests/                         # Suíte de Testes Unitários e de Integração
│   └── test_reports.py
├── docker-compose.yml
├── manage.py
├── requirements.txt
└── README.md
```

---

## 🚀 Como Executar Localmente via Docker Compose

### 1. Clonar o Repositório
```bash
git clone git@github.com:GeovaneParedes/async-batch-report-engine.git
cd async-batch-report-engine
```

### 2. Subir os Containers (Django + Celery + Redis + Postgres + Daphne)
```bash
docker compose up -d --build
```

### 3. Testar o Upload e WebSocket
- **Swagger / OpenAPI:** `http://localhost:8000/api/docs/`
- **WebSocket Endpoint:** `ws://localhost:8000/ws/reports/{task_id}/`

---

## 🧪 Executando a Suíte de Testes

```bash
docker compose exec web pytest
```

---

## 📄 Licença
Este projeto é de código aberto sob a licença [MIT](LICENSE).
