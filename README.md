# Ticket Gastos App

App en Streamlit para registrar gastos a partir de fotos/imágenes de tickets (OCR con Tesseract)
o de forma manual. Los datos se guardan en una base de datos Postgres (Supabase) para que
persistan aunque la app se reinicie.

## Estructura

- `Home.py` — página **Identificador**: subir/tomar foto del ticket, detectar fecha y elementos.
- `pages/1_Registrar_Gasto.py` — confirmar y guardar los elementos del ticket, o registrar un gasto manual.
- `pages/2_Historial.py` — ver y eliminar gastos guardados.
- `ocr.py` — lógica de extracción de texto (Tesseract) y detección de fecha/elementos.
- `db.py` — conexión y operaciones sobre la base de datos.
- `sql/schema.sql` — script de creación de la tabla `gastos` (se ejecuta también automáticamente al iniciar la app).

## 1. Crear la base de datos en Supabase (gratis)

1. Crea una cuenta en [supabase.com](https://supabase.com) y un nuevo proyecto (elige una contraseña de base de datos y guárdala).
2. Ve a **Project Settings → Database → Connection string** y copia la cadena en modo **URI** (usa el puerto de *Session pooler*, típicamente `5432` o `6543`).
3. No es necesario correr `sql/schema.sql` a mano: la app crea la tabla `gastos` automáticamente la primera vez que se ejecuta. Si prefieres crearla tú mismo, puedes pegar ese script en el **SQL Editor** de Supabase.

## 2. Configurar los secretos

Copia el archivo de ejemplo y coloca tu cadena de conexión real:

```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Edita `.streamlit/secrets.toml` con tu URL de conexión de Supabase. Este archivo **no se sube a GitHub** (está en `.gitignore`).

> Alternativa para desarrollo local: si tienes PostgreSQL instalado en tu máquina (`brew install postgresql@16`), puedes usar una base de datos local mientras desarrollas, por ejemplo `url = "postgresql+psycopg2://usuario@localhost:5432/ticket_gastos_test"`, y cambiar a la URL de Supabase solo para el despliegue final.

## 3. Instalar Tesseract localmente (para probar en tu máquina)

- **macOS:** `brew install tesseract tesseract-lang`
- **Ubuntu/Debian:** `sudo apt install tesseract-ocr tesseract-ocr-spa`
- **Windows:** instala desde [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki)

En Streamlit Community Cloud esto se instala automáticamente gracias al archivo `packages.txt`.

## 4. Ejecutar localmente

```bash
python -m venv .venv
source .venv/bin/activate  # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run Home.py
```

## 5. Subir a GitHub

```bash
git init
git add .
git commit -m "Primera versión de la app de gastos"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/TU-REPO.git
git push -u origin main
```

Verifica que `.streamlit/secrets.toml` (con tu contraseña real) **no** esté incluido en el commit — el `.gitignore` ya lo excluye.

## 6. Desplegar en Streamlit Community Cloud

1. Ve a [share.streamlit.io](https://share.streamlit.io) y conecta tu cuenta de GitHub.
2. Elige el repositorio, la rama `main` y el archivo principal `Home.py`.
3. En **Advanced settings → Secrets**, pega el contenido de tu `.streamlit/secrets.toml` (con tu cadena de conexión real a Supabase).
4. Despliega. Como la base de datos vive en Supabase (no en el propio servidor de Streamlit), los datos persistirán aunque la app se reinicie, se actualice o se redepliegue.

## Notas sobre la detección automática

El OCR con Tesseract funciona mejor con fotos bien iluminadas, ticket plano y texto legible.
La detección de fecha y de artículos es heurística (basada en patrones comunes de tickets),
por lo que siempre podrás revisar y corregir los resultados antes de guardarlos, o ingresar
todo manualmente si el ticket no se lee bien.
