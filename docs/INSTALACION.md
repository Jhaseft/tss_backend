# Manual de instalación — Sistema de encuestas ARCUSUR

Deja el sistema corriendo en una máquina nueva **con los datos ya cargados**
(encuesta 14 = 80 empleadores, encuesta 15 = 184 titulados) y los usuarios admin listos.

## 1. Requisitos

| Componente | Versión | Nota |
|---|---|---|
| Java (JDK) | 21 | para el backend Spring Boot |
| PostgreSQL | 17 | el seed se generó con pg_dump 17 |
| Node.js | 20+ | para el frontend Next.js |
| Maven | se usa el wrapper `mvnw` incluido | no hace falta instalar Maven |

No hace falta crear tablas a mano: el seed trae el esquema completo y, además, el backend
usa `spring.jpa.hibernate.ddl-auto=update`, que ajusta el esquema desde las entidades al arrancar.

## 2. Base de datos (datos ya cargados)

El seed está en `tss_backend/db/seed/tss_seed.sql`. Es un volcado completo (esquema + datos).

### Windows (PowerShell)
```powershell
cd tss_backend\db\seed
.\restore.ps1 -DbHost localhost -Port 5432 -DbName tss -DbUser postgres
```

### Linux / macOS
```bash
cd tss_backend/db/seed
DB_USER=postgres ./restore.sh
```

El script crea la base `tss`, restaura el seed y al final imprime la verificación:

```
 survey_id | count
-----------+-------
        14 |    80
        15 |   184
```

> Si prefieres hacerlo a mano:
> ```bash
> createdb -U postgres tss
> psql -U postgres -d tss -v ON_ERROR_STOP=1 -f tss_seed.sql
> ```

## 3. Backend (Spring Boot)

Crea `tss_backend/.env` (no se versiona) con tus datos locales:

```properties
APP_NAME=tss
PORT=8000
FRONTEND_URL=http://localhost:3000
DB_URL=jdbc:postgresql://localhost:5432/tss?sslmode=disable
DB_USER=postgres
DB_PASSWORD=<tu_password_de_postgres>
JWT_SECRET=<cadena_larga_aleatoria_min_32_caracteres>
```

Arrancar:
```bash
cd tss_backend
./mvnw spring-boot:run        # Windows: .\mvnw.cmd spring-boot:run
```
Queda escuchando en `http://localhost:8000`.

## 4. Frontend (Next.js)

Crea `tss_frontend/.env.local`:
```properties
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Arrancar:
```bash
cd tss_frontend
npm install
npm run dev                   # desarrollo en http://localhost:3000
# o para producción:
npm run build && npm start
```

## 5. Acceso

Abre `http://localhost:3000` e inicia sesión con uno de los usuarios del seed:

| Correo | Rol |
|---|---|
| `jhasesaat@gmail.com` | admin |
| `crisvera@saatsito.com` | admin |
| `henry@saatico.com` | admin |

> Las contraseñas son las del entorno original (hash en el seed). Si no las tienes,
> crea un usuario nuevo con `POST /api/users` o restablece el hash directamente en
> `jhi_user.password_hash` (BCrypt).

## 6. Verificación rápida

1. Dashboard de la encuesta 15 → debe mostrar **184** respuestas.
2. **Exportar → Excel completo** → descarga `encuesta_15.xlsx` con 3 hojas (M08).
3. **Análisis** → un cruce declara "respondieron ambas / entraron / excluidos" (M06).

## 7. Notas

- **No uses `C:\Users\ASUS\Desktop\TSS\data_ejemplo`**: esos `.xlsx` están desactualizados
  (titulados 148, empleadores 53). Los datos vigentes (184/80) son los del seed.
- **Definiciones de encuesta (JSON)**: en `db/seed/definitions/` están `survey_14_definition.json`
  y `survey_15_definition.json`, el payload exacto de `POST /api/surveys/from-definition`. Sirven para
  recrear la **estructura** (preguntas, opciones, escalas Likert, matrices) sin depender de los `.xlsx`.
  Solo contienen estructura (sin datos de encuestados), por eso sí se versionan. Para recrear la
  estructura en otra instancia:
  ```bash
  curl -X POST http://localhost:8000/api/surveys/from-definition \
    -H "Content-Type: application/json" \
    --data-binary @db/seed/definitions/survey_15_definition.json
  ```
  Se regeneran desde el seed con `python db/seed/generar_definiciones.py`.
- Para cargar **otras** encuestas desde cero: subir el archivo en *Admin → Encuestas → Subir*
  (`POST /api/surveys/{id}/import-responses`) o crear la definición con
  `POST /api/surveys/from-definition`.
- El seed contiene datos de contacto de encuestados: **no publicar `tss_seed.sql` en un repo
  público** (va en `.gitignore`); entregarlo al ingeniero por un canal privado.
