import csv
import os
from pymongo import MongoClient

map_medios = {}
map_paradas = {}
map_rutas = {}
# ----------------------------------
# LECTOR CSV
# ----------------------------------
def read_csv(filename):


    BASE_DIR = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "data")
    )

    path = os.path.join(BASE_DIR, filename)

    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        headers = [h.strip().replace("\ufeff", "") for h in reader.fieldnames]
        reader.fieldnames = headers

        rows = []

        for row in reader:
            clean = {}

            for key, value in row.items():
                clean_key = key.strip().replace("\ufeff", "")
                clean_value = value.strip() if value else ""

                clean[clean_key] = clean_value

            rows.append(clean)

        return rows


# ----------------------------------
# MEDIOS
# ----------------------------------
def load_medios(db):
    db["medio"].delete_many({})

    rows = read_csv("medios.csv")

    for row in rows:
        result = db["medio"].insert_one({
            "tipo": row["tipo"],
            "id_local": row["id_local"],
            "rutas": []
        })

        map_medios[row["id"]] = result.inserted_id

    print("Medios cargados")


# ----------------------------------
# PARADAS
# ----------------------------------
def load_paradas(db):
    db["parada"].delete_many({})

    rows = read_csv("paradas.csv")

    for row in rows:
        result = db["parada"].insert_one({
            "nombre": row["nombre"],
            "zona": row["zona"],
            "tipo": row["tipo"],
            "precio": float(row["precio"]),
            "ubicacion": {
                "type": "Point",
                "coordinates": [
                    float(row["longitud"]),
                    float(row["latitud"])
                ]
            },
            "conexiones": []
        })

        map_paradas[row["id"]] = result.inserted_id

    db["parada"].create_index([("ubicacion", "2dsphere")])
    db["parada"].create_index("zona")

    print("Paradas cargadas")


# ----------------------------------
# RUTAS
# ----------------------------------
def load_rutas(db):
    db["ruta"].delete_many({})

    rows = read_csv("rutas.csv")

    for row in rows:
        result = db["ruta"].insert_one({
            "nombre": row["nombre"],
            "zona_destino": row["zona_destino"],
            "paradas": [],
            "medio": None
        })

        map_rutas[row["id"]] = result.inserted_id

    db["ruta"].create_index("zona_destino")

    print("Rutas cargadas")


# ----------------------------------
# RELACIÓN PARA_EN
# ----------------------------------
def load_para_en(db):
    rows = read_csv("para_en.csv")

    for row in rows:
        db["ruta"].update_one(
            {"_id": map_rutas[row["ruta_id"]]},
            {
                "$push": {
                    "paradas": {
                        "id_parada": map_paradas[row["parada_id"]],
                        "orden": int(row["orden"]),
                        "hora": row["hora"]
                    }
                }
            }
        )

    db["ruta"].create_index([
        ("paradas.id_parada", 1),
        ("paradas.orden", 1)
    ])

    print("Relación para_en cargada")


# ----------------------------------
# RELACIÓN OPERADA_POR
# ----------------------------------
def load_operada_por(db):
    rows = read_csv("operada_por.csv")

    for row in rows:
        ruta_oid = map_rutas[row["ruta_id"]]
        medio_oid = map_medios[row["medio_id"]]

        # guardar medio dentro de ruta
        db["ruta"].update_one(
            {"_id": ruta_oid},
            {
                "$set": {
                    "medio": medio_oid
                }
            }
        )

        # guardar ruta dentro de medio
        db["medio"].update_one(
            {"_id": medio_oid},
            {
                "$push": {
                    "rutas": ruta_oid
                }
            }
        )

    print("Relación operada_por cargada")


# ----------------------------------
# RELACIÓN CONECTA_CON
# ----------------------------------
def load_conecta_con(db):
    rows = read_csv("conecta_con.csv")

    for row in rows:
        db["parada"].update_one(
            {"_id": map_paradas[row["parada_origen_id"]]},
            {
                "$push": {
                    "conexiones": map_paradas[row["parada_destino_id"]]
                }
            }
        )

    print("Relación conecta_con cargada")


# ----------------------------------
# MAIN
# ----------------------------------
def mongo_populate(db,client):
  
    db["medio"].drop()
    db["parada"].drop()
    db["ruta"].drop()

    load_medios(db)
    load_paradas(db)
    load_rutas(db)

    load_para_en(db)
    load_operada_por(db)
    load_conecta_con(db)

    print("Base de datos cargada correctamente")


def delete_data(db):
    db["medio"].delete_many({})
    db["parada"].delete_many({})
    db["ruta"].delete_many({})
    print("Datos eliminados correctamente")

if __name__ == "__main__":
    mongo_populate()
