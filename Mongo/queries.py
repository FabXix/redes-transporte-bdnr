from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["rutas_transporte"]

db.parada.create_index([("ubicacion", "2dsphere")])
db.parada.create_index("zona")
db.ruta.create_index("nombre")
db.ruta.create_index("paradas.id_parada")
db.parada.create_index("nombre")


# Parada más cercana
def parada_mas_cercana():
    longitud = float(input("Ingresa tu longitud: "))
    latitud = float(input("Ingresa tu latitud: "))

    if not (-180 <= longitud <= 180 and -90 <= latitud <= 90):
        print("Longitud y latitud fuera de rango.")
        return

    result = db.parada.find_one({
        "ubicacion": {
            "$near": {
                "$geometry": {
                    "type": "Point",
                    "coordinates": [longitud, latitud]
                }
            }
        }
    }, {
        "nombre": 1,
        "zona": 1,
        "ubicacion": 1
    })

    if not result:
        print("No se encontró ninguna parada.")
        return

    print("====================================================")
    print(f"Ubicación ingresada: {longitud}, {latitud}")
    print(f"Parada: {result['nombre']} - Zona: {result['zona']}")
    print("====================================================")


#Rutas que tienen paradas en una zona especifica

def rutas_por_zona():
    zona = input("Zona: ").strip()

    pipeline = [
        {"$unwind": "$paradas"},

        {"$lookup": {
            "from": "parada",
            "localField": "paradas.id_parada",
            "foreignField": "_id",
            "as": "parada_info"
        }},

        {"$unwind": "$parada_info"},

        {"$match": {
            "parada_info.zona": zona
        }}
    ]

    resultados = list(db.ruta.aggregate(pipeline))
    print("====================================================")
    print("Zona: "+ zona)
    print("====================================================")
    i = 1
    for result in resultados:
        print(f"{i}.- " + result["nombre"])
        i+= 1
    print("====================================================")



# Próxima salida

def proxima_salida():
    nombre_parada = input("Ingresa el nombre de la parada: ")
    hora = input("Ingresa la hora (HH:MM): ")

    resultados = list(db.ruta.aggregate([
        {"$unwind": "$paradas"},
        {
            "$lookup": {
                "from": "parada",
                "localField": "paradas.id_parada",
                "foreignField": "_id",
                "as": "parada_info"
            }
        },
        {"$unwind": "$parada_info"},
        {
            "$match": {
                "parada_info.nombre": nombre_parada,
                "paradas.hora": {"$gte": hora}
            }
        },
        {"$sort": {"paradas.hora": 1}},
        {"$limit": 1},

        {
            "$project": {
                "_id": 0,
                "nombre_ruta": "$nombre",
                "proxima_salida": "$paradas.hora"
            }
        }
    ]))

    if not resultados:
        print("No hay salidas disponibles.")
        return

    r = resultados[0]

    print("===================================")
    print(f"Ruta: {r['nombre_ruta']}")
    print(f"Próxima salida: {r['proxima_salida']}")
    print("===================================")

#  Paradas de una ruta


def paradas_de_ruta():
    nombre_ruta = input("Ingresa el nombre de la ruta: ")
    result = list(db.ruta.aggregate([
        {"$match": 
            {"nombre": nombre_ruta}},
        {"$unwind": "$paradas"},
        {"$sort": 
            {"paradas.orden": 1}},
        {"$lookup": 
            {"from": "parada", "localField": "paradas.id_parada",
                     "foreignField": "_id", "as": "info"}},
        {"$unwind": "$info"},
        {"$project": 
            {"_id": 0, "orden": "$paradas.orden",
                      "parada": "$info.nombre", "zona": "$info.zona"}}
    ]))
    if result:
        print("====================================================")
        print(f"Ruta: {nombre_ruta}")
        print("====================================================")
        for r in result:
            print(f"{r['orden']}. Parada: {r['parada']} - Zona: {r['zona']}")
        print("====================================================")
    else:
        print("No hay resultados")
#Rutas por tipo de transporte


