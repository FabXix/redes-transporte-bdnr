````md
# Plataforma de Análisis de Redes de Transporte — ZMG

Sistema de análisis del transporte público en la Zona Metropolitana de Guadalajara orientado a agencias gubernamentales y administradores del transporte.

---

# Integrantes

| Nombre                | Expediente |
| --------------------- | ---------- |
| Fabricio Rodríguez    | 738570     |


---

# Descripción del Proyecto

La aplicación permite consultar y analizar información sobre rutas, paradas, estaciones y movilidad dentro de la red de transporte público de la ZMG.

El sistema utiliza tres bases de datos no relacionales, cada una especializada en distintos tipos de consultas:

- MongoDB → Consultas geoespaciales, rutas, zonas, horarios y recorridos.
- Cassandra → Consultas históricas y análisis de actividad de usuarios.
- Dgraph → Consultas de conexiones, transbordos y recorridos dentro del grafo.

El sistema es únicamente de lectura y no contempla inserciones, actualizaciones o funcionalidades en tiempo real desde la aplicación.

---

# Requisitos Previos

Antes de ejecutar el proyecto se necesita tener instalado:

- Python 3.10+
- Docker Desktop
- Git (opcional)

---

# Instalación del Proyecto

## 1. Clonar el repositorio

```bash
git clone <(https://github.com/FabXix/redes-transporte-bdnr.git)>
cd <redes-transporte-bdnr>
````

---

## 2. Crear entorno virtual

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Mac/Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Instalar dependencias

El proyecto incluye un archivo `requirements.txt` con todas las librerías necesarias.

```bash
pip install -r requirements.txt
```

---

# Levantar Bases de Datos

El proyecto utiliza MongoDB, Cassandra y Dgraph mediante Docker.

---

## MongoDB

```bash
docker run -d --name mongo \
-p 27017:27017 \
mongo
```

---

## Cassandra

```bash
docker run -d --name cassandra \
-p 9042:9042 \
cassandra
```

> Cassandra puede tardar algunos minutos en iniciar completamente.

---

## Dgraph

### Zero

```bash
docker run -d --name dgraph-zero \
-p 5080:5080 \
-p 6080:6080 \
dgraph/dgraph:latest dgraph zero
```

### Alpha

```bash
docker run -d --name dgraph-alpha \
-p 8080:8080 \
-p 9080:9080 \
--link dgraph-zero \
dgraph/dgraph:latest dgraph alpha --zero=dgraph-zero:5080
```

---

# Insertar Datos

Cada base de datos cuenta con su propio script de inserción.

## MongoDB

```bash
cd mongo
python insert_data.py
```

## Cassandra

```bash
cd cassandra
python insert_data.py
```

## Dgraph

```bash
cd dgraph
python insert_data.py
```

---

# Ejecutar Consultas

## MongoDB

```bash
cd mongo
python queries.py
```

## Cassandra

```bash
cd cassandra
python queries.py
```

## Dgraph

```bash
cd dgraph
python queries.py
```

---

# Ejecutar Todo desde Main

También es posible ejecutar todo el proyecto desde:

```bash
python main.py
```

Esto ejecutará los inserts y permitirá acceder a las consultas de las distintas bases de datos.

---

# Estructura del Proyecto

```text
/
├── mongo/
│   ├── collections/
│   ├── insert_data.py
│   └── queries.py
│
├── cassandra/
│   ├── insert_data.py
│   └── queries.py
│
├── dgraph/
│   ├── schema.graphql
│   ├── insert_data.py
│   └── queries.py
│
├── requirements.txt
├── main.py
└── README.md
```

---

# Tecnologías Utilizadas

* Python
* MongoDB
* Cassandra
* Dgraph
* Docker

---

# Notas

* Verificar que todos los contenedores estén corriendo antes de ejecutar los scripts.
* Cassandra puede tardar un poco en iniciar.
* Los puertos utilizados son:

  * MongoDB → 27017
  * Cassandra → 9042
  * Dgraph → 8080 y 9080

---

# Link al Video

Agregar link del video aquí.

---

# Link al Repositorio

Agregar link del repositorio aquí.

```
```
