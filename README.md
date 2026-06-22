# 🎵 Homewave

**Homewave** es una plataforma de streaming de música personal y autoalojada (*self-hosted*). Permite gestionar tu propia biblioteca musical: subir canciones desde tu dispositivo, importarlas directamente desde YouTube, organizarlas en playlists, álbumes y géneros, y reproducirlas desde cualquier navegador.

> Proyecto desarrollado como parte de la materia **Construcción de Bases de Datos** — 3er Semestre, UPIICSA.

---

## 📋 Tabla de Contenidos

- [¿Qué es Homewave?](#-qué-es-homewave)
- [Características](#-características)
- [Arquitectura](#️-arquitectura)
- [Base de Datos](#️-base-de-datos)
- [Requisitos Previos](#-requisitos-previos)
- [Instalación](#-instalación)
  - [Backend (API)](#1-backend-api)
  - [Frontend (Web)](#2-frontend-web)
- [Variables de Entorno](#-variables-de-entorno)
- [Uso](#-uso)
- [API Reference](#-api-reference)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Tecnologías](#️-tecnologías)
- [Licencia](#-licencia)

---

## 🎧 ¿Qué es Homewave?

Homewave es tu **Spotify personal**. En lugar de depender de plataformas de terceros, tú controlas toda tu música. Con Homewave puedes:

- **Subir** archivos de audio (MP3, FLAC, etc.) directamente desde tu dispositivo.
- **Importar** música de YouTube pegando URLs — el backend descarga y procesa el audio automáticamente.
- **Reproducir** canciones con un reproductor integrado en el navegador con soporte para streaming.
- **Organizar** tu biblioteca con playlists personalizadas, álbumes y géneros.
- **Buscar** en toda tu biblioteca: canciones, artistas, playlists y géneros simultáneamente.
- **Gestionar** autores, álbumes y géneros con un panel de administración.

---

## ✨ Características

| Funcionalidad | Descripción |
|---|---|
| 🔐 Autenticación JWT | Login/registro con tokens seguros en cookies HTTP-only |
| 📁 Subida de archivos | Importa canciones desde tu dispositivo en lote (`multipart/form-data`) |
| 📺 Importación YouTube | Pega una URL y el backend descarga el audio con `yt-dlp` |
| ▶️ Streaming de audio | El audio se sirve directamente por el backend (`/stream/song/:id`) |
| 🖼️ Carátulas | Extracción automática de metadatos ID3 (título, autor, álbum, portada, año) |
| 📋 Playlists | Crea, edita, elimina y reordena canciones en tus playlists |
| 🔍 Búsqueda global | Busca en canciones, artistas, playlists y géneros en una sola petición |
| 🎨 Interfaz moderna | Diseño oscuro con Tailwind CSS v4 y transiciones de página con Astro |

---

## 🏗️ Arquitectura

Homewave sigue una arquitectura **cliente-servidor desacoplada** con dos servicios independientes:

```
┌─────────────────────────────────────────────────────────┐
│                      CLIENTE                            │
│                                                         │
│   Astro (SSR)  ──────────────────→  FastAPI (REST)      │
│   Puerto: 4321                       Puerto: 8000        │
│                                          │               │
│                                     PostgreSQL           │
│                                     Puerto: 5432         │
└─────────────────────────────────────────────────────────┘
```

- **Frontend:** Astro con renderizado del lado del servidor (SSR), Tailwind CSS v4 y TypeScript. Se encarga de la interfaz, autenticación y comunicación con el backend.
- **Backend:** FastAPI (Python) con arquitectura en capas (rutas → controladores → modelos). Maneja la lógica de negocio, streaming de archivos y gestión de la base de datos.
- **Base de Datos:** PostgreSQL con funciones PL/pgSQL almacenadas para búsquedas, historial y reordenamiento de playlists.

---

## 🗄️ Base de Datos

El esquema relacional está diseñado en PostgreSQL e incluye las siguientes tablas principales:

| Tabla | Descripción |
|---|---|
| `User` | Usuarios del sistema |
| `Song` | Canciones con ruta del archivo y portada |
| `Playlist` | Colecciones de canciones del usuario |
| `Author` | Artistas/autores musicales |
| `Album` | Álbumes con fecha de lanzamiento |
| `Genre` | Géneros musicales |
| `Origin` | Origen de la canción (ej: YouTube) |
| `Song_History` | Historial de reproducciones |
| `Playbacks` | Contador de reproducciones por canción |

**Tablas pivote (N:M):** `Playlist_Song`, `Album_Author`, `Album_Song`, `Song_Author`, `Genre_Song`, `Song_Origin`.

**Funciones almacenadas:**
- `get_song_details(ids[])` — Retorna datos enriquecidos de una o varias canciones.
- `global_search(term)` — Búsqueda global en toda la biblioteca.
- `insert_song_metadata(...)` — Inserta una canción con su metadata (Get-or-Create para autor, álbum y género).
- `reorder_playlist_song(...)` — Reordena una canción dentro de una playlist sin colisiones.
- `get_playlist_songs(id)` — Retorna todas las canciones de una playlist ordenadas.

Para inicializar la base de datos, ejecuta el script SQL incluido:

```bash
psql -U tu_usuario -d homewave -f api/db.sql
```

---

## 📦 Requisitos Previos

Asegúrate de tener instalado lo siguiente antes de comenzar:

| Herramienta | Versión mínima | Notas |
|---|---|---|
| **Python** | 3.11+ | Para el backend FastAPI |
| **Node.js** | 22.12.0+ | Para el frontend Astro |
| **PostgreSQL** | 14+ | Base de datos principal |
| **yt-dlp** | Última | Necesario para importar desde YouTube. Instalable con `pip` |
| **bun** *(opcional)* | Última | Alternativa a npm para el frontend |

---

## 🚀 Instalación

### 1. Backend (API)

```bash
# 1. Navega al directorio del backend
cd api

# 2. Crea y activa un entorno virtual de Python
python -m venv venv
source venv/bin/activate       # Linux/macOS
# venv\Scripts\activate        # Windows

# 3. Instala las dependencias
pip install -r requirements.txt

# 4. Crea el archivo de variables de entorno
cp .env.example .env
# Edita .env con tus credenciales (ver sección Variables de Entorno)

# 5. Inicializa la base de datos PostgreSQL
# Primero crea la base de datos en PostgreSQL:
# createdb homewave
psql -U tu_usuario -d homewave -f db.sql

# 6. Inicia el servidor de desarrollo
fastapi dev app.py
# El backend estará disponible en http://localhost:8000
# La documentación interactiva en http://localhost:8000/docs
```

### 2. Frontend (Web)

```bash
# 1. Navega al directorio del frontend
cd web

# 2. Instala las dependencias con Bun
bun install

# 3. Crea el archivo de variables de entorno
cp .env.example .env
# Edita .env con la URL del backend

# 4. Inicia el servidor de desarrollo
bun run dev
# El frontend estará disponible en http://localhost:4321
```

---

## 🔑 Variables de Entorno

### Backend (`api/.env`)

```env
# Entorno: "development" o "production"
ENVIRONMENT=development

# URL de conexión a PostgreSQL
DATABASE_URL=postgresql://usuario:contraseña@localhost:5432/homewave

# Clave secreta para firmar los JWT (usa una cadena larga y aleatoria)
JWT_SECRET=tu_clave_secreta_super_segura

# Origen permitido para CORS (URL del frontend)
ORIGIN=http://localhost:4321
```

### Frontend (`web/.env`)

```env
# URL base del backend (sin barra al final)
API_URL=http://localhost:8000
```

---

## 🖥️ Uso

### Registro e Inicio de Sesión

1. Accede a `http://localhost:4321/register` para crear una cuenta.
2. Inicia sesión en `http://localhost:4321/login`.
3. La sesión se mantiene automáticamente mediante cookies JWT seguras.

### Agregar Música

Navega a la sección **Agregar** (`/add`):

- **Desde tu dispositivo:** Arrastra o selecciona archivos de audio. El sistema extrae automáticamente título, artista, álbum, género y portada de los metadatos ID3.
- **Desde YouTube:** Pega una o varias URLs de YouTube. El backend descarga el audio en segundo plano.

### Reproducción

- Haz clic en cualquier canción para iniciar la reproducción en el **reproductor global** que aparece en la parte inferior de la pantalla.
- El reproductor incluye controles de play/pausa, siguiente/anterior, barra de progreso y volumen.
- Desde la vista de una playlist, puedes reproducir **todas las canciones en orden** con el botón "Play All".

### Playlists

- Crea playlists desde la página principal.
- Añade canciones a cualquier playlist desde la búsqueda o la biblioteca.
- Reordena las canciones dentro de una playlist arrastrando los ítems.

### Búsqueda

Accede a `/search` y escribe cualquier término. El motor de búsqueda retorna resultados de **canciones, artistas, playlists y géneros** simultáneamente.

---

## 📡 API Reference

La API completa está documentada de forma interactiva en `http://localhost:8000/docs` (Swagger UI).

### Autenticación

| Método | Endpoint | Descripción |
|---|---|---|
| `POST` | `/api/auth/register` | Registrar nuevo usuario |
| `POST` | `/api/auth/login` | Iniciar sesión (establece cookie JWT) |
| `GET` | `/api/auth/verify` | Verificar sesión activa |

### Canciones

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/api/songs/get/{term}` | Búsqueda global en la biblioteca |
| `GET` | `/api/songs/stream/song/{id}` | Stream del archivo de audio |
| `GET` | `/api/songs/stream/cover/{id}` | Imagen de portada de la canción |
| `POST` | `/api/songs/add/youtube` | Importar desde YouTube |
| `POST` | `/api/songs/add/device` | Subir archivos desde el dispositivo |

### Playlists

| Método | Endpoint | Descripción |
|---|---|---|
| `POST` | `/api/playlist/create` | Crear una playlist |
| `GET` | `/api/playlist/get/{id}` | Obtener canciones de una playlist |
| `PUT` | `/api/playlist/update/{id}` | Actualizar nombre/descripción |
| `DELETE` | `/api/playlist/delete/{id}` | Eliminar una playlist |
| `POST` | `/api/playlist/add_song/{id}` | Añadir una canción a la playlist |
| `PUT` | `/api/playlist/reorder/{id}/songs/{song_id}` | Reordenar una canción |

### Álbumes y Autores

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/api/album/get` | Listar todos los álbumes |
| `POST` | `/api/album/create` | Crear un álbum |
| `PUT` | `/api/album/update/{id}` | Actualizar un álbum |
| `DELETE` | `/api/album/delete/{id}` | Eliminar un álbum |
| `GET` | `/api/author/get` | Listar todos los autores |
| `POST` | `/api/author/create` | Crear un autor |
| `PUT` | `/api/author/update/{id}` | Actualizar un autor |
| `DELETE` | `/api/author/delete/{id}` | Eliminar un autor |

> Todos los endpoints (excepto `/api/auth/register`, `/api/auth/login` y `/health`) requieren autenticación mediante cookie JWT.

---

## 📁 Estructura del Proyecto

```
Homewave/
├── api/                        # Backend FastAPI (Python)
│   ├── app.py                  # Punto de entrada, configuración de CORS y routers
│   ├── config.py               # Configuración por entorno (dev/prod)
│   ├── db.py                   # Conexión y ciclo de vida de la BD
│   ├── db.sql                  # Esquema SQL y funciones PL/pgSQL
│   ├── requirements.txt        # Dependencias de Python
│   └── src/
│       ├── controllers/        # Lógica de negocio por entidad
│       │   ├── auth.py
│       │   ├── songs.py
│       │   ├── playlist.py
│       │   ├── album.py
│       │   └── author.py
│       ├── routes/             # Definición de endpoints (FastAPI Routers)
│       │   ├── auth.py
│       │   ├── songs.py
│       │   ├── playlist.py
│       │   ├── album.py
│       │   └── author.py
│       ├── models/             # Modelos Pydantic y conexión a BD
│       ├── lib/                # Utilidades: JWT, hashing, helpers
│       └── media/              # Archivos de audio y portadas guardados localmente
│
└── web/                        # Frontend Astro (Node.js/TypeScript)
    ├── astro.config.mjs        # Configuración de Astro (SSR + Node adapter)
    ├── package.json            # Dependencias del frontend
    └── src/
        ├── pages/              # Páginas de la aplicación
        │   ├── index.astro     # Dashboard principal / biblioteca
        │   ├── login.astro     # Inicio de sesión
        │   ├── register.astro  # Registro de usuario
        │   ├── search.astro    # Búsqueda global
        │   ├── songs.astro     # Lista de canciones
        │   ├── add/            # Página para agregar música
        │   ├── album/          # Vista de álbum
        │   └── playlist/       # Vista de playlist
        ├── components/
        │   └── layout/
        │       └── Player.astro # Reproductor global de audio
        ├── layouts/            # Layouts base de Astro
        ├── lib/                # Helpers del frontend (fetch, auth)
        ├── middleware.ts       # Middleware de autenticación SSR
        └── styles/             # Estilos globales CSS / Tailwind
```

---

## 🛠️ Tecnologías

### Backend
- **[FastAPI](https://fastapi.tiangolo.com/)** — Framework web asíncrono para Python
- **[asyncpg](https://magicstack.github.io/asyncpg/)** — Driver asíncrono de PostgreSQL
- **[PyJWT](https://pyjwt.readthedocs.io/)** — Generación y validación de tokens JWT
- **[bcrypt](https://pypi.org/project/bcrypt/)** — Hashing seguro de contraseñas
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** — Descarga de audio desde YouTube
- **[mutagen](https://mutagen.readthedocs.io/)** — Extracción de metadatos ID3 de archivos de audio
- **[python-dotenv](https://pypi.org/project/python-dotenv/)** — Gestión de variables de entorno

### Frontend
- **[Astro](https://astro.build/)** v6 — Framework web con SSR y View Transitions
- **[Tailwind CSS](https://tailwindcss.com/)** v4 — Framework de utilidades CSS
- **[@astrojs/node](https://docs.astro.build/en/guides/integrations-guide/node/)** — Adapter para despliegue SSR en Node.js
- **TypeScript** — Tipado estático en el frontend

### Base de Datos
- **[PostgreSQL](https://www.postgresql.org/)** 14+ — Base de datos relacional principal
- **PL/pgSQL** — Funciones almacenadas para lógica compleja en la BD

---

## 📜 Licencia

Este proyecto está licenciado bajo los términos de la **GNU General Public License v3.0**.

Consulta el archivo [LICENSE](./LICENSE) para más detalles.

```
Homewave — Plataforma de streaming de música personal y autoalojada
Copyright (C) 2026  Uriel Candelas

Este programa es software libre: puedes redistribuirlo y/o modificarlo
bajo los términos de la Licencia Pública General GNU publicada por la
Free Software Foundation, ya sea la versión 3 de la Licencia, o
(a tu elección) cualquier versión posterior.
```

---

<p align="center">
  Hecho con ❤️ · UPIICSA · 2026
</p>
