import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MongoDBClient:
    """Cliente para conexão com MongoDB"""
    
    _instance: Optional['MongoDBClient'] = None
    _client: Optional[MongoClient] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self.connect()
    
    def connect(self):
        """Estabelece conexão com MongoDB"""
        try:
            mongo_host = os.getenv("MONGO_HOST", "localhost")
            mongo_port = int(os.getenv("MONGO_PORT", "27017"))
            mongo_db = os.getenv("MONGO_DB", "transflow")
            
            connection_string = f"mongodb://{mongo_host}:{mongo_port}/"
            
            self._client = MongoClient(
                connection_string,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=10000
            )
            
            # Testa a conexão
            self._client.admin.command('ping')
            
            self._db = self._client[mongo_db]
            
            logger.info(f"✅ Conectado ao MongoDB: {mongo_host}:{mongo_port}/{mongo_db}")
            
        except ConnectionFailure as e:
            logger.error(f"❌ Erro ao conectar ao MongoDB: {e}")
            raise
        except Exception as e:
            logger.error(f"❌ Erro inesperado ao conectar ao MongoDB: {e}")
            raise
    
    def get_database(self):
        """Retorna a instância do banco de dados"""
        if self._db is None:
            self.connect()
        return self._db
    
    def get_collection(self, collection_name: str):
        """Retorna uma coleção específica"""
        db = self.get_database()
        return db[collection_name]
    
    def close(self):
        """Fecha a conexão com MongoDB"""
        if self._client:
            self._client.close()
            logger.info("🔌 Conexão com MongoDB fechada")


# Instância global
mongo_client = MongoDBClient()


def get_mongo_db():
    """Dependência para usar no FastAPI"""
    return mongo_client.get_database()


def get_corridas_collection():
    """Retorna a coleção de corridas"""
    return mongo_client.get_collection("corridas")
