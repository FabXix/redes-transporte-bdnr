import json
import pydgraph

client_stub = pydgraph.DgraphClientStub("localhost:9080")
client = pydgraph.DgraphClient(client_stub)


def buscar_conexiones_ruta():
    ruta = input("Ruta: ")

    query = """
    query q($ruta: string){
      ruta(func:eq(nombre,$ruta)){
        nombre
        tiene_parada{
          parada:nombre
          rutas_conectadas:~tiene_parada 
          @filter(NOT eq(nombre,$ruta)){
            nombre
          }
        }
      }
    }
    """

    txn = client.txn(read_only=True)

    try:
        data = json.loads(
            txn.query(query, variables={"$ruta": ruta}).json
        )

        rutas = data["ruta"]
        if not rutas:
            print("Ruta no encontrada")
            return
        ruta_data = rutas[0]
        print("\nRuta:", ruta_data["nombre"])
        for parada in ruta_data["tiene_parada"]:
            conexiones = parada.get("rutas_conectadas", [])
            if conexiones:
                print("\nParada:", parada["parada"])
                for conexion in conexiones:
                    print("-", conexion["nombre"])
    finally:
        txn.discard()


def como_llegar():

    origen = input("Ruta origen: ")
    destino = input("Ruta destino: ")

    query = """
    query q($origen:string,$destino:string){

      # Buscar ruta origen
      ruta(func:eq(nombre,$origen)){

        # Obtener paradas de la ruta origen
        tiene_parada{
          nombre
          # Obtener rutas que comparten esa parada
          ~tiene_parada
          @filter(NOT eq(nombre,$origen)){
            nombre
            # Obtener paradas de la ruta intermedia
            tiene_parada{
              nombre
              # Revisar si alguna parada conecta con la ruta destino
              ~tiene_parada
              @filter(eq(nombre,$destino)){

                nombre
              }
            }
          }
        }
      }
    }
    """

    txn = client.txn(read_only=True)

    try:

        # Ejecutar query y convertir JSON
        r = json.loads(
            txn.query(
                query,
                variables={
                    "$origen": origen,
                    "$destino": destino
                }
            ).json
        )["ruta"]

        if not r:
            print("Ruta no encontrada")
            return

        # Recorrer paradas de la ruta origen
        for p1 in r[0]["tiene_parada"]:

            # Si no hay rutas conectadas continuar
            if "~tiene_parada" not in p1:
                continue

            # Recorrer rutas intermedias
            for r2 in p1["~tiene_parada"]:

                # Recorrer paradas de la ruta intermedia
                for p2 in r2["tiene_parada"]:

                    # Si esta parada conecta con la ruta destino
                    if "~tiene_parada" in p2:

                        print("\nBajarte en:", p1["nombre"])
                        print("Tomar:", r2["nombre"])
                        print("Bajarte en:", p2["nombre"])
                        print("Tomar:", destino)

                        return

        print("No hay conexión")

    finally:
        txn.discard()

def zonas_conectadas():

    zona = input("Zona: ")

    query = """
    query q($zona:string){
      rutas(func:eq(zona_destino,$zona)){
        tiene_parada{
          ~tiene_parada
          @filter(NOT eq(zona_destino,$zona)){
            zona_destino
          }
        }
      }
    }
    """

    txn = client.txn(read_only=True)

    try:
        r = json.loads(
            txn.query(query, variables={"$zona": zona}).json
        )["rutas"]

        zonas = set()
        for ruta in r:
            for p in ruta["tiene_parada"]:
                if "~tiene_parada" in p:

                    for r2 in p["~tiene_parada"]:
                        if "zona_destino" in r2:
                            zonas.add(r2["zona_destino"])
        print("\nZonas conectadas:")
        for z in zonas:
            print("-", z)

    finally:
        txn.discard()


def rutas_desde_parada():

    parada = input("Parada: ")

    query = """
    query q($parada:string){
      parada(func:eq(nombre,$parada)){
        ~tiene_parada{
          tiene_parada{            
            ~tiene_parada{
              nombre
            }
          }
        }
      }
    }
    """

    txn = client.txn(read_only=True)

    try:

        data = json.loads(
            txn.query(query, variables={"$parada": parada}).json
        )["parada"]

        if not data:
            print("Parada no encontrada")
            return

        rutas = {
            r2["nombre"]
            for ruta in data[0]["~tiene_parada"]
            for p in ruta["tiene_parada"]
            for r2 in p["~tiene_parada"]
        }

        print("\nRutas alcanzables:")

        for ruta in rutas:
            print("-", ruta)

    finally:
        txn.discard()


  # def como_llegar():

    # origen = input("Ruta origen: ")
    # destino = input("Ruta destino: ")

    # query = """
    # query q($origen:string){

    #   ruta(func:eq(nombre,$origen)) @recurse(depth:){

    #     nombre
    #     tiene_parada
    #     ~tiene_parada
    #   }
    # }
    # """

    # txn = client.txn(read_only=True)

    # try:

    #     r = json.loads(
    #         txn.query(
    #             query,
    #             variables={"$origen": origen}
    #         ).json
    #     )["ruta"]

    #     if not r:
    #         print("Ruta no encontrada")
    #         return

    #     visitadas = set()

    #     def recorrer(nodo, ruta_actual=None, parada_actual=None):

    #         if not isinstance(nodo, dict):
    #             return False

    #         nombre = nodo.get("nombre")

    #         if nombre in visitadas:
    #             return False

    #         visitadas.add(nombre)

    #         if nombre == destino:
    #             print("\nTomar:", ruta_actual)
    #             return True

    #         if "~tiene_parada" in nodo:

    #             parada_actual = nombre

    #             for ruta in nodo["~tiene_parada"]:

    #                 r_nombre = ruta["nombre"]

    #                 if r_nombre != ruta_actual:

    #                     print("\nBajarte en:", parada_actual)
    #                     print("Tomar:", r_nombre)

    #                 if recorrer(ruta, r_nombre, parada_actual):
    #                     return True

    #         if "tiene_parada" in nodo:

    #             ruta_actual = nombre

    #             for parada in nodo["tiene_parada"]:

    #                 if recorrer(parada, ruta_actual, parada["nombre"]):
    #                     return True

    #         return False

    #     recorrer(r[0], origen)

    # finally:
    #     txn.discard()
