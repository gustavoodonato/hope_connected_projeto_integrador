"""
Conexão com o MongoDB.

Variáveis de ambiente:
    MONGO_URI       (padrão: mongodb://localhost:27017)
    MONGO_DATABASE  (padrão: hope_connected_nosql)

A biblioteca pymongo só é importada quando alguém pede o banco.
"""
import os

_cliente = None


def get_mongo_db():
    global _cliente
    from pymongo import MongoClient

    if _cliente is None:
        # o MongoClient só conecta de verdade na primeira consulta
        _cliente = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"))
    return _cliente[os.environ.get("MONGO_DATABASE", "hope_connected_nosql")]
