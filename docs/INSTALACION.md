# Manual de instalación — Sistema de encuestas ARCUSUR

Al terminar estos pasos el sistema queda corriendo **igual que ahora**: con las dos encuestas
ya cargadas (encuesta **14 = 80 empleadores**, encuesta **15 = 184 titulados**) y los usuarios
listos para iniciar sesión.

> **Idea clave:** el `.env` solo *conecta* la aplicación a una base de datos; **no carga datos**.
> Los datos se cargan **una sola vez** restaurando el seed (Paso 3). Ese paso es la "migración".

---

## Paso 0 — Instalar lo necesario

| Programa | Versión | Para qué |
|---|---|---|
| **PostgreSQL** | 17 | base de datos |
| **Java JDK** | 21 | backend |
| **Node.js** | 20 o más | frontend |

Comprueba que están instalados:
```bash
psql --version      # debe decir 17.x
java -version       # debe decir 21
node --version      # 20 o más
```

---

## Paso 1 — Descomprimir el proyecto

Deja las dos carpetas juntas:
```
proyecto/
 ├─ tss_backend/
 └─ tss_frontend/
```
El archivo de datos `tss_backend/db/seed/tss_seed.sql` se entrega aparte (tiene datos de
contacto, no viaja en el repositorio): colócalo dentro de `tss_backend/db/seed/`.

---

## Paso 2 — Crear la base de datos vacía

```bash
createdb -U postgres tss
```
Si te pide contraseña, es la de tu usuario de PostgreSQL. (Si el usuario no es `postgres`,
cámbialo en el comando.)

---

## Paso 3 — Cargar los datos (la "migración") ⭐

Este paso llena la base con TODO (tablas + encuestas + usuarios). Es un solo comando.

**Windows (PowerShell):**
```powershell
cd tss_backend\db\seed
.\restore.ps1 -DbUser postgres
```

**Linux / macOS:**
```bash
cd tss_backend/db/seed
DB_USER=postgres ./restore.sh
```

Al final debe imprimir exactamente esto (así confirmas que cargó bien):
```
 survey_id | count
-----------+-------
        14 |    80
        15 |   184
```

> ¿Prefieres a mano, sin script? Es lo mismo:
> ```bash
> psql -U postgres -d tss -f tss_seed.sql
> ```

---

## Paso 4 — Configurar y arrancar el BACKEND

Crea el archivo `tss_backend/.env` con este contenido (cambia solo la contraseña y el secreto):
```properties
APP_NAME=tss
PORT=8000
FRONTEND_URL=http://localhost:3000
DB_URL=jdbc:postgresql://localhost:5432/tss?sslmode=disable
DB_USER=postgres
DB_PASSWORD=TU_CONTRASEÑA_DE_POSTGRES
JWT_SECRET=pon_aqui_una_cadena_larga_de_al_menos_32_caracteres
```

Arranca:
```bash
cd tss_backend
./mvnw spring-boot:run          # Windows: .\mvnw.cmd spring-boot:run
```
Cuando veas *"Started ... in X seconds"* el backend está en `http://localhost:8000`.

---

## Paso 5 — Configurar y arrancar el FRONTEND

Crea el archivo `tss_frontend/.env.local`:
```properties
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Arranca:
```bash
cd tss_frontend
npm install
npm run dev
```
Queda en `http://localhost:3000`.

---

## Paso 6 — Entrar al sistema

Abre `http://localhost:3000` e inicia sesión con un usuario del seed:

| Correo | Rol |
|---|---|
| `jhasesaat@gmail.com` | admin |
| `crisvera@saatsito.com` | admin |
| `henry@saatico.com` | admin |

(Las contraseñas son las del entorno original. Si no las tienes, crea otro usuario desde
*Usuarios → Nuevo usuario* o restablece el hash BCrypt en `jhi_user.password_hash`.)

---

## Paso 7 — Comprobar que quedó igual que ahora

1. Dashboard de la encuesta 15 → **184** respuestas.
2. **Exportar → Excel completo** → descarga `encuesta_15.xlsx` con 3 hojas.
3. **Análisis** → un cruce muestra "respondieron ambas / entraron / excluidos".

Si estos tres funcionan, el sistema está idéntico al actual. ✔️

---

## Preguntas frecuentes

**¿El `.env` carga los datos?** No. Solo conecta la app a la base. Los datos los carga el Paso 3.

**¿Tengo que correr el Paso 3 cada vez?** No. Es una sola vez. Luego solo arrancas backend (Paso 4)
y frontend (Paso 5).

**¿Y si cambio las entidades del backend?** No pasa nada con los datos: el backend usa
`ddl-auto=update`, que solo agrega/ajusta columnas que falten; no borra lo cargado.

**No uses `data_ejemplo`.** Los `.xlsx` de esa carpeta están desactualizados (148 titulados / 53
empleadores). Los datos vigentes (184 / 80) son los del seed del Paso 3.

**Definiciones de encuesta (JSON).** En `db/seed/definitions/` están `survey_14_definition.json` y
`survey_15_definition.json`: el cuerpo exacto de `POST /api/surveys/from-definition` para recrear la
**estructura** (preguntas, opciones, escalas, matrices) sin los `.xlsx`. Solo tienen estructura, sin
datos de encuestados. Se regeneran con `python db/seed/generar_definiciones.py`.
