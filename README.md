#  Plataforma de Análisis de Redes de Transporte — ZMG

Sistema de análisis del transporte público en la **Zona Metropolitana de Guadalajara**, orientado a agencias gubernamentales y administradores del transporte.

---

##  Integrantes

| Nombre | Expediente |
|--------|------------|
| Fabricio Rodríguez | 738570 |
| Francisco Delgado | 746492 |
| Zutzen Calvillo Gomez| 747210 |

---

##  Descripción del Proyecto

La aplicación permite consultar y analizar información sobre rutas, paradas, estaciones y la movilidad de usuarios dentro de la red de transporte público de la ZMG.

El sistema utiliza tres bases de datos con distintos modelos de datos, cada una especializada en un tipo de consulta:

- **MongoDB** — Consultas geoespaciales, filtros por zona, precios y recorridos de rutas.
- **Cassandra** — Consultas de series de tiempo: historial de usuarios, próximas salidas y patrones de tráfico.
- **Dgraph** — Consultas de grafo: conexiones entre rutas, caminos entre estaciones y movilidad de usuarios.

>  El sistema es **solo de lectura**. No contempla inserciones, actualizaciones, eliminaciones ni funcionalidades en tiempo real.

---

##  Bases de Datos y Requerimientos

### MongoDB (8 consultas)
Parada más cercana al usuario, rutas por zona, próxima salida, paradas de una ruta, rutas por tipo de transporte, precio de un viaje, rutas a zona distinta y longitud de una ruta.

### Cassandra (8 consultas)
Rutas transitadas por usuario, usuarios recientes por transporte, usuarios por ruta en rango de tiempo, próximas salidas desde una estación, paradas visitadas por usuario, rutas en rango de tiempo, últimos usuarios por transporte y últimos usuarios en una parada.

### Dgraph (8 consultas)
Rutas que comparten parada, caminos entre estaciones, usuarios conectados por rutas, paradas más transitadas, rutas accesibles desde una parada, recorrido de una ruta, rutas relacionadas a las usadas por un usuario y paradas alcanzables desde otra parada.

---

##  Flujo de Trabajo

### 1. Requisitos previos
- Docker instalados
- Python 3.10+

### 2. Levantar los servicios

Lavantar los contenedores de MongoDB, Cassandra y Dgraph.

### 3. Insertar datos

**MongoDB:**
```bash
cd mongo
python insert_data.py
```

**Cassandra:**
```bash
cd cassandra
python insert_data.py
```

**Dgraph:**
```bash
cd dgraph
python insert_data.py
```

(Esto se hará automaticamente en main)

### 4. Ejecutar consultas

**MongoDB:**
```bash
cd mongo
python queries.py
```

**Cassandra:**
```bash
cd cassandra
python queries.py
```

**Dgraph:**
```bash
cd dgraph
python queries.py
```

(Esto se hará automaticamente en main)

### 5. Estructura del repositorio
```
/
├── mongo/
│   ├── collections/       # medio.json, parada.json, ruta.json
│   ├── insert_data.py
│   └── queries.py
├── cassandra/
│   ├── schema.cql
│   ├── insert_data.py
│   └── queries.py
├── dgraph/
│   ├── schema.graphql
│   ├── insert_data.py
│   └── queries.py
├── main.py
└── README.md
```

---

>  *Este README es un draft inicial y será actualizado conforme avance el proyecto.*
