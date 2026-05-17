# ==========================================
# CASSANDRA POPULATE
# ==========================================

import csv
import os
import random

from cassandra.cluster import Cluster
from datetime import datetime, timedelta

# ==========================================
# CONEXIÓN
# ==========================================

cluster = Cluster(["127.0.0.1"])
session = cluster.connect()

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
# DROP ALL
# ==========================================


def cql_dropall():

    session.execute("DROP KEYSPACE IF EXISTS rutas_transporte")
    print("Keyspace eliminado")

# ==========================================
# CREATE KEYSPACE
# ==========================================


def create_keyspace():

    session.execute("""
    CREATE KEYSPACE IF NOT EXISTS rutas_transporte
    WITH replication = {
        'class': 'SimpleStrategy',
        'replication_factor': 1
    }
    """)

    session.set_keyspace("rutas_transporte")
    print("Keyspace creado")

# ==========================================
# CREATE TABLES
# ==========================================


def create_tables():

    # ======================================
    # HISTORIAL USUARIO
    # ======================================

    session.execute("""
    CREATE TABLE IF NOT EXISTS historial_uso_rutas (

        usuario_id int,
        fecha timestamp,
        ruta_id int,
        ruta_nombre text,
        zona_destino text,

        PRIMARY KEY ((usuario_id), fecha)

    ) WITH CLUSTERING ORDER BY (fecha DESC)
    """)

    # ======================================
    # ACTIVIDAD POR ZONA
    # ======================================

    session.execute("""
    CREATE TABLE IF NOT EXISTS actividad_zona (

        zona text,
        fecha timestamp,
        usuario_id int,
        usuario_nombre text,
        ruta_id int,
        ruta_nombre text,

        PRIMARY KEY ((zona), fecha, usuario_id)

    ) WITH CLUSTERING ORDER BY (fecha DESC)
    """)

    print("Tablas creadas")

# ==========================================
# LOAD DATA
# ==========================================


def load_data():

    usuarios = read_csv("usuarios.csv")
    rutas = read_csv("rutas.csv")
    uso_ruta = read_csv("uso_ruta.csv")

    usuarios_map = {
        u["id"]: u["nombre"]
        for u in usuarios
    }

    rutas_map = {
        r["id"]: {
            "nombre": r["nombre"],
            "zona_destino": r["zona_destino"]
        }
        for r in rutas
    }

    print("Insertando historial...")

    for row in uso_ruta:

        usuario_id = int(row["usuario_id"])
        ruta_id = row["ruta_id"]

        usuario_nombre = usuarios_map[str(usuario_id)]

        ruta = rutas_map[ruta_id]

        # generar historial
        for i in range(15):

            fecha = datetime.now() - timedelta(
                days=random.randint(0, 30),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )

            # ==================================
            # HISTORIAL USUARIO
            # ==================================

            session.execute("""
            INSERT INTO historial_uso_rutas (

                usuario_id,
                fecha,
                ruta_id,
                ruta_nombre,
                zona_destino

            )
            VALUES (%s, %s, %s, %s, %s)
            """, (
                usuario_id,
                fecha,
                int(ruta_id),
                ruta["nombre"],
                ruta["zona_destino"]
            ))

            # ==================================
            # ACTIVIDAD ZONA
            # ==================================

            session.execute("""
            INSERT INTO actividad_zona (

                zona,
                fecha,
                usuario_id,
                usuario_nombre,
                ruta_id,
                ruta_nombre

            )
            VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                ruta["zona_destino"],
                fecha,
                usuario_id,
                usuario_nombre,
                int(ruta_id),
                ruta["nombre"]
            ))

    print("Datos históricos insertados")

# ==========================================
# POPULATE
# ==========================================


def cql_populate():

    cql_dropall()
    create_keyspace()
    create_tables()
    load_data()

# ==========================================
# QUERIES
# ==========================================

# ==========================================
# HISTORIAL USUARIO
# ==========================================


def historial_usuario():

    usuario_id = int(input("ID usuario: "))

    rows = session.execute("""
    SELECT *
    FROM historial_uso_rutas
    WHERE usuario_id = %s
    LIMIT 10
    """, [usuario_id])

    print("\n Historial:")

    for row in rows:
        print(row.fecha,"-",row.ruta_nombre,"-",row.zona_destino)

# ==========================================
# ACTIVIDAD RECIENTE ZONA
# ==========================================


def actividad_reciente_zona():

    zona = input("Zona: ")

    rows = session.execute("""
    SELECT *
    FROM actividad_zona
    WHERE zona = %s
    LIMIT 10
    """, [zona])

    print(f"\nActividad receinte en la zona {zona}:  ")

    for row in rows:

        print(row.fecha,"-",row.usuario_nombre,"-",row.ruta_nombre)

# ==========================================
# RUTAS MÁS USADAS
# ==========================================


def rutas_frecuentes_usuario():

    usuario_id = int(input("ID usuario: "))

    rows = session.execute("""
    SELECT ruta_nombre
    FROM historial_uso_rutas
    WHERE usuario_id = %s
    """, [usuario_id])

    conteo = {}
    for row in rows:
        conteo[row.ruta_nombre] = (
            conteo.get(row.ruta_nombre, 0) + 1
        )

    print("\n Rutas mas usadas:")

    for ruta, total in sorted(
        conteo.items(),
        key=lambda x: x[1],
        reverse=True
    ):

        print(ruta, ":", total)

# ==========================================
# USUARIOS RECIENTES EN UNA ZONA
# ==========================================


def usuarios_activos_zona():

    zona = input("Zona: ")

    rows = session.execute("""
    SELECT usuario_nombre
    FROM actividad_zona
    WHERE zona = %s
    LIMIT 10
    """, [zona])
    usuarios = set()
    for row in rows:
        usuarios.add(row.usuario_nombre)

    print("\n--- USUARIOS ACTIVOS ---")

    for usuario in usuarios:
        print(usuario)


    