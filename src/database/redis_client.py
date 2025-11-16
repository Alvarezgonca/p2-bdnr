import os
import redis
from redis.exceptions import ConnectionError, RedisError
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RedisClient:
    """Cliente para conexão com Redis"""
    
    _instance: Optional['RedisClient'] = None
    _client: Optional[redis.Redis] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self.connect()
    
    def connect(self):
        """Estabelece conexão com Redis"""
        try:
            redis_host = os.getenv("REDIS_HOST", "localhost")
            redis_port = int(os.getenv("REDIS_PORT", "6379"))
            
            self._client = redis.Redis(
                host=redis_host,
                port=redis_port,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5
            )
            
            # Testa a conexão
            self._client.ping()
            
            logger.info(f"✅ Conectado ao Redis: {redis_host}:{redis_port}")
            
        except ConnectionError as e:
            logger.error(f"❌ Erro ao conectar ao Redis: {e}")
            raise
        except Exception as e:
            logger.error(f"❌ Erro inesperado ao conectar ao Redis: {e}")
            raise
    
    def get_client(self) -> redis.Redis:
        """Retorna o cliente Redis"""
        if self._client is None:
            self.connect()
        return self._client
    
    def get_saldo(self, motorista: str) -> float:
        """Obtém o saldo de um motorista"""
        try:
            key = f"saldo:{motorista.lower()}"
            saldo = self._client.get(key)
            
            if saldo is None:
                # Inicializa com saldo zero se não existir
                self._client.set(key, "0.0")
                return 0.0
            
            return float(saldo)
            
        except RedisError as e:
            logger.error(f"❌ Erro ao obter saldo do Redis: {e}")
            raise
    
    def set_saldo(self, motorista: str, valor: float) -> bool:
        """Define o saldo de um motorista"""
        try:
            key = f"saldo:{motorista.lower()}"
            self._client.set(key, str(valor))
            logger.info(f"💰 Saldo de {motorista} definido para R$ {valor:.2f}")
            return True
            
        except RedisError as e:
            logger.error(f"❌ Erro ao definir saldo no Redis: {e}")
            raise
    
    def incrementar_saldo(self, motorista: str, valor: float) -> float:
        """
        Incrementa o saldo de um motorista de forma atômica
        Usa WATCH, MULTI, EXEC para garantir atomicidade
        """
        try:
            key = f"saldo:{motorista.lower()}"
            pipe = self._client.pipeline()
            
            max_tentativas = 10
            for tentativa in range(max_tentativas):
                try:
                    # WATCH: monitora a chave para mudanças
                    pipe.watch(key)
                    
                    # Obtém o saldo atual
                    saldo_atual = pipe.get(key)
                    if saldo_atual is None:
                        saldo_atual = 0.0
                    else:
                        saldo_atual = float(saldo_atual)
                    
                    # Calcula o novo saldo
                    novo_saldo = saldo_atual + valor
                    
                    # MULTI: inicia transação
                    pipe.multi()
                    pipe.set(key, str(novo_saldo))
                    
                    # EXEC: executa a transação
                    pipe.execute()
                    
                    logger.info(
                        f"💰 Saldo de {motorista} atualizado: "
                        f"R$ {saldo_atual:.2f} → R$ {novo_saldo:.2f} "
                        f"(+R$ {valor:.2f})"
                    )
                    
                    return novo_saldo
                    
                except redis.WatchError:
                    # Alguém modificou a chave durante a transação
                    logger.warning(
                        f"⚠️ Tentativa {tentativa + 1}/{max_tentativas}: "
                        f"Conflito ao atualizar saldo de {motorista}"
                    )
                    continue
                finally:
                    pipe.reset()
            
            raise Exception(
                f"Não foi possível atualizar o saldo após {max_tentativas} tentativas"
            )
            
        except RedisError as e:
            logger.error(f"❌ Erro ao incrementar saldo no Redis: {e}")
            raise
    
    def close(self):
        """Fecha a conexão com Redis"""
        if self._client:
            self._client.close()
            logger.info("🔌 Conexão com Redis fechada")


# Instância global
redis_client = RedisClient()


def get_redis_client() -> redis.Redis:
    """Dependência para usar no FastAPI"""
    return redis_client.get_client()


def inicializar_saldos_exemplo():
    """Inicializa alguns saldos de exemplo"""
    try:
        redis_client.set_saldo("carla", 100.0)
        redis_client.set_saldo("joao", 200.0)
        redis_client.set_saldo("maria", 150.0)
        redis_client.set_saldo("pedro", 180.0)
        logger.info("✅ Saldos de exemplo inicializados")
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar saldos: {e}")
