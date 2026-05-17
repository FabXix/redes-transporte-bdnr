import csv
import os
import pydgraph

# ==========================================
# CONEXIÓN
# ==========================================
client_stub = pydgraph.DgraphClientStub("localhost:9080")
client = pydgraph.DgraphClient(client_stub)

# ==========================================
# SCHEMA
# ==========================================
schema = """
type Parada {
    nombre
    zona
    tipo
    precio
    ubicacion
    conecta_con
}

type Ruta {
    nombre
    zona_destino
    tiene_parada
    operada_por
}

type Medio {
    tipo
}

nombre: string @index(hash) .
zona_destino: string @index(hash) .
precio: float .
ubicacion: geo @index(geo) .

tiene_parada: [uid] @reverse .
operada_por: uid .
conecta_con: [uid]  .
zona: string .
tipo: string .

"""
# ==========================================
# CSV READER
# ==========================================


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

# ==========================================
# DELETE ALL
# ==========================================


def delete_all():
    client.alter(pydgraph.Operation(drop_all=True))
    print("Base de datos eliminada")


# ==========================================
# CREATE SCHEMA
# ==========================================
def create_schema():
    client.alter(pydgraph.Operation(schema=schema))
    print("Schema creado")


# ==========================================
# LOAD ALL DATA
# ==========================================
def load_all_data():

    # ======================================
    # MAPAS DE UID REALES
    # ======================================
    parada_uids = {}
    ruta_uids = {}
    medio_uids = {}

    # ======================================
    # CARGAR PARADAS
    # ======================================
    print("\n Cargando paradas...")

    parada_rows = read_csv("paradas.csv")

    parada_nodes = []

    for row in parada_rows:

        parada_nodes.append({
            "uid": f"_:parada_{row['id']}",
            "dgraph.type": "Parada",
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
            }
        })

    txn = client.txn()

    try:

        res = txn.mutate(set_obj=parada_nodes)
        txn.commit()

        for row in parada_rows:
            key = f"parada_{row['id']}"
            parada_uids[row["id"]] = res.uids[key]

        print(f"{len(parada_nodes)} paradas cargadas")

    finally:
        txn.discard()

    # ======================================
    # CARGAR RUTAS
    # ======================================
    print("\n Cargando rutas...")

    ruta_rows = read_csv("rutas.csv")

    ruta_nodes = []

    for row in ruta_rows:

        ruta_nodes.append({
            "uid": f"_:ruta_{row['id']}",
            "dgraph.type": "Ruta",
            "nombre": row["nombre"],
            "zona_destino": row["zona_destino"]
        })

    txn = client.txn()

    try:

        res = txn.mutate(set_obj=ruta_nodes)
        txn.commit()

        for row in ruta_rows:
            key = f"ruta_{row['id']}"
            ruta_uids[row["id"]] = res.uids[key]

        print(f"{len(ruta_nodes)} rutas cargadas")

    finally:
        txn.discard()

    # ======================================
    # CARGAR MEDIOS
    # ======================================
    print("\n Cargando medios...")

    medio_rows = read_csv("medios.csv")

    medio_nodes = []

    for row in medio_rows:

        medio_nodes.append({
            "uid": f"_:medio_{row['id']}",
            "dgraph.type": "Medio",
            "tipo": row["tipo"]
        })

    txn = client.txn()

    try:

        res = txn.mutate(set_obj=medio_nodes)
        txn.commit()

        for row in medio_rows:
            key = f"medio_{row['id']}"
            medio_uids[row["id"]] = res.uids[key]

        print(f"{len(medio_nodes)} medios cargados")

    finally:
        txn.discard()

    # ======================================
    # RELACIÓN RUTA -> PARADA
    # ======================================
    print("\n Cargando relación RUTA -> PARADA")

    para_en_rows = read_csv("para_en.csv")

    edges = []

    for row in para_en_rows:

        edges.append({
            "uid": ruta_uids[row["ruta_id"]],
            "tiene_parada": {
                "uid": parada_uids[row["parada_id"]]
            }
        })

    txn = client.txn()

    try:

        txn.mutate(set_obj=edges)
        txn.commit()

        print(f" {len(edges)} relaciones tiene_parada cargadas")

    finally:
        txn.discard()

    # ======================================
    # RELACIÓN RUTA -> MEDIO
    # ======================================
    print("\n Cargando relación RUTA -> MEDIO")

    operada_rows = read_csv("operada_por.csv")

    edges = []

    for row in operada_rows:

        edges.append({
            "uid": ruta_uids[row["ruta_id"]],
            "operada_por": {
                "uid": medio_uids[row["medio_id"]]
            }
        })

    txn = client.txn()

    try:

        txn.mutate(set_obj=edges)
        txn.commit()

        print(f"{len(edges)} relaciones operada_por cargadas")

    finally:
        txn.discard()

    # ======================================
    # RELACIÓN PARADA -> PARADA
    # ======================================
    print("\n Cargando relación PARADA -> PARADA")

    conecta_rows = read_csv("conecta_con.csv")

    edges = []

    for row in conecta_rows:

        edges.append({
            "uid": parada_uids[row["parada_origen_id"]],
            "conecta_con": {
                "uid": parada_uids[row["parada_destino_id"]]
            }
        })

    txn = client.txn()

    try:

        txn.mutate(set_obj=edges)
        txn.commit()

        print(f"{len(edges)} relaciones conecta_con cargadas")

    finally:
        txn.discard()


# ==========================================
# MAIN
# ==========================================
def dgraph_populate():



    delete_all()
    create_schema()
    load_all_data()


    client_stub.close()


# ==========================================
# EXECUTE
# ==========================================
if __name__ == "__main__":
    dgraph_populate()
