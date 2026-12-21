# Manual de instalación — Sistema de encuestas ARCUSUR

Al terminar estos pasos el sistema queda corriendo **igual que ahora**: con las dos encuestas
ya cargadas (encuesta **14 = 80 empleadores**, encuesta **15 = 184 titulados**) y los usuarios
listos para iniciar sesión.

> **Idea clave:** el `.env` solo *conecta* la aplicación a una base de datos; **no carga datos**.
> Los datos se cargan **una sola vez** restaurando el seed (Paso 3). Ese paso es la "migración".

---

## Qué pide la evaluación y dónde se cumple

| # | Requisito | Dónde se cumple en este manual |
|---|---|---|
| 1 | Código fuente y base de datos organizados, instalación fácil y **automatizada** | Pasos 1–5 (instalación automatizada con `restore.ps1` / `restore.sh`) |
| 2 | **Lista de usuarios y claves válidas** para instalar y revisar | Sección *Usuarios y credenciales válidas* |
| 3 | **Baterías de datos** suficientes (cargado **manual** y **simulado**) | Sección *Baterías de datos* |
| 4 | **Software y librerías** usados en documentos y desarrollo | Sección *Software y librerías utilizadas* |

> **Sobre el requisito 1 (automatización):** el proyecto se entrega como dos carpetas ya ordenadas
> (`tss_backend/` = código fuente + API + scripts de BD, `tss_frontend/` = interfaz web). La carga de
> toda la base (tablas + encuestas + usuarios) está **automatizada en un solo comando** con el script
> `db/seed/restore.ps1` (Windows) o `restore.sh` (Linux/macOS) del Paso 3 — no hay que crear tablas a
> mano.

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

Abre `http://localhost:3000` e inicia sesión con un usuario admin (ver la sección
*Usuarios y credenciales válidas* más abajo para la lista completa y la contraseña).

---

## Usuarios y credenciales válidas  *(requisito 2)*

### A) Credenciales de la base de datos (para instalar / restaurar)
Son las que usan el `.env` y el script de restauración del Paso 3:

| Dato | Valor |
|---|---|
| Base de datos | `tss` |
| Usuario | `postgres` (local) — en el entorno original el usuario es `tss` |
| Contraseña | la de tu instalación de PostgreSQL |

### B) Usuarios de la aplicación (para revisar el sistema)
El seed trae estos **3 usuarios administradores** (rol `ROLE_ADMIN` + `ROLE_USER`), todos activados:

| Correo | Nombre | Rol |
|---|---|---|
| `jhasesaat@gmail.com` | Jhaseft Saat | admin |
| `crisvera@saatsito.com` | Cris Vera | admin |
| `henry@saatico.com` | Henry Villarroel | admin |

### C) Fijar una contraseña conocida (credencial válida garantizada) ⭐
Las contraseñas se guardan cifradas con **BCrypt** y **no se pueden recuperar**. Para que el evaluador
entre sin depender de la clave original, abre la base y ejecuta esta sentencia **una vez** (deja la
clave `Evaluador2026!` en los tres usuarios admin). Se hace dentro del prompt de `psql` para que el
`$` del hash no sea interpretado por la terminal:

```bash
psql -U postgres -d tss
```
Pega dentro de psql y pulsa Enter:
```sql
UPDATE jhi_user
SET password_hash = '$2b$10$wXGdEnSCrv94JPC8z2eyK.Spd95tUS1lNy/wimX3l3sHRb8rqO9SO'
WHERE email IN ('jhasesaat@gmail.com','crisvera@saatsito.com','henry@saatico.com');
```
(Sal con `\q`.)

Después puedes iniciar sesión con:

| Correo | Contraseña |
|---|---|
| `jhasesaat@gmail.com` | `Evaluador2026!` |

> El hash de arriba corresponde exactamente a `Evaluador2026!` (BCrypt, cost 10). Si prefieres otra
> clave, genera su hash con `new BCryptPasswordEncoder().encode("tuClave")` o con `bcrypt` en Python.
> Este paso es **opcional** si ya conoces las contraseñas originales.

---

## Paso 7 — Comprobar que quedó igual que ahora

1. Dashboard de la encuesta 15 → **184** respuestas.
2. **Exportar → Excel completo** → descarga `encuesta_15.xlsx` con 3 hojas.
3. **Análisis** → un cruce muestra "respondieron ambas / entraron / excluidos".

Si estos tres funcionan, el sistema está idéntico al actual. ✔️

---

## Baterías de datos  *(requisito 3)*

