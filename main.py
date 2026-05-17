from pymongo import MongoClient

from Mongo.mongo_populate import mongo_populate, delete_data
from Mongo.queries import *

from Dgraph.populate import *
from Dgraph.queries import *
from Cassandra.queries import *


def main():

    choice = "x"

    client_mongo = MongoClient("mongodb://localhost:27017/")
    db_mongo = client_mongo["rutas_transporte"]

    while choice != "0":

        print(
            "\n--- REDES DE TRANSPORTE ---\n"
            "1. Consultar rutas\n"
            "2. Consultar salidas\n"
            "3. Consultar paradas / conexiones\n"
            "4. Consultar precios / distancias\n"
            "5. Consultar movilidad / usuarios\n"
            "6. Cargar datos\n"
            "7. Limpiar datos\n"
            "0. Salir\n"
        )

        choice = input("Selecciona una opción: ")

        # =====================================
        # RUTAS
        # =====================================
        if choice == "1":

            print(
                "\n--- CONSULTAR RUTAS ---\n"
                "1. Rutas por zona\n"
                "2. Rutas por transporte\n"
                "4. Paradas de una ruta\n"
                "5. Rutas desde parada\n"
            )

            sub_choice = input("Selecciona una opción: ")

            if sub_choice == "1":
                rutas_por_zona()  # MongoDb

            elif sub_choice == "2":
                rutas_por_transporte()  # MongoDb



            elif sub_choice == "4":
                paradas_de_ruta()  # MongoDb

            elif sub_choice == "5":
                rutas_desde_parada() #Dgraph

        # =====================================
        # SALIDAS
        # =====================================
        elif choice == "2":

            print(
                "\n--- CONSULTAR SALIDAS ---\n"
                "1. Duracion de una rutan"
                "2. Próximas salidas por parada\n"
                "3. Próxima salida desde hora ingresada\n"
            )

            sub_choice = input("Selecciona una opción: ")

            if sub_choice == "1":
                duracion_ruta()  # MongoDb

            elif sub_choice == "2":
                proximas_salidas_por_parada()  # MongoDb

            elif sub_choice == "3":
                proxima_salida()  # MongoDb

        # =====================================
        # PARADAS / CONEXIONES
        # =====================================
        elif choice == "3":

            print(
                "\n--- PARADAS / CONEXIONES ---\n"
                "1. Parada más cercana\n"
                "2. Cómo llegar\n"
                "3. Zonas conectadas\n"
                "4. Buscar conexiones de ruta\n"
            )

            sub_choice = input("Selecciona una opción: ")

            if sub_choice == "1":
                parada_mas_cercana() # MongoDb

            elif sub_choice == "2":
                como_llegar() #DGraph

            elif sub_choice == "3":
                zonas_conectadas() #DGraph

            elif sub_choice == "4":
                buscar_conexiones_ruta() #Dgraph

        # =====================================
        # PRECIOS / DISTANCIAS
        # =====================================
        elif choice == "4":

            print(
                "\n--- PRECIOS / DISTANCIAS ---\n"
                "1. Precio de viaje\n"
            )

            sub_choice = input("Selecciona una opción: ")

            if sub_choice == "1":
                precio_viaje() #MongoDb


        # =====================================
        # MOVILIDAD / USUARIOS
        # =====================================
        elif choice == "5":

            print(
                "\n--- MOVILIDAD / USUARIOS ---\n"
                "1. Usuarios por ruta en rango de tiempo\n"
                "2. Últimos usuarios por transporte\n"
                "3. Historial de rutas de usuario\n"
                "4. Historial de paradas de usuario\n"
            )

            sub_choice = input("Selecciona una opción: ")

            if sub_choice == "1":
                historial_usuario()  # Cassandra

            elif sub_choice == "2":
                actividad_reciente_zona()  # Cassandra

            elif sub_choice == "3":
                rutas_frecuentes_usuario()  # Cassandra

            elif sub_choice == "4":
                usuarios_activos_zona() #Cassandra

        # =====================================
        # CARGAR DATOS
        # =====================================
        elif choice == "6":

            mongo_populate(db_mongo, client_mongo)
            dgraph_populate()
            cql_populate()

            print("\nDatos cargados correctamente.")

        # =====================================
        # LIMPIAR DATOS
        # =====================================
        elif choice == "7":

            delete_data(db_mongo)
            delete_all()
            cql_dropall()

            print("\nDatos eliminados correctamente.")


if __name__ == "__main__":
    main()