def rutas_por_transporte():
    tipo = input("Ingresa el tipo de transporte (ej: Tren Ligero, Macrobus, Camion Urbano): ")
    result = list(db.medio.aggregate([
        {"$match": {"tipo": tipo}},
        {"$unwind": "$rutas"},
        {"$lookup": {"from": "ruta", "localField": "rutas",
                     "foreignField": "_id", "as": "ruta_info"}},
        {"$unwind": "$ruta_info"},
        {"$group": {"_id": "$ruta_info._id", "tipo": {"$first": "$tipo"},
                    "nombre_ruta": {"$first": "$ruta_info.nombre"}}}
    ]))
    if result:
        print("====================================================")
        print(f"Rutas para transporte: {tipo}")
        print("====================================================")
        for r in result:
            print(f"- {r['nombre_ruta']}")
        print("====================================================")
    else:
        print("No hay resultados")

#Precio de un viaje


def precio_viaje():
    nombre_ruta = input("Ingresa el nombre de la ruta: ")

    result = list(db.ruta.aggregate([
        # buscar la ruta
        {"$match": {"nombre": nombre_ruta}},

        # expandir paradas
        {"$unwind": "$paradas"},

        # traer info de cada parada (precio)
        {"$lookup": {
            "from": "parada",
            "localField": "paradas.id_parada",
            "foreignField": "_id",
            "as": "p"
        }},

        {"$unwind": "$p"},

        # sumar precios de todas las paradas de la ruta
        {"$group": {
            "_id": "$_id",
            "nombre_ruta": {"$first": "$nombre"},
            "precio_total": {"$sum": "$p.precio"}
        }}
    ]))

    if not result:
        print("No hay resultados")
        return

    r = result[0]

    print("====================================================")
    print(f"Ruta: {r['nombre_ruta']}")
    print(f"Precio del viaje: ${r['precio_total']}")
    print("====================================================")

# Rutas cercanas a un punto


def duracion_ruta():
    nombre_ruta = input("Ingresa el nombre de la ruta: ")

    result = list(db.ruta.aggregate([
        {"$match": {
            "nombre": nombre_ruta
        }},

        {"$unwind": "$paradas"},

        {"$sort": {
            "paradas.orden": 1
        }},

        {"$group": {
            "_id": "$_id",
            "nombre_ruta": {"$first": "$nombre"},
            "hora_salida": {"$first": "$paradas.hora"},
            "hora_llegada": {"$last": "$paradas.hora"}
        }}
    ]))

    if not result:
        print("Ruta no encontrada.")
        return

    r = result[0]

    salida_h, salida_m = map(int, r["hora_salida"].split(":"))
    llegada_h, llegada_m = map(int, r["hora_llegada"].split(":"))

    minutos_salida = salida_h * 60 + salida_m
    minutos_llegada = llegada_h * 60 + llegada_m

    duracion = minutos_llegada - minutos_salida

    horas = duracion // 60
    minutos = duracion % 60

    print("====================================================")
    print(f"Ruta: {r['nombre_ruta']}")
    print(f"Hora de salida: {r['hora_salida']}")
    print(f"Hora de llegada: {r['hora_llegada']}")
    print(f"Duración estimada: {horas}h {minutos}min")
    print("====================================================")

# Proxima salida por parada
def proximas_salidas_por_parada():
    nombre_parada = input("Ingresa el nombre de la parada: ")


    result = list(db.ruta.aggregate([
        {"$unwind": "$paradas"},

        {"$lookup": {
            "from": "parada",
            "localField": "paradas.id_parada",
            "foreignField": "_id",
            "as": "p"
        }},

        {"$unwind": "$p"},

        {"$match": {"p.nombre": nombre_parada}},

        {"$project": {
            "_id": 0,
            "ruta": "$nombre",
            "hora": "$paradas.hora"
        }},

        {"$sort": {"hora": 1}}
    ]))

    if not result:
        print("No hay salidas.")
        return

    print("====================================================")
    print(f"Salidas por parada: {nombre_parada}")
    print("====================================================")

    for r in result:
        print(f"{r['hora']} - {r['ruta']}")






