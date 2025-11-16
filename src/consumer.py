import os
import json
import asyncio
import logging
from faststream import FastStream
from faststream.rabbit import RabbitBroker
from datetime import datetime

# Import dos clientes de banco de dados
import sys
sys.path.append('/app')

from src.database.mongo_client import get_corridas_collection
from src.database.redis_client import redis_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Configuração do RabbitMQ
rabbitmq_host = os.getenv("RABBITMQ_HOST", "localhost")
rabbitmq_port = os.getenv("RABBITMQ_PORT", "5672")
rabbitmq_user = os.getenv("RABBITMQ_USER", "guest")
rabbitmq_password = os.getenv("RABBITMQ_PASSWORD", "guest")
queue_name = os.getenv("RABBITMQ_QUEUE", "corridas_finalizadas")

rabbitmq_url = (
    f"amqp://{rabbitmq_user}:{rabbitmq_password}"
    f"@{rabbitmq_host}:{rabbitmq_port}/"
)

# Cria o broker RabbitMQ
broker = RabbitBroker(rabbitmq_url)
app = FastStream(broker)


@broker.subscriber(queue_name)
async def processar_corrida_finalizada(message: str):
    """
    Consumer que processa eventos de corridas finalizadas
    
    1. Recebe o evento do RabbitMQ
    2. Atualiza o saldo do motorista no Redis (com atomicidade)
    3. Registra/atualiza a corrida no MongoDB
    """
    try:
        # Parse da mensagem
        corrida_data = json.loads(message)
        
        id_corrida = corrida_data.get("id_corrida")
        motorista_nome = corrida_data.get("motorista", {}).get("nome")
        valor_corrida = corrida_data.get("valor_corrida")
        
        logger.info(
            f"📥 Processando corrida {id_corrida} "
            f"- Motorista: {motorista_nome} "
            f"- Valor: R$ {valor_corrida:.2f}"
        )
        
        # 1. Atualizar saldo do motorista no Redis (com atomicidade)
        try:
            novo_saldo = redis_client.incrementar_saldo(motorista_nome, valor_corrida)
            logger.info(f"✅ Saldo atualizado no Redis para {motorista_nome}: R$ {novo_saldo:.2f}")
        except Exception as e:
            logger.error(f"❌ Erro ao atualizar saldo no Redis: {e}")
            raise
        
        # 2. Registrar corrida no MongoDB
        try:
            collection = get_corridas_collection()
            
            # Adiciona timestamp se não existir
            if "data_criacao" not in corrida_data or not corrida_data["data_criacao"]:
                corrida_data["data_criacao"] = datetime.utcnow()
            elif isinstance(corrida_data["data_criacao"], str):
                # Converte string de volta para datetime se necessário
                try:
                    corrida_data["data_criacao"] = datetime.fromisoformat(
                        corrida_data["data_criacao"].replace("Z", "+00:00")
                    )
                except:
                    corrida_data["data_criacao"] = datetime.utcnow()
            
            # Verifica se a corrida já existe (idempotência)
            corrida_existente = collection.find_one({"id_corrida": id_corrida})
            
            if corrida_existente:
                # Atualiza corrida existente
                collection.update_one(
                    {"id_corrida": id_corrida},
                    {"$set": corrida_data}
                )
                logger.info(f"🔄 Corrida {id_corrida} atualizada no MongoDB")
            else:
                # Insere nova corrida
                collection.insert_one(corrida_data)
                logger.info(f"✅ Corrida {id_corrida} registrada no MongoDB")
                
        except Exception as e:
            logger.error(f"❌ Erro ao registrar corrida no MongoDB: {e}")
            raise
        
        logger.info(f"✅ Corrida {id_corrida} processada com sucesso!")
        
    except json.JSONDecodeError as e:
        logger.error(f"❌ Erro ao decodificar mensagem JSON: {e}")
    except Exception as e:
        logger.error(f"❌ Erro ao processar corrida: {e}")
        raise


@app.on_startup
async def on_startup():
    """Executado quando o consumer inicia"""
    logger.info("🚀 Consumer iniciado e aguardando mensagens...")
    logger.info(f"📡 Conectado ao RabbitMQ: {rabbitmq_host}:{rabbitmq_port}")
    logger.info(f"📬 Escutando fila: {queue_name}")


@app.on_shutdown
async def on_shutdown():
    """Executado quando o consumer é encerrado"""
    logger.info("🛑 Consumer encerrado")


if __name__ == "__main__":
    # Inicia o consumer
    asyncio.run(app.run())
