# 🚗 TransFlow - Sistema de Gerenciamento de Corridas Urbanas

Protótipo de backend para gerenciar corridas urbanas com MongoDB, Redis, RabbitMQ e FastAPI.

## 📁 Estrutura do Projeto

```
transflow/
├── src/
│   ├── main.py                # FastAPI (rotas e endpoints)
│   ├── producer.py            # Publica eventos no RabbitMQ
│   ├── consumer.py            # Consome eventos e processa
│   ├── database/
│   │   ├── mongo_client.py    # Conexão MongoDB
│   │   └── redis_client.py    # Conexão Redis
│   └── models/
│       └── corrida_model.py   # Modelos Pydantic
├── docker-compose.yml         # Orquestração (4 containers)
├── Dockerfile
└── requirements.txt
```

## 🚀 Como Executar

```bash
docker-compose up --build
```

Acesse: **http://localhost:8000/docs**

## 📡 Endpoints

### MongoDB - Corridas
- `POST /corridas` - Cadastra corrida
- `GET /corridas` - Lista todas
- `GET /corridas/{pagamento}` - Filtra por forma de pagamento

### Redis - Saldo
- `GET /saldo/{motorista}` - Consulta saldo

**Exemplo de documento:**
```json
{
  "id_corrida": "abc123",
  "passageiro": {"nome": "João", "telefone": "99999-1111"},
  "motorista": {"nome": "Carla", "nota": 4.8},
  "origem": "Centro",
  "destino": "Inoã",
  "valor_corrida": 35.50,
  "forma_pagamento": "DigitalCoin"
}
```

## 🧪 Testes

```bash
# 1. Cadastrar corrida
curl -X POST http://localhost:8000/corridas \
  -H "Content-Type: application/json" \
  -d '{
    "passageiro": {"nome": "João", "telefone": "99999-1111"},
    "motorista": {"nome": "carla", "nota": 4.8},
    "origem": "Centro",
    "destino": "Inoã",
    "valor_corrida": 35.50,
    "forma_pagamento": "DigitalCoin"
  }'

# 2. Aguardar 2-3s (processamento assíncrono)

# 3. Consultar saldo
curl http://localhost:8000/saldo/carla
```

## �️ Arquitetura

```
Cliente → FastAPI → RabbitMQ → Consumer → [Redis + MongoDB]
                                            ↓
                                    Saldo atualizado
```

**Fluxo:**
1. Cliente cadastra corrida (POST /corridas)
2. API publica evento no RabbitMQ
3. Consumer consome evento
4. Atualiza saldo no Redis (atomicidade WATCH/MULTI/EXEC)
5. Registra corrida no MongoDB

## 🎯 Funcionalidades Implementadas

### 1️⃣ MongoDB - Cadastro e Consulta (2,0 pts)
- POST/GET com filtro por forma de pagamento
- Validação com Pydantic
- Estrutura completa de documento

### 2️⃣ Redis - Controle de Saldo (2,0 pts)
- Armazenamento: `saldo:motorista`
- **Atomicidade com WATCH/MULTI/EXEC**
- Atualização automática ao concluir corrida
- Saldos iniciais: Carla R$ 100, João R$ 200

### 3️⃣ RabbitMQ - Processamento Assíncrono (3,0 pts)
- Producer publica "corrida_finalizada"
- Consumer com FastStream
- Processamento em tempo real
- Logs detalhados de cada etapa

### 4️⃣ Docker Compose (1,0 pt)
- 4 containers: app (API+Consumer), mongo, redis, rabbitmq
- Health checks configurados
- Persistência com volumes

**Total: 8,0/8,0 pontos** ✅

## 📸 Evidências de Funcionamento

### 1. Docker Compose - Sistema em Execução
![Docker Compose Up](prints/docker.png)

**O que mostra:** Comando `docker-compose up` executado com sucesso, exibindo os 4 containers rodando:
- `transflow_mongo` - MongoDB na porta 27018
- `transflow_redis` - Redis na porta 6380  
- `transflow_rabbitmq` - RabbitMQ nas portas 5672/15672
- `transflow_app` - API + Consumer na porta 8000

**Importância:** Comprova que toda a infraestrutura está configurada e operacional.

---

### 2. Swagger UI - Documentação Interativa da API
![Swagger UI](prints/docs.png)

**O que mostra:** Interface Swagger em `http://localhost:8000/docs` exibindo todos os endpoints disponíveis:
- **Corridas** (POST, GET, GET com filtro)
- **Saldo** (GET por motorista)
- **Health** (verificação de saúde)

**Importância:** Demonstra a documentação automática do FastAPI e interface para testes interativos.

---

### 3. POST /corridas - Cadastro de Nova Corrida
![POST Corrida](prints/201.png)

**O que mostra:** Requisição POST bem-sucedida retornando:
- **Status Code 201** (Created)
- **id_corrida** gerado automaticamente (ex: "c5a92c74")
- Dados completos da corrida cadastrada
- Passageiro, motorista, origem, destino, valor e forma de pagamento

**Importância:** Prova que o MongoDB está armazenando documentos corretamente e a API está validando dados com Pydantic.

---

### 4. GET /saldo - Consulta de Saldo Atualizado
![GET Saldo](prints/saldos.png)

**O que mostra:** Resposta da consulta GET `/saldo/carla` exibindo:
- **Status Code 200** (OK)
- Saldo atualizado do motorista (ex: R$ 145.50)
- Valor incrementado após processamento assíncrono da corrida

**Importância:** Comprova que:
- O Redis está armazenando e retornando saldos corretamente
- O consumer processou o evento do RabbitMQ
- A atomicidade (WATCH/MULTI/EXEC) funcionou na atualização

---

### 5. RabbitMQ Management UI - Fila de Mensagens
![RabbitMQ UI](prints/RabbitMQ.png)

**O que mostra:** Interface web do RabbitMQ em `http://localhost:15672` exibindo:
- Fila `corridas_finalizadas` criada e ativa
- Estatísticas de mensagens (ready, unacked, total)
- Status da conexão e consumers ativos

**Importância:** Demonstra que:
- O RabbitMQ está funcionando como message broker
- A fila foi criada corretamente pelo producer
- O consumer está conectado e processando mensagens em tempo real

## 🔗 Acessos

| Interface | URL | Credenciais |
|-----------|-----|-------------|
| API REST | http://localhost:8000 | - |
| Swagger UI | http://localhost:8000/docs | - |
| RabbitMQ UI | http://localhost:15672 | guest/guest |
| MongoDB | localhost:27018 | - |
| Redis | localhost:6380 | - |

## 🔐 Atomicidade no Redis

```python
pipe = redis_client.pipeline()
pipe.watch(key)              # Monitora mudanças
saldo_atual = pipe.get(key)
novo_saldo = saldo_atual + valor
pipe.multi()                 # Inicia transação
pipe.set(key, novo_saldo)
pipe.execute()               # Executa atomicamente
```

Garante que múltiplos consumers possam processar corridas simultaneamente sem race conditions.

## 🛠️ Tecnologias

- Python 3.11
- FastAPI
- MongoDB 7.0
- Redis 7
- RabbitMQ 3.12
- FastStream
- Docker & Docker Compose
- Pydantic


---