El sistema se entrega con datos reales suficientes para evaluar toda la funcionalidad. Tras el Paso 3
la base queda con:

| Encuesta | Nombre | Respuestas | Tipo |
|---|---|---|---|
| **14** | Empleadores — Ing. de Sistemas | **80** | datos reales |
| **15** | Seguimiento a Titulados — Ing. de Sistemas | **184** | datos reales |
| 16 | Encuesta de ejemplo | 3 | prueba |
| 17 | Titulados · datos limpios | 179 | depurada |
| 18 | Empleadores · datos limpios | 80 | depurada |

### Cargado **manual** de datos
Hay tres formas de cargar más datos sin tocar la base directamente:
- **Importar Excel/CSV desde la interfaz:** *Encuestas → Importar*. El backend lo procesa con
  `SurveyImportService` + `FileReaderService` (lee `.xlsx` con Apache POI y `.csv` con Commons CSV),
  infiere tipos de pregunta y crea las respuestas.
- **Formulario público:** cada encuesta expone un formulario de llenado manual respuesta por respuesta
  (`PublicFormService`).
- **Desde definición JSON:** `POST /api/surveys/from-definition` recrea la **estructura** (preguntas,
  opciones, escalas, matrices) a partir de `db/seed/definitions/survey_14_definition.json` /
  `survey_15_definition.json`. Se regeneran con `python db/seed/generar_definiciones.py`.

### Cargado **simulado** de datos
El sistema puede generar datos simulados para evaluar la robustez estadística mediante **remuestreo
bootstrap**:

```
POST /api/surveys/{id}/simulate
Content-Type: application/json

{ "questionId": 451, "iterations": 1000 }
```

Lo atiende `SimulationController` → `SimulationService.bootstrap(...)`: remuestrea las respuestas reales
N veces (1000 por defecto) y devuelve intervalos y estadísticos simulados. Sirve para demostrar la
funcionalidad analítica incluso con muestras pequeñas.

---

## Software y librerías utilizadas  *(requisito 4)*

### Herramientas de desarrollo y ejecución
| Herramienta | Versión | Uso |
|---|---|---|
| Java JDK | 21 | lenguaje del backend |
| Spring Boot | 4.1.1 | framework del backend |
| Maven (wrapper `mvnw`) | incluido | build/dependencias del backend |
| PostgreSQL | 17 | base de datos |
| Node.js | 20+ | runtime del frontend |
| Next.js / React | 16 / 19 | framework del frontend |
| Python | 3.12 | scripts de datos, definiciones y gráficos |
| Docker | opcional | contenedor (hay `Dockerfile`) |

### Librerías del backend (`pom.xml`)
- **Spring Boot Starters:** Web MVC, Data JPA, Security.
- **PostgreSQL JDBC Driver** — conexión a la base.
- **dotenv-java** — lectura del `.env`.
- **jjwt (api/impl/jackson) 0.12.6** — tokens JWT de autenticación.
- **Apache POI (poi-ooxml) 5.3.0** — lectura/escritura de Excel.
- **Commons CSV 1.12 / Commons IO 2.18** — lectura de CSV y archivos.
- **Commons Math3 3.6.1** — chi-cuadrado, Fisher y bootstrap.
- **Commons Text 1.13** — normalización de texto (tildes, mayúsculas).
- **JaCoCo 0.8.12** — cobertura de código de las pruebas.

### Librerías del frontend (`package.json`)
- **Next.js 16**, **React 19**, **axios** (peticiones HTTP), **recharts** (gráficos),
  **Tailwind CSS 4**, **TypeScript 5**.

### Herramientas usadas para los documentos del informe
- Scripts **Python** en `docs/informe/handoff/scripts/` (`an.py`, `charts184.py`) que generan las
  figuras `.png` y los informes de análisis.
- Entregables y PDF del informe en `docs/informe/handoff/`.

---

## Apéndice — Los 4 archivos Java más importantes

El corazón del sistema (código fuente completo en `tss_backend/src/main/java/com/jhaseft/tss/`):

| Archivo | Qué hace |
|---|---|
| `service/SurveyImportService.java` | Carga/parseo de encuestas: convierte Excel/CSV en encuestas, preguntas y respuestas. |
| `service/AnalysisService.java` | Estadística descriptiva y frecuencias por pregunta. |
| `service/MultivariateAnalysisService.java` | Cruces, chi-cuadrado/Fisher y análisis multivariable. |
| `service/ExportService.java` | Exporta los resultados a Excel. |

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
