from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from datetime import datetime
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

#os.environ para despliegue. Descomente cuando ya probó todo local.
client = MongoClient(os.environ["MONGO_URL"])
# TODO: conectarse al cluster Admonsis  

# TODO: conectarse a la base de datos Admonsis  
# db = client["ISIS*******"]
db = client["ISIS2304E27202620"]


@app.get("/")
def inicio():
    return {"estado": "API funcionando correctamente"}

@app.get("/conductor/{id}/comentarios")
def get_comentarios(id:int):
    lista = db["comentarios"].aggregate([
        {"$match": {"receptor": id,"es_conductor" : 1}},
        {"$group": {
            "_id": None,
            "total": {"$sum": 1},
            "promedio": {"$avg": "$calificacion"}
        }},
        {"$lookup": {
            "from": "comentarios",
            "localField": "comentarios",
            "foreignField": "_id",
            "pipeline": [
                {"$unwind": "$comentarios"},
                {"$group": {
                    "_id": None,
                    "porcentage_respondido": {
                        "$sum": "total"/{{"$in": [id]}} * 100
                    }
                }}
            ],
            "as": "respuestas"
        }},
        {"$project": {"_id":0, "total":1, "promedio":1, "porcentage_respondido": 1}}
    ])
    return (lista)

@app.get("/estudiante/{id}/comentarios")
def get_estudiantes(id:int):
    lista = db["comentarios"].aggregate([
        {"$match": {"mensajero": id,"es_conductor" : 1}},
        {"$group": {
            "_id": None,
            "total": {"$sum": 1},
            "promedio": {"$avg": "$calificacion"}
        }},
        {"$lookup": {
            "from": "comentarios",
            "localField": "comentarios",
            "foreignField": "_id",
            "pipeline": [
                {"$unwind": "$comentarios"},
                {"$group": {
                    "_id": None,
                    "cantidad_respondido": {
                        "$sum": {{"$elemMatch": {"$ne": id}}}
                    }
                }}
            ],
            "as": "respuestas"
        }},
        {"$lookup": {
            "from":"comentarios",
            "pipeline": [
                {"$group": {
                    "_id": None,
                    "promedio_recivido": {"$avg": "$calificacion"}
                    }}
            ]}},
        {"$project": {"_id":0, "total":1, "promedio":1, "porcentage_respondido": 1,"promedio_recivido":1}}
    ])
    return lista
