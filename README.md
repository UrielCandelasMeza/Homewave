<div align="center">

# 🎵 Homewave

**Plataforma de streaming de música personal y autoalojada**

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Astro](https://img.shields.io/badge/Astro-6.x-FF5D01?logo=astro&logoColor=white)](https://astro.build)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-4169E1?logo=postgresql&logoColor=white)](https://postgresql.org)
[![Bun](https://img.shields.io/badge/Bun-latest-F9F1E1?logo=bun&logoColor=black)](https://bun.sh)

<br/>

> Toma el control de tu biblioteca musical. Sin suscripciones, sin anuncios, sin límites.

<br/>

[Características](#-características) · [Instalación](#-instalación) · [API Reference](#-api-reference) · [Licencia](#-licencia)

</div>

---

## Tabla de Contenidos

- [Descripción General](#-descripción-general)
- [Características](#-características)
- [Arquitectura](#️-arquitectura)
- [Base de Datos](#️-base-de-datos)
- [Requisitos Previos](#-requisitos-previos)
- [Instalación](#-instalación)
- [Variables de Entorno](#-variables-de-entorno)
- [Uso](#-uso)
- [API Reference](#-api-reference)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Stack Tecnológico](#️-stack-tecnológico)
- [Licencia](#-licencia)

---

## 📖 Descripción General

**Homewave** es una plataforma de streaming musical de código abierto diseñada para ser autoalojada (*self-hosted*). Ofrece una alternativa soberana a servicios como Spotify: el usuario es propietario de sus datos y de su infraestructura.

La plataforma permite importar canciones desde archivos locales o directamente desde YouTube, extraer sus metadatos de forma automática, organizarlas en colecciones estructuradas y reproducirlas en streaming desde cualquier navegador moderno, todo bajo autenticación segura.

> Proyecto académico desarrollado para la materia **Construcción de Bases de Datos** — 3er Semestre · UPIICSA · IPN

---

## ✨ Características

| Módulo | Funcionalidad |
|---|---|
| 🔐 **Autenticación** | Registro e inicio de sesión con JWT almacenado en cookies HTTP-only. Verificación de sesión en cada solicitud mediante middleware SSR. |
| 📁 **Importación local** | Subida en lote de archivos de audio vía `multipart/form-data`. Extracción automática de metadatos ID3 (título, artista, álbum, género, portada, año). |
| 📺 **Importación YouTube** | Ingresa una o múltiples URLs de YouTube; el backend descarga el audio y lo incorpora a la biblioteca automáticamente con `yt-dlp`. |
| ▶️ **Streaming de audio** | El audio se sirve directamente desde el backend mediante un endpoint dedicado, compatible con el elemento `<audio>` nativo del navegador. |
| 📋 **Gestión de playlists** | Creación, edición y eliminación de playlists. Añade canciones y reordénalas con persistencia de orden mediante `sort_order`. |
| 🔍 **Búsqueda global** | Motor de búsqueda unificado que retorna canciones, artistas, playlists y géneros en una única consulta PostgreSQL. |
| 📚 **Biblioteca estructurada** | Organización por álbumes, autores y géneros con relaciones N:M en la base de datos. |
| 🎨 **Interfaz moderna** | Diseño oscuro con Tailwind CSS v4, animaciones fluidas y View Transitions nativas de Astro. |

---

## 🏗️ Arquitectura

Homewave implementa una arquitectura **cliente-servidor desacoplada** con dos servicios independientes que se comunican a través de una REST API:

```
┌──────────────────┐        HTTP / REST        ┌──────────────────────┐
│                  │  ─────────────────────→   │                      │
│   Astro SSR      │                           │   FastAPI (Python)   │
│   :4321          │  ←─────────────────────   │   :8000              │
│                  │      JSON + Cookies        │         │            │
└──────────────────┘                           │    asyncpg           │
                                               │         │            │
                                               │    PostgreSQL :5432  │
                                               └──────────────────────┘
```

| Capa | Rol |
|---|---|
| **Frontend (Astro SSR)** | Renderizado del lado del servidor, middleware de autenticación, proxy de peticiones y UI interactiva con TypeScript. |
| **Backend (FastAPI)** | API REST asíncrona, gestión de negocio, streaming de archivos, procesamiento de audio y acceso a la base de datos. |
| **Base de Datos (PostgreSQL)** | Almacenamiento persistente con funciones PL/pgSQL para operaciones complejas: búsquedas, reordenamiento e inserción atómica. |

---

## 🗄️ Base de Datos

El esquema relacional está diseñado en **PostgreSQL** con normalización completa y uso extensivo de funciones almacenadas para encapsular la lógica de negocio en la base de datos.

### Entidades Principales

| Tabla | Descripción |
|---|---|
| `User` | Credenciales y sesiones de los usuarios del sistema |
| `Song` | Metadatos de la canción: título, año, duración y rutas de archivos |
| `Playlist` | Colecciones musicales personalizadas con estado de favorito |
| `Author` | Artistas y compositores |
| `Album` | Álbumes con fecha de lanzamiento y portada |
| `Genre` | Géneros musicales para clasificación |
| `Origin` | Provenance de la canción (e.g., dispositivo local, YouTube) |
| `Song_History` | Registro temporal del historial de escucha |
| `Playbacks` | Métricas de reproducciones por canción |

### Relaciones N:M (Tablas Pivote)

`Playlist_Song` · `Album_Author` · `Album_Song` · `Song_Author` · `Genre_Song` · `Song_Origin`

### Funciones Almacenadas (PL/pgSQL)

| Función | Descripción |
|---|---|
| `get_song_details(UUID[])` | Retorna datos enriquecidos de canciones con autores, álbumes, géneros y conteo de reproducciones agregados mediante `STRING_AGG`. |
| `global_search(VARCHAR)` | Búsqueda unificada con `UNION ALL` en canciones, autores, playlists y géneros usando `ILIKE`. |
| `insert_song_metadata(...)` | Inserta una canción con patrón *Get-or-Create* para autor, álbum y género en una transacción atómica. |
| `reorder_playlist_song(...)` | Reordena una canción en una playlist actualizando los índices adyacentes de forma segura para evitar colisiones. |
| `get_playlist_songs(UUID)` | Retorna las canciones de una playlist ordenadas usando `CROSS JOIN LATERAL` sobre `get_song_details`. |
| `add_song_history(UUID)` | Registra una entrada en el historial de escucha. |

### Inicialización

```bash
# Crear la base de datos
createdb -U postgres homewave

# Aplicar el esquema completo (tablas + funciones)
psql -U postgres -d homewave -f api/db.sql
```

---

## 📦 Requisitos Previos

| Herramienta | Versión mínima | Propósito |
|---|---|---|
| **Python** | `3.11+` | Runtime del backend FastAPI |
| **Bun** | `latest` | Gestor de paquetes y runtime del frontend |
| **PostgreSQL** | `14+` | Motor de base de datos relacional |
| **yt-dlp** | `latest` | Descarga de audio desde YouTube (instalado vía `pip`) |

---

## 🚀 Instalación

### 1. Clonar el Repositorio

```bash
git clone https://github.com/tu-usuario/homewave.git
cd homewave
```

### 2. Backend (API)

```bash
cd api

# Crear y activar el entorno virtual de Python
python -m venv venv
source venv/bin/activate          # Linux / macOS
# venv\Scripts\activate           # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con las credenciales correspondientes

# Inicializar la base de datos
createdb -U postgres homewave
psql -U postgres -d homewave -f db.sql

# Iniciar el servidor de desarrollo
fastapi dev app.py
# API disponible en:       http://localhost:8000
# Documentación Swagger:   http://localhost:8000/docs
```

### 3. Frontend (Web)

```bash
cd web

# Instalar dependencias con Bun
bun install

# Configurar variables de entorno
cp .env.example .env
# Editar .env con la URL del backend

# Iniciar el servidor de desarrollo
bun run dev
# Frontend disponible en:  http://localhost:4321
```

---

## 🔑 Variables de Entorno

### Backend — `api/.env`

```env
# Entorno de ejecución: "development" | "production"
ENVIRONMENT=development

# Cadena de conexión a PostgreSQL
DATABASE_URL=postgresql://usuario:contraseña@localhost:5432/homewave

# Clave secreta para firma de tokens JWT (usar una cadena aleatoria y larga)
JWT_SECRET=cambia_esto_por_una_clave_segura_y_aleatoria

# Origen CORS permitido (URL del frontend)
ORIGIN=http://localhost:4321
```

### Frontend — `web/.env`

```env
# URL base de la API (sin barra final)
API_URL=http://localhost:8000
```

> [!IMPORTANT]
> Nunca expongas `JWT_SECRET` ni `DATABASE_URL` en repositorios públicos. Usa variables de entorno del sistema o un gestor de secretos en producción.

---

## 🖥️ Uso

### Autenticación

1. Crea una cuenta en `http://localhost:4321/register`.
2. Inicia sesión en `http://localhost:4321/login`.
3. La sesión persiste automáticamente mediante una cookie JWT HTTP-only gestionada por el middleware SSR de Astro.

### Importar Música

Navega a **Agregar** (`/add`) y elige una de las dos modalidades:

- **Desde el dispositivo:** Arrastra archivos de audio al área designada. El sistema extrae metadatos ID3 automáticamente (título, artista, álbum, género, portada).
- **Desde YouTube:** Pega una o más URLs. El backend procesa la descarga en segundo plano con `yt-dlp`.

### Reproducción

El **reproductor global** (persistente en la parte inferior de la pantalla) se activa al hacer clic en cualquier canción. Incluye controles de reproducción completos: play/pausa, siguiente/anterior, barra de progreso y volumen. Desde la vista de una playlist, el botón **Play All** encola todas las canciones en orden.

### Playlists

Crea playlists desde el dashboard, añade canciones desde la búsqueda o la biblioteca y reordénalas. El orden se persiste en la base de datos mediante la columna `sort_order`.

### Búsqueda

Accede a `/search` y escribe cualquier término. El motor retorna resultados agregados de **canciones, artistas, playlists y géneros** en una única respuesta.

---

## 📡 API Reference

La documentación interactiva completa (Swagger UI / ReDoc) está disponible en `http://localhost:8000/docs` cuando el servidor de desarrollo está en ejecución.

> [!NOTE]
> Todos los endpoints excepto `/api/auth/register`, `/api/auth/login` y `GET /health` requieren una cookie de sesión JWT válida.

### Autenticación — `/api/auth`

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/auth/register` | Registrar un nuevo usuario |
| `POST` | `/api/auth/login` | Iniciar sesión · Establece cookie JWT |
| `GET` | `/api/auth/verify` | Verificar validez de la sesión activa |

### Canciones — `/api/songs`

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/api/songs/get/{term}` | Búsqueda global en la biblioteca |
| `GET` | `/api/songs/stream/song/{id}` | Stream del archivo de audio |
| `GET` | `/api/songs/stream/cover/{id}` | Imagen de portada |
| `POST` | `/api/songs/add/youtube` | Importar desde YouTube · Body: `{ "links": [...] }` |
| `POST` | `/api/songs/add/device` | Subir archivos · `multipart/form-data` |

### Playlists — `/api/playlist`

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/playlist/create` | Crear una playlist |
| `GET` | `/api/playlist/get/{id}` | Obtener canciones de una playlist |
| `PUT` | `/api/playlist/update/{id}` | Actualizar nombre / descripción / favorito |
| `DELETE` | `/api/playlist/delete/{id}` | Eliminar una playlist |
| `POST` | `/api/playlist/add_song/{id}` | Añadir canción · Query: `?song_id={uuid}` |
| `PUT` | `/api/playlist/reorder/{id}/songs/{song_id}` | Reordenar canción · Query: `?new_order={int}` |

### Álbumes — `/api/album`

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/api/album/get` | Listar todos los álbumes |
| `GET` | `/api/album/get/{id}` | Obtener álbum por ID |
| `POST` | `/api/album/create` | Crear un álbum |
| `PUT` | `/api/album/update/{id}` | Actualizar un álbum |
| `DELETE` | `/api/album/delete/{id}` | Eliminar un álbum |

### Autores — `/api/author`

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/api/author/get` | Listar todos los autores |
| `GET` | `/api/author/get/{id}` | Obtener autor por ID |
| `POST` | `/api/author/create` | Crear un autor |
| `PUT` | `/api/author/update/{id}` | Actualizar un autor |
| `DELETE` | `/api/author/delete/{id}` | Eliminar un autor |

---

## 📁 Estructura del Proyecto

```
Homewave/
├── api/                          # Backend — FastAPI (Python)
│   ├── app.py                    # Punto de entrada: CORS, routers, health check
│   ├── config.py                 # Configuraciones por entorno (dev / prod)
│   ├── db.py                     # Pool de conexiones asyncpg y lifecycle
│   ├── db.sql                    # DDL completo: tablas y funciones PL/pgSQL
│   ├── requirements.txt          # Dependencias de Python
│   └── src/
│       ├── controllers/          # Lógica de negocio desacoplada por entidad
│       │   ├── auth.py
│       │   ├── songs.py
│       │   ├── playlist.py
│       │   ├── album.py
│       │   └── author.py
│       ├── routes/               # FastAPI Routers — definición de endpoints
│       │   ├── auth.py
│       │   ├── songs.py
│       │   ├── playlist.py
│       │   ├── album.py
│       │   └── author.py
│       ├── models/               # Modelos Pydantic y dependencias de BD
│       ├── lib/                  # Utilidades: JWT, hashing, helpers
│       └── media/                # Archivos de audio y portadas (gitignored)
│
└── web/                          # Frontend — Astro v6 (TypeScript)
    ├── astro.config.mjs          # Configuración: SSR, Tailwind, Node adapter
    ├── package.json              # Manifiesto de dependencias
    └── src/
        ├── pages/                # Rutas de la aplicación (file-based routing)
        │   ├── index.astro       # Dashboard principal / biblioteca
        │   ├── login.astro       # Inicio de sesión
        │   ├── register.astro    # Registro de usuario
        │   ├── search.astro      # Búsqueda global
        │   ├── songs.astro       # Lista de canciones
        │   ├── add/              # Importar música
        │   ├── album/[id].astro  # Vista detallada de álbum
        │   └── playlist/[id].astro # Vista detallada de playlist
        ├── components/
        │   └── layout/
        │       └── Player.astro  # Reproductor de audio global
        ├── layouts/              # Layouts base con nav y player
        ├── lib/                  # Helpers de fetch y utilidades
        ├── middleware.ts         # Middleware de autenticación SSR
        └── styles/               # Estilos globales y tokens CSS
```

---

## 🛠️ Stack Tecnológico

### Backend

| Paquete | Versión | Función |
|---|---|---|
| [FastAPI](https://fastapi.tiangolo.com/) | `0.115+` | Framework REST asíncrono con validación automática |
| [asyncpg](https://magicstack.github.io/asyncpg/) | latest | Driver asíncrono de alto rendimiento para PostgreSQL |
| [PyJWT](https://pyjwt.readthedocs.io/) | latest | Generación y validación de tokens JWT |
| [bcrypt](https://pypi.org/project/bcrypt/) | latest | Hashing seguro de contraseñas con sal |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | latest | Descarga y extracción de audio desde YouTube |
| [mutagen](https://mutagen.readthedocs.io/) | latest | Lectura de metadatos ID3 de archivos de audio |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | latest | Carga de variables de entorno desde `.env` |

### Frontend

| Paquete | Versión | Función |
|---|---|---|
| [Astro](https://astro.build/) | `6.x` | Framework con SSR, View Transitions y file-based routing |
| [Tailwind CSS](https://tailwindcss.com/) | `4.x` | Framework de utilidades CSS con diseño responsivo |
| [@astrojs/node](https://docs.astro.build/en/guides/integrations-guide/node/) | `10.x` | Adapter para despliegue SSR en entorno Node.js |
| TypeScript | `5.x` | Tipado estático en el frontend |

### Base de Datos

| Tecnología | Función |
|---|---|
| [PostgreSQL 14+](https://www.postgresql.org/) | Motor relacional principal con soporte nativo de UUID |
| PL/pgSQL | Funciones almacenadas para lógica transaccional compleja |

---

## 📜 Licencia

Este proyecto se distribuye bajo la **GNU General Public License v3.0**.

Esto garantiza que cualquier distribución del software, incluyendo versiones modificadas, debe mantener las mismas libertades y hacer disponible el código fuente.

Consulta el archivo [LICENSE](./LICENSE) para el texto legal completo.

```
Homewave — Self-hosted music streaming platform
Copyright (C) 2026  Uriel Candelas

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
```

---

<div align="center">

Desarrollado con ❤️ en la **UPIICSA** · Instituto Politécnico Nacional · 2026

</div>
