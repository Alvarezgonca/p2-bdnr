import os
import json
import logging
from faststream.rabbit import RabbitBroker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CorridaProducer:
    """Produtor de eventos de corridas finalizadas"""
    
    def __init__(self):
        self.broker = None
        self.queue_name = os.getenv("RABBITMQ_QUEUE", "corridas_finalizadas")
    
    async def connect(self):
        """Conecta ao RabbitMQ"""
        try:
            rabbitmq_host = os.getenv("RABBITMQ_HOST", "localhost")
            rabbitmq_port = os.getenv("RABBITMQ_PORT", "5672")
            rabbitmq_user = os.getenv("RABBITMQ_USER", "guest")
            rabbitmq_password = os.getenv("RABBITMQ_PASSWORD", "guest")
            
            rabbitmq_url = (
                f"amqp://{rabbitmq_user}:{rabbitmq_password}"
                f"@{rabbitmq_host}:{rabbitmq_port}/"
            )
            
            self.broker = RabbitBroker(rabbitmq_url)
            await self.broker.connect()
            
            logger.info(f"✅ Producer conectado ao RabbitMQ: {rabbitmq_host}:{rabbitmq_port}")
            
        except Exception as e:
            logger.error(f"❌ Erro ao conectar producer ao RabbitMQ: {e}")
            raise
    
    async def publicar_corrida_finalizada(self, corrida_data: dict):
        """
        Publica evento de corrida finalizada no RabbitMQ
        
        Args:
            corrida_data: Dados da corrida finalizada
        """
        try:
            if self.broker is None:
                await self.connect()
            
            # Converte data_criacao para string se necessário
            if "data_criacao" in corrida_data and corrida_data["data_criacao"]:
                corrida_data["data_criacao"] = str(corrida_data["data_criacao"])
            
            message = json.dumps(corrida_data, ensure_ascii=False)
            
            await self.broker.publish(
                message=message,
                queue=self.queue_name
            )
            
            logger.info(
                f"📤 Evento publicado: corrida {corrida_data.get('id_corrida')} "
                f"- Motorista: {corrida_data.get('motorista', {}).get('nome')} "
                f"- Valor: R$ {corrida_data.get('valor_corrida'):.2f}"
            )
            
        except Exception as e:
            logger.error(f"❌ Erro ao publicar evento: {e}")
            raise
    
    async def close(self):
        """Fecha a conexão com RabbitMQ"""
        if self.broker:
            await self.broker.close()
            logger.info("🔌 Producer desconectado do RabbitMQ")


# Instância global
producer = CorridaProducer()


async def get_producer() -> CorridaProducer:
    """Dependência para usar no FastAPI"""
    if producer.broker is None:
        await producer.connect()
    return producer
