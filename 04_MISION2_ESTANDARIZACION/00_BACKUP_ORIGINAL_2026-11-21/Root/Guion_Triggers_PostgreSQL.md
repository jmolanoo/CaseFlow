# Guión y Showcase Técnico de Triggers en PostgreSQL (INSERT, UPDATE, DELETE)

**Subtítulo:** Demostración Operativa en Vivo, Comparativa de Tablas Antes y Después, Explicación Exhaustiva de Triggers y Auditoría Transaccional en las 4 Bases de Datos  
**Entorno de Ejecución:** PostgreSQL 16 sobre Contenedor Docker (`postgres-server`)  
**Autor:** Antigravity AI Engineering Team  
**Fecha:** Noviembre de 2026  
**Versión Documental:** 2.0 (Micro-Detallado Paso a Paso con Tablas Antes/Después y Sentencias Repetidas)

---

## 1\. Guía Rápida de Acceso y Ejecución en Terminal

Para realizar la demostración interactiva en vivo, abra su terminal y conéctese a la base de datos correspondiente utilizando el cliente interactivo `psql` dentro del contenedor Docker:

```sh
# Conectarse al Caso 1: Industria Automotriz
docker exec -it postgres-server psql -U postgres -d db_automotriz

# Conectarse al Caso 2: Mantenimiento de Maquinaria Pesada
docker exec -it postgres-server psql -U postgres -d db_maquinaria

# Conectarse al Caso 3: Carga Multimodal y Logística
docker exec -it postgres-server psql -U postgres -d db_carga_multimodal

# Conectarse al Caso 4: Programación de Transporte Urbano
docker exec -it postgres-server psql -U postgres -d db_transporte_urbano
```

> **Comando de Reseteo Preventivo:**  
> Si desea reiniciar todas las bases de datos a su estado semilla inicial limpio antes o después de la presentación:

```sh
docker exec -i postgres-server psql -U postgres -d db\_automotriz < /home/ubuntu/antigravity-bot/sql\_scripts/01\_automotriz.sql
docker exec -i postgres-server psql -U postgres -d db\_maquinaria < /home/ubuntu/antigravity-bot/sql\_scripts/02\_maquinaria.sql
docker exec -i postgres-server psql -U postgres -d db\_carga\_multimodal < /home/ubuntu/antigravity-bot/sql\_scripts/03\_carga\_multimodal.sql
docker exec -i postgres-server psql -U postgres -d db\_transporte\_urbano < /home/ubuntu/antigravity-bot/sql\_scripts/04\_transporte\_urbano.sql
```

---

## 2\. Matriz Resumen de Triggers Implementados

| Caso | Base de Datos | Tabla Afectada | Momento y Evento | Nombre del Trigger | Función PL/pgSQL | Impacto / Efecto Colateral Principal |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **1\. Automotriz** | `db_automotriz` | `componentes` | `AFTER INSERT` | `trg_componentes_after_insert` | `fn_trg_componente_after_insert()` | Suma costo al vehículo, pasa estado a `EN_PROCESO`, fija `fecha_inicio` y audita en JSONB. |
| **1\. Automotriz** | `db_automotriz` | `vehiculos` | `BEFORE UPDATE` | `trg_vehiculos_before_update` | `fn_trg_vehiculo_before_update()` | Bloquea salto ilegal de `PLANIFICADO` a `FINALIZADO`, asigna `fecha_fin` y audita diff. |
| **1\. Automotriz** | `db_automotriz` | `vehiculos` | `BEFORE DELETE` | `trg_vehiculos_before_delete` | `fn_trg_vehiculo_before_delete()` | Bloquea eliminación de unidades en producción/aprobadas; permite borradores y audita. |
| **2\. Maquinaria** | `db_maquinaria` | `lecturas_telemetria` | `AFTER INSERT` | `trg_lecturas_telemetria_after_insert` | `fn_trg_lectura_telemetria_after_insert()` | Detecta exceso de umbral crítico IoT, marca anomalía, pasa máquina a alerta y autogenera Orden Crítica. |
| **2\. Maquinaria** | `db_maquinaria` | `ordenes_trabajo` | `BEFORE UPDATE` | `trg_ordenes_trabajo_before_update` | `fn_trg_orden_trabajo_before_update()` | Al finalizar orden, asigna `fecha_cierre`, retorna máquina a `OPERATIVO` y renueva mantenimiento. |
| **2\. Maquinaria** | `db_maquinaria` | `ordenes_trabajo` | `BEFORE DELETE` | `trg_ordenes_trabajo_before_delete` | `fn_trg_orden_trabajo_before_delete()` | Bloquea borrado de órdenes activas/cerradas bajo norma ISO 55000; audita canceladas. |
| **3\. Carga** | `db_carga_multimodal` | `tramos_multimodales` | `AFTER INSERT` | `trg_tramos_multimodales_after_insert` | `fn_trg_tramo_multimodal_after_insert()` | Valida capacidad de tonelaje, suma carga al vehículo (`CARGANDO`), pasa envío a `EN_TRANSITO`. |
| **3\. Carga** | `db_carga_multimodal` | `tramos_multimodales` | `AFTER UPDATE` | `trg_tramos_multimodales_after_update` | `fn_trg_tramo_multimodal_after_update()` | Al completar tramo, descuenta peso del vehículo (`DISPONIBLE`), entrega envío y crea evento GPS. |
| **3\. Carga** | `db_carga_multimodal` | `envios_carga` | `BEFORE DELETE` | `trg_envios_carga_before_delete` | `fn_trg_envio_carga_before_delete()` | Bloquea borrado de envíos en curso o entregados por ley aduanera; audita cancelados. |
| **4\. Urbano** | `db_transporte_urbano` | `despachos_programados` | `BEFORE INSERT` | `trg_despachos_before_insert` | `fn_trg_despacho_before_insert()` | Valida jornada (\<8h) y bus disponible; pasa bus a `EN_RUTA` y conductor a `EN_TURNO`. |
| **4\. Urbano** | `db_transporte_urbano` | `despachos_programados` | `AFTER INSERT` | `trg_despachos_after_insert` | `fn_trg_despacho_after_insert()` | Audita inserción del despacho en bitácora transaccional. |
| **4\. Urbano** | `db_transporte_urbano` | `despachos_programados` | `BEFORE UPDATE` | `trg_despachos_before_update` | `fn_trg_despacho_before_update()` | Calcula retraso (\>10 min pasa a `RETRASADO`); al cumplir suma km a bus y horas a chofer, y los libera. |
| **4\. Urbano** | `db_transporte_urbano` | `despachos_programados` | `BEFORE DELETE` | `trg_despachos_before_delete` | `fn_trg_despacho_before_delete()` | Bloquea eliminación de despachos cumplidos por control tarifario; libera recursos en cancelados. |

---

## 3\. Guión Showcase \- Caso 1: Trazabilidad y Ensamblaje Automotriz (`db_automotriz`)

### Contexto del Negocio y Escenario

En una planta de manufactura automotriz bajo estándares IATF 16949 e ISO 9001, cada vehículo identificado por su VIN atraviesa estaciones secuenciales. La base de datos debe evitar discrepancias financieras en costos de componentes, impedir que un chasis sin ensamblar se marque falsamente como finalizado, y prohibir la eliminación accidental de autos en curso para preservar la trazabilidad fiscal y de seguridad vial.

```
erDiagram
    vehiculos ||--o{ componentes : "incorpora"
    vehiculos ||--o{ registros_ensamblaje : "registra_paso"
    lineas_ensamblaje ||--o{ vehiculos : "ensambla"
    vehiculos {
        int id_vehiculo PK
        varchar vin UK
        varchar estado
        numeric costo_acumulado
        timestamp fecha_inicio
        timestamp fecha_fin
    }
    componentes {
        int id_componente PK
        int id_vehiculo FK
        varchar nombre_componente
        numeric costo_unitario
    }
```

---

### Showcase 1.1: Trigger AFTER INSERT en Componentes (`trg_componentes_after_insert`)

#### 1\. Narrativa para la Sustentación

> *"En este escenario, el operario de la estación de tren motriz procede a registrar la instalación física de un módulo de celdas de litio de alto rendimiento en el vehículo VIN `1HGCR2F83HA001002` (ID 2). Actualmente el vehículo cuenta con un costo acumulado base de 4,500.00 USD. Queremos demostrar cómo, al registrarse el componente, el trigger se activa automáticamente en el motor de base de datos para sumar el costo del nuevo componente (6,800.00 USD) al saldo del vehículo, asegurar su transición de estado a `EN_PROCESO`, estampar su `fecha_inicio` y registrar una bitácora de auditoría forense en JSONB, sin necesidad de que la aplicación cliente haga cálculos manuales."*

#### 2\. Paso 1: Consulta del Estado Previo de la Tabla (Antes del Cambio)

Antes de ejecutar la inserción, inspeccionamos el estado actual del vehículo receptor (ID 2\) y el listado de componentes que tiene asignados hasta el momento.

**Sentencia para ver el vehículo receptor antes de la inserción:**

```sql
SELECT id_vehiculo, vin, modelo, estado, costo_acumulado, fecha_inicio FROM vehiculos WHERE id_vehiculo = 2;
```

*Salida en consola (Estado Previo del Vehículo):*

```
id_vehiculo |        vin        |       modelo       |   estado   | costo_acumulado |        fecha_inicio        
-------------+-------------------+--------------------+------------+-----------------+----------------------------
           2 | 1HGCR2F83HA001002 | SUV Everest Hybrid | EN_PROCESO |         4500.00 | 2026-11-17 23:34:50.128012
(1 row)
```

**Sentencia para ver los componentes instalados previamente en el vehículo 2:**

```sql
SELECT id_componente, id_vehiculo, numero_parte, nombre_componente, costo_unitario, estado FROM componentes WHERE id_vehiculo = 2;
```

*Salida en consola (Componentes Previos del Vehículo 2):*

```
id_componente | id_vehiculo | numero_parte |          nombre_componente           | costo_unitario |   estado   
---------------+-------------+--------------+--------------------------------------+----------------+------------
             4 |           2 | CH-9922      | Estructura Monocasco Acero Reforzado |        4500.00 | ENSAMBLADO
(1 row)
```

*Diagnóstico del Estado Previo:* El vehículo tiene un único componente base instalado (ID 4, Chasis Monocasco) con un costo acumulado de exactamente **4,500.00 USD**.

#### 3\. Paso 2: Explicación de la Sentencia a Ejecutar

Se va a ejecutar una sentencia `INSERT` sobre la tabla `componentes`. Los datos que se van a insertar son:

- `id_vehiculo = 2`: Asocia el componente al SUV Everest Hybrid.  
- `numero_parte = 'BAT-LIT-90'`: Código de parte estandarizado de la batería.  
- `nombre_componente = 'Módulo de Celdas de Litio 90 kWh'`: Denominación física del repuesto.  
- `costo_unitario = 6800.00`: Costo financiero en USD del componente.  
- `numero_lote = 'LOTE-2026-B9'`: Trazabilidad de lote del proveedor.  
- `estado = 'ENSAMBLADO'`: Estado inicial del componente.

#### 4\. Paso 3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia

Al ejecutarse la sentencia, PostgreSQL activa el trigger `trg_componentes_after_insert` configurado como `AFTER INSERT ON componentes FOR EACH ROW EXECUTE FUNCTION fn_trg_componente_after_insert()`. Internamente, el trigger ejecuta la siguiente secuencia:

1. **Lectura de variables del registro nuevo (`NEW`):** Extrae el identificador del vehículo receptor (`NEW.id_vehiculo = 2`) y el costo de la pieza (`NEW.costo_unitario = 6800.00`).  
2. **Cálculo acumulativo colateral:** Dispara una actualización matemática en la tabla `vehiculos`: `costo_acumulado = costo_acumulado + NEW.costo_unitario`. Esto elevará el costo total del vehículo de 4,500.00 a **11,300.00 USD**.  
3. **Gestión de ciclo de vida del chasis:** Evalúa si el vehículo estuviese en `PLANIFICADO`; en caso afirmativo, lo promueve a `EN_PROCESO` y asigna `fecha_inicio = CURRENT_TIMESTAMP`. Dado que ya estaba en proceso, preserva su fecha de inicio y ratifica el estado.  
4. **Auditoría Transaccional Estructurada:** Invoca la función `to_jsonb(NEW)` e inserta un nuevo registro en la tabla `auditoria_automotriz` detallando la operación `INSERT`, la tabla `componentes`, el ID del componente y el timestamp exacto del servidor.

#### 5\. Paso 4: Ejecución de la Sentencia de Acción (Copiar y Pegar)

```sql
INSERT INTO componentes (id_vehiculo, numero_parte, nombre_componente, costo_unitario, numero_lote, estado)
VALUES (2, 'BAT-LIT-90', 'Módulo de Celdas de Litio 90 kWh', 6800.00, 'LOTE-2026-B9', 'ENSAMBLADO');
```

*Resultado emitido por PostgreSQL:*

```
INSERT 0 1
```

#### 6\. Paso 5: Consulta para Mostrar la Tabla Después del Cambio (`componentes`)

Volvemos a consultar la tabla `componentes` para confirmar que la fila se registró con éxito.

```sql
SELECT id_componente, id_vehiculo, numero_parte, nombre_componente, costo_unitario, estado FROM componentes WHERE id_vehiculo = 2;
```

*Salida en consola (Componentes Actualizados del Vehículo 2):*

```
id_componente | id_vehiculo | numero_parte |          nombre_componente           | costo_unitario |   estado   
---------------+-------------+--------------+--------------------------------------+----------------+------------
             4 |           2 | CH-9922      | Estructura Monocasco Acero Reforzado |        4500.00 | ENSAMBLADO
             8 |           2 | BAT-LIT-90   | Módulo de Celdas de Litio 90 kWh     |        6800.00 | ENSAMBLADO
(2 rows)
```

*Análisis del Cambio en la Tabla Directa:* Se evidencia la incorporación de la fila con `id_componente = 8`, `numero_parte = 'BAT-LIT-90'` y `costo_unitario = 6800.00`.

#### 7\. Paso 6: Consultas para Mostrar Tablas Secundarias Afectadas y Auditoría Forense

Ahora comprobamos el impacto del trigger sobre la tabla secundaria `vehiculos` y en la bitácora `auditoria_automotriz`.

**Sentencia para verificar la actualización automática del vehículo (Misma sentencia del inicio):**

```sql
SELECT id_vehiculo, vin, modelo, estado, costo_acumulado, fecha_inicio FROM vehiculos WHERE id_vehiculo = 2;
```

*Salida en consola (Vehículo con Costo Incrementado por el Trigger):*

```
id_vehiculo |        vin        |       modelo       |   estado   | costo_acumulado |        fecha_inicio        
-------------+-------------------+--------------------+------------+-----------------+----------------------------
           2 | 1HGCR2F83HA001002 | SUV Everest Hybrid | EN_PROCESO |        11300.00 | 2026-11-17 23:34:50.128012
(1 row)
```

*Efecto Verificado:* La columna `costo_acumulado` subió de manera totalmente automática de **4500.00** a **11300.00 USD**.

**Sentencia para verificar la bitácora de auditoría transaccional:**

```sql
SELECT id_auditoria, tabla_afectada, operacion, id_registro_afectado, 
       datos_nuevos->>'nombre_componente' AS componente, 
       datos_nuevos->>'costo_unitario' AS costo_agregado, fecha_hora 
FROM auditoria_automotriz 
ORDER BY id_auditoria DESC LIMIT 1;
```

*Salida en consola (Auditoría Forense JSONB):*

```
id_auditoria | tabla_afectada | operacion | id_registro_afectado |            componente            | costo_agregado |         fecha_hora         
--------------+----------------+-----------+----------------------+----------------------------------+----------------+----------------------------
           14 | componentes    | INSERT    |                    8 | Módulo de Celdas de Litio 90 kWh | 6800.00        | 2026-11-17 23:35:38.082179
(1 row)
```

---

### Showcase 1.2: Trigger BEFORE UPDATE en Vehículos (`trg_vehiculos_before_update`)

#### 1\. Narrativa para la Sustentación

> *"En este showcase demostramos la capacidad de control y validación de reglas de negocio en tiempo real. Primero provocamos intencionalmente un error: un usuario intenta actualizar un vehículo que está apenas en estado `PLANIFICADO` (ID 4\) directamente a `FINALIZADO`, saltándose las estaciones de trabajo. El trigger `BEFORE UPDATE` intercepta la transacción antes de escribir en disco y aborta la operación con un `RAISE EXCEPTION`. Luego, demostramos una actualización válida sobre un auto que sí está en ensamblaje (ID 1), observando cómo el trigger valida la transición, estampa en milisegundos la `fecha_fin` y registra el diferencial de estados en la auditoría."*

#### 2\. Escenario A: Intento de Transición Inválida (Bloqueo por Regla de Calidad)

**Paso 1.2.A.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):** Inspeccionamos el estado del vehículo 4 antes de intentar modificarlo.

```sql
SELECT id_vehiculo, vin, modelo, estado, costo_acumulado, fecha_fin FROM vehiculos WHERE id_vehiculo = 4;
```

*Salida en consola (Estado Previo del Vehículo 4):*

```
id_vehiculo |        vin        |     modelo     |   estado    | costo_acumulado | fecha_fin 
-------------+-------------------+----------------+-------------+-----------------+-----------
           4 | 3VW2B7AJ9HM002002 | Sedán Volta EV | PLANIFICADO |            0.00 | 
(1 row)
```

*Diagnóstico del Estado Previo:* El vehículo 4 se encuentra en estado `PLANIFICADO`, su costo acumulado es `0.00` y no posee `fecha_fin`.

**Paso 1.2.A.2: Explicación de la Sentencia a Ejecutar:** Se intenta ejecutar un `UPDATE vehiculos SET estado = 'FINALIZADO' WHERE id_vehiculo = 4;`. Esta sentencia intenta forzar el estado a `FINALIZADO` sin haber registrado ningún componente ni haber pasado por ensamblaje.

**Paso 1.2.A.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_vehiculos_before_update` se dispara `BEFORE UPDATE FOR EACH ROW`:

1. Compara las variables `OLD` (registro actual en tabla) y `NEW` (registro que se intenta guardar).  
2. Evalúa la condición estricta: `IF OLD.estado = 'PLANIFICADO' AND NEW.estado = 'FINALIZADO' THEN`.  
3. Al cumplirse la condición, el motor ejecuta un `RAISE EXCEPTION` con código de error, cancelando inmediatamente la transacción e impidiendo cualquier modificación sobre la base de datos (Rollback automático).

**Paso 1.2.A.4: Sentencia de Actualización a Ejecutar (Copiar y Pegar):**

```sql
UPDATE vehiculos SET estado = 'FINALIZADO' WHERE id_vehiculo = 4;
```

*Excepción Emitida por PostgreSQL (Bloqueo en Tiempo Real):*

```
ERROR:  Regla de negocio violada: El vehículo VIN 3VW2B7AJ9HM002002 no puede finalizarse directamente desde PLANIFICADO.
CONTEXT:  PL/pgSQL function fn_trg_vehiculo_before_update() line 5 at RAISE
```

**Paso 1.2.A.5: Consulta para Mostrar la Tabla Después del Intento Fallido:** Volvemos a consultar la tabla `vehiculos` con la misma sentencia para demostrar que los datos no sufrieron alteración.

```sql
SELECT id_vehiculo, vin, modelo, estado, costo_acumulado, fecha_fin FROM vehiculos WHERE id_vehiculo = 4;
```

*Salida en consola (Verificación de Integridad Inviolable):*

```
id_vehiculo |        vin        |     modelo     |   estado    | costo_acumulado | fecha_fin 
-------------+-------------------+----------------+-------------+-----------------+-----------
           4 | 3VW2B7AJ9HM002002 | Sedán Volta EV | PLANIFICADO |            0.00 | 
(1 row)
```

*Conclusión del Escenario A:* El vehículo 4 permanece en estado `PLANIFICADO`. El trigger protegió exitosamente la base de datos de datos inconsistentes.

#### 3\. Escenario B: Transición Legítima y Asignación Automática de Timestamp

**Paso 1.2.B.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):** Consultamos el estado previo del vehículo 1 (`SUV Everest Hybrid`), el cual sí está en proceso.

```sql
SELECT id_vehiculo, vin, modelo, estado, costo_acumulado, fecha_fin FROM vehiculos WHERE id_vehiculo = 1;
```

*Salida en consola (Estado Previo del Vehículo 1):*

```
id_vehiculo |        vin        |       modelo       |   estado   | costo_acumulado | fecha_fin 
-------------+-------------------+--------------------+------------+-----------------+-----------
           1 | 1HGCR2F83HA001001 | SUV Everest Hybrid | EN_PROCESO |        14500.00 | 
(1 row)
```

*Diagnóstico del Estado Previo:* El vehículo 1 tiene estado `EN_PROCESO`, un costo acumulado de `14500.00` USD y su campo `fecha_fin` es nulo (`NULL`).

**Paso 1.2.B.2: Explicación de la Sentencia a Ejecutar:** Se va a ejecutar la finalización oficial del vehículo tras haber superado las pruebas de calidad: `UPDATE vehiculos SET estado = 'FINALIZADO' WHERE id_vehiculo = 1;`. Nótese que la sentencia no envía ningún valor para la columna `fecha_fin`.

**Paso 1.2.B.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_vehiculos_before_update` intercepta la sentencia:

1. Valida que `OLD.estado != 'PLANIFICADO'`, por lo que no hay violación de transición.  
2. Detecta que `NEW.estado = 'FINALIZADO'`, por lo cual ejecuta en memoria: `NEW.fecha_fin := CURRENT_TIMESTAMP;` antes de que el registro sea escrito en las páginas de disco.  
3. Genera un registro de auditoría en `auditoria_automotriz` serializando el estado previo (`OLD.estado`) y el estado nuevo (`NEW.estado`).  
4. Retorna el objeto `NEW` enriquecido para que PostgreSQL complete la escritura.

**Paso 1.2.B.4: Sentencia de Actualización a Ejecutar (Copiar y Pegar):**

```sql
UPDATE vehiculos SET estado = 'FINALIZADO' WHERE id_vehiculo = 1;
```

*Resultado emitido por PostgreSQL:*

```
UPDATE 1
```

**Paso 1.2.B.5: Consulta para Mostrar la Tabla Después del Cambio (`vehiculos`):** Volvemos a consultar el vehículo 1 con la misma sentencia para observar las columnas actualizadas.

```sql
SELECT id_vehiculo, vin, modelo, estado, costo_acumulado, fecha_fin FROM vehiculos WHERE id_vehiculo = 1;
```

*Salida en consola (Vehículo Finalizado con Timestamp Autogenerado):*

```
id_vehiculo |        vin        |       modelo       |   estado   | costo_acumulado |         fecha_fin          
-------------+-------------------+--------------------+------------+-----------------+----------------------------
           1 | 1HGCR2F83HA001001 | SUV Everest Hybrid | FINALIZADO |        14500.00 | 2026-11-17 23:35:38.487494
(1 row)
```

*Análisis del Cambio en la Tabla:* El estado cambió a `FINALIZADO` y el campo `fecha_fin` fue completado de forma 100% autónoma por el trigger con la marca de tiempo de milisegundos exacta.

**Paso 1.2.B.6: Consulta para Mostrar la Bitácora de Auditoría Forense:**

```sql
SELECT id_auditoria, tabla_afectada, operacion, 
       datos_anteriores->>'estado' AS estado_anterior, 
       datos_nuevos->>'estado' AS estado_nuevo, fecha_hora 
FROM auditoria_automotriz 
WHERE tabla_afectada = 'vehiculos' 
ORDER BY id_auditoria DESC LIMIT 1;
```

*Salida en consola (Auditoría Forense con Diff de Estados):*

```
id_auditoria | tabla_afectada | operacion | estado_anterior | estado_nuevo |         fecha_hora         
--------------+----------------+-----------+-----------------+--------------+----------------------------
           15 | vehiculos      | UPDATE    | EN_PROCESO      | FINALIZADO   | 2026-11-17 23:35:38.487494
(1 row)
```

---

### Showcase 1.3: Trigger BEFORE DELETE en Vehículos (`trg_vehiculos_before_delete`)

#### 1\. Narrativa para la Sustentación

> *"Por estrictas regulaciones internacionales de la industria automotriz y estándares de trazabilidad fiscal y seguridad vial, ningún vehículo que haya ingresado a ensamblaje o haya sido terminado puede ser borrado físicamente de la base de datos. En este showcase demostramos primero cómo el trigger `BEFORE DELETE` rechaza de forma tajante el borrado de una unidad producida (ID 1). Posteriormente, mostramos el borrado legal de una orden de producción que fue cancelada en fase de planificación antes de iniciar ensamble, evidenciando cómo el trigger respalda automáticamente el chasis en la bitácora forense antes de su eliminación física."*

#### 2\. Escenario A: Intento de Borrado de Vehículo Finalizado (Bloqueo Regulatorio)

**Paso 1.3.A.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):** Verificamos el estado del vehículo 1 antes del intento de borrado.

```sql
SELECT id_vehiculo, vin, modelo, estado, costo_acumulado FROM vehiculos WHERE id_vehiculo = 1;
```

*Salida en consola (Estado Previo del Vehículo):*

```
id_vehiculo |        vin        |       modelo       |   estado   | costo_acumulado 
-------------+-------------------+--------------------+------------+-----------------
           1 | 1HGCR2F83HA001001 | SUV Everest Hybrid | FINALIZADO |        14500.00
(1 row)
```

**Paso 1.3.A.2: Explicación de la Sentencia a Ejecutar:** Se intenta ejecutar `DELETE FROM vehiculos WHERE id_vehiculo = 1;`. Esta sentencia simula un error de operación o un intento de destrucción de registros de producción.

**Paso 1.3.A.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_vehiculos_before_delete` se dispara `BEFORE DELETE FOR EACH ROW`:

1. Evalúa el estado del registro a eliminar (`OLD.estado`).  
2. Detecta la condición crítica: `IF OLD.estado IN ('EN_PROCESO', 'FINALIZADO', 'APROBADO_CALIDAD') THEN`.  
3. Emite inmediatamente un `RAISE EXCEPTION` que aborta el comando `DELETE` e impide que el puntero del registro sea eliminado del archivo físico de la tabla.

**Paso 1.3.A.4: Sentencia de Borrado a Ejecutar (Copiar y Pegar):**

```sql
DELETE FROM vehiculos WHERE id_vehiculo = 1;
```

*Excepción Emitida por PostgreSQL (Bloqueo de Eliminación):*

```
ERROR:  Restricción de Integridad Industrial: Prohibido eliminar el vehículo VIN 1HGCR2F83HA001001 en estado FINALIZADO por trazabilidad regulatoria.
CONTEXT:  PL/pgSQL function fn_trg_vehiculo_before_delete() line 4 at RAISE
```

**Paso 1.3.A.5: Consulta para Mostrar la Tabla Después del Intento Fallido:** Repetimos exactamente la misma consulta para comprobar que el vehículo 1 continúa intacto en la tabla.

```sql
SELECT id_vehiculo, vin, modelo, estado, costo_acumulado FROM vehiculos WHERE id_vehiculo = 1;
```

*Salida en consola (Persistencia y Blindaje de Datos):*

```
id_vehiculo |        vin        |       modelo       |   estado   | costo_acumulado 
-------------+-------------------+--------------------+------------+-----------------
           1 | 1HGCR2F83HA001001 | SUV Everest Hybrid | FINALIZADO |        14500.00
(1 row)
```

*Diagnóstico:* Cero pérdidas de datos. El vehículo finalizado permanece protegido.

#### 3\. Escenario B: Borrado Permitido de Borrador Preliminar (`PLANIFICADO`)

**Paso 1.3.B.1: Inserción y Consulta del Estado Previo de la Tabla (Antes del Cambio):** Para simular un escenario real, creamos un registro borrador de un prototipo que fue cancelado antes de ingresar a la línea. Consultamos la tabla `vehiculos` para ver la fila antes de su eliminación:

```sql
SELECT id_vehiculo, vin, modelo, estado, costo_acumulado FROM vehiculos WHERE vin = '9BW111DEMO9999999';
```

*Salida en consola (Registro Borrador Previo al Borrado):*

```
id_vehiculo |        vin        |       modelo        |   estado    | costo_acumulado 
-------------+-------------------+---------------------+-------------+-----------------
           5 | 9BW111DEMO9999999 | Prototipo Cancelado | PLANIFICADO |            0.00
(1 row)
```

**Paso 1.3.B.2: Explicación de la Sentencia a Ejecutar:** Se ejecuta `DELETE FROM vehiculos WHERE vin = '9BW111DEMO9999999';`. Dado que el vehículo está en estado `PLANIFICADO` y no posee componentes instalados, es admisible su depuración.

**Paso 1.3.B.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_vehiculos_before_delete` intercepta la eliminación:

1. Comprueba que `OLD.estado = 'PLANIFICADO'`, superando las restricciones de integridad industrial.  
2. Antes de permitir que el registro sea destruido, ejecuta: `INSERT INTO auditoria_automotriz (tabla_afectada, operacion, id_registro_afectado, datos_anteriores) VALUES ('vehiculos', 'DELETE', OLD.id_vehiculo, to_jsonb(OLD));` guardando una copia forense completa de la fila eliminada.  
3. Ejecuta `RETURN OLD`, autorizando a PostgreSQL a liberar el registro de la tabla.

**Paso 1.3.B.4: Sentencia de Borrado a Ejecutar (Copiar y Pegar):**

```sql
DELETE FROM vehiculos WHERE vin = '9BW111DEMO9999999';
```

*Resultado emitido por PostgreSQL:*

```
DELETE 1
```

**Paso 1.3.B.5: Consulta para Mostrar la Tabla Después del Cambio:** Ejecutamos nuevamente la consulta sobre el VIN borrado para constatar su remoción:

```sql
SELECT id_vehiculo, vin, modelo, estado, costo_acumulado FROM vehiculos WHERE vin = '9BW111DEMO9999999';
```

*Salida en consola (Confirmación de Borrado Físico):*

```
id_vehiculo | vin | modelo | estado | costo_acumulado 
-------------+-----+--------+--------+-----------------
(0 rows)
```

**Paso 1.3.B.6: Consulta para Mostrar la Bitácora de Auditoría Forense:**

```sql
SELECT id_auditoria, tabla_afectada, operacion, 
       datos_anteriores->>'vin' AS vin_eliminado, 
       datos_anteriores->>'modelo' AS modelo_eliminado, fecha_hora 
FROM auditoria_automotriz 
WHERE operacion = 'DELETE' 
ORDER BY id_auditoria DESC LIMIT 1;
```

*Salida en consola (Copia Forense Guardada en JSONB):*

```
id_auditoria | tabla_afectada | operacion |   vin_eliminado   |  modelo_eliminado   |         fecha_hora         
--------------+----------------+-----------+-------------------+---------------------+----------------------------
           16 | vehiculos      | DELETE    | 9BW111DEMO9999999 | Prototipo Cancelado | 2026-11-17 23:35:38.901955
(1 row)
```

*Diagnóstico:* Aunque el registro fue eliminado de la tabla operativa, la bitácora contiene la copia inmutable de los datos eliminados.

---

## 4\. Guión Showcase \- Caso 2: Mantenimiento de Maquinaria Pesada (`db_maquinaria`)

### Contexto del Negocio y Escenario

En operaciones mineras y de construcción a cielo abierto, las maquinarias pesadas (cargadores frontales, excavadoras hidráulicas) incorporan sensores IoT de vibración, temperatura y lubricación. Una falla súbita detiene faenas con costos multimillonarios. La base de datos relacional debe interceptar lecturas anómalas en tiempo real para poner los equipos en alerta y generar de inmediato órdenes de trabajo correctivas/predictivas. Asimismo, debe gobernar el cierre del mantenimiento y blindar el historial contra borrados accidentales bajo la norma internacional ISO 55000 de Gestión de Activos Físicos.

```
erDiagram
    maquinarias ||--o{ sensores_iot : "monitoreada_por"
    sensores_iot ||--o{ lecturas_telemetria : "transmite"
    maquinarias ||--o{ ordenes_trabajo : "recibe"
    ordenes_trabajo ||--o{ repuestos_orden : "consume"
    maquinarias {
        int id_maquinaria PK
        varchar codigo_equipo UK
        varchar tipo_equipo
        varchar estado_operativo
        numeric horas_totales_operacion
        timestamp fecha_ultimo_mantenimiento
    }
    sensores_iot {
        int id_sensor PK
        int id_maquinaria FK
        varchar tipo_sensor
        numeric umbral_alerta_critica
    }
    ordenes_trabajo {
        int id_orden PK
        int id_maquinaria FK
        varchar estado_orden
        varchar prioridad
        timestamp fecha_cierre
    }
```

---

### Showcase 2.1: Trigger AFTER INSERT en Lecturas Telemetría (`trg_lecturas_telemetria_after_insert`)

#### 1\. Narrativa para la Sustentación

> *"En este escenario, simulamos el arribo de un paquete telemático transmitido por el sensor IoT de partículas de aceite (ID 4\) instalado en el cargador frontal VOL-L250H (ID 3). La lectura registra 485.50 ppm de partículas metálicas, rebasando el límite crítico de seguridad fijado en 350.00 ppm. Demostraremos cómo el trigger analiza la lectura, la cataloga como anomalía, conmuta automáticamente la maquinaria al estado `ALERTA_PREDICTIVA`, autogenera una Orden de Trabajo con prioridad `CRITICA` y audita el evento, todo en una única transacción atómica."*

#### 2\. Paso 1: Consulta del Estado Previo de las Tablas (Antes del Cambio)

Inspeccionamos el cargador frontal (ID 3), la configuración de su sensor IoT (ID 4\) y comprobamos que no exista ninguna orden pendiente.

**Sentencia para ver el estado previo de la maquinaria:**

```sql
SELECT id_maquinaria, codigo_equipo, tipo_equipo, estado_operativo, horas_totales_operacion FROM maquinarias WHERE id_maquinaria = 3;
```

*Salida en consola (Estado Previo de la Maquinaria):*

```
id_maquinaria | codigo_equipo |   tipo_equipo    | estado_operativo | horas_totales_operacion 
---------------+---------------+------------------+------------------+-------------------------
             3 | VOL-L250H     | CARGADOR_FRONTAL | OPERATIVO        |                 3120.25
(1 row)
```

**Sentencia para ver la parametrización del sensor IoT:**

```sql
SELECT id_sensor, id_maquinaria, tipo_sensor, umbral_alerta_critica FROM sensores_iot WHERE id_sensor = 4;
```

*Salida en consola (Parámetros del Sensor):*

```
id_sensor | id_maquinaria |         tipo_sensor         | umbral_alerta_critica 
-----------+---------------+-----------------------------+-----------------------
         4 |             3 | NIVEL_PARTICULAS_ACEITE_PPM |                350.00
(1 row)
```

**Sentencia para comprobar órdenes previas de la maquinaria 3:**

```sql
SELECT id_orden, id_maquinaria, tipo_mantenimiento, prioridad, estado_orden, diagnostico_resolucion FROM ordenes_trabajo WHERE id_maquinaria = 3;
```

*Salida en consola (Órdenes Previas de la Maquinaria 3):*

```
id_orden | id_maquinaria | tipo_mantenimiento | prioridad | estado_orden | diagnostico_resolucion 
----------+---------------+--------------------+-----------+--------------+------------------------
(0 rows)
```

*Diagnóstico del Estado Previo:* La máquina está en estado `OPERATIVO`, el umbral de alerta crítica del sensor es de **350.00 ppm** y actualmente no existe ninguna orden de trabajo asociada a este equipo.

#### 3\. Paso 2: Explicación de la Sentencia a Ejecutar

Se va a ejecutar un `INSERT` en la tabla `lecturas_telemetria` con los siguientes datos:

- `id_sensor = 4`: Sensor de nivel de partículas en aceite del cargador frontal.  
- `valor_registrado = 485.50`: Valor crítico detectado (ppm). Nótese que la sentencia no especifica el campo `es_anomalia`.

#### 4\. Paso 3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia

El trigger `trg_lecturas_telemetria_after_insert` (`AFTER INSERT ON lecturas_telemetria FOR EACH ROW EXECUTE FUNCTION fn_trg_lectura_telemetria_after_insert()`):

1. **Consulta del umbral:** Cruza `NEW.id_sensor` contra `sensores_iot` obteniendo el `umbral_alerta_critica` (350.00 ppm) y el identificador de la máquina (`id_maquinaria = 3`).  
2. **Detección de anomalía IoT:** Compara `NEW.valor_registrado > v_umbral` (485.50 \> 350.00). Al ser verdadero:  
   - Actualiza la lectura recién insertada marcando `es_anomalia = TRUE`.  
   - Conmuta la máquina en `maquinarias` pasando su `estado_operativo` a `'ALERTA_PREDICTIVA'`.  
   - Autogenera un registro en `ordenes_trabajo` con `tipo_mantenimiento = 'PREDICTIVO'`, `prioridad = 'CRITICA'`, `estado_orden = 'ABIERTA'` y redacta un diagnóstico automático alertando sobre la variable y el valor detectado.  
3. **Auditoría:** Serializa la lectura en JSONB en `bitacora_auditoria_maquinaria`.

#### 5\. Paso 4: Ejecución de la Sentencia de Acción (Copiar y Pegar)

```sql
INSERT INTO lecturas_telemetria (id_sensor, valor_registrado) VALUES (4, 485.50);
```

*Resultado emitido por PostgreSQL:*

```
INSERT 0 1
```

#### 6\. Paso 5: Consulta para Mostrar la Tabla Después del Cambio (`lecturas_telemetria`)

Consultamos la tabla `lecturas_telemetria` para confirmar la bandera de anomalía asignada:

```sql
SELECT id_lectura, id_sensor, valor_registrado, es_anomalia, fecha_hora FROM lecturas_telemetria ORDER BY id_lectura DESC LIMIT 1;
```

*Salida en consola (Lectura Marcada como Anomalía por el Trigger):*

```
id_lectura | id_sensor | valor_registrado | es_anomalia |         fecha_hora         
------------+-----------+------------------+-------------+----------------------------
          6 |         4 |           485.50 | t           | 2026-11-17 23:36:33.577342
(1 row)
```

*Análisis del Cambio en la Tabla Directa:* El trigger marcó automáticamente la columna `es_anomalia = t` (True).

#### 7\. Paso 6: Consultas para Mostrar Tablas Secundarias Afectadas y Auditoría Forense

**Sentencia para verificar el estado de alerta en la maquinaria (Misma sentencia del Paso 1):**

```sql
SELECT id_maquinaria, codigo_equipo, tipo_equipo, estado_operativo, horas_totales_operacion FROM maquinarias WHERE id_maquinaria = 3;
```

*Salida en consola (Maquinaria en Estado de Alerta Predictiva):*

```
id_maquinaria | codigo_equipo |   tipo_equipo    | estado_operativo  | horas_totales_operacion 
---------------+---------------+------------------+-------------------+-------------------------
             3 | VOL-L250H     | CARGADOR_FRONTAL | ALERTA_PREDICTIVA |                 3120.25
(1 row)
```

*Efecto Verificado en Maquinaria:* El campo `estado_operativo` cambió automáticamente de `OPERATIVO` a `ALERTA_PREDICTIVA`.

**Sentencia para verificar la Orden de Trabajo Crítica autogenerada:**

```sql
SELECT id_orden, id_maquinaria, tipo_mantenimiento, prioridad, estado_orden, diagnostico_resolucion FROM ordenes_trabajo WHERE id_maquinaria = 3 ORDER BY id_orden DESC LIMIT 1;
```

*Salida en consola (Orden Crítica Autocreada por el Motor de Base de Datos):*

```
id_orden | id_maquinaria | tipo_mantenimiento | prioridad | estado_orden |                                   diagnostico_resolucion                                   
----------+---------------+--------------------+-----------+--------------+--------------------------------------------------------------------------------------------
        3 |             3 | PREDICTIVO         | CRITICA   | ABIERTA      | Alerta IoT automática: NIVEL_PARTICULAS_ACEITE_PPM registró 485.50 superando umbral 350.00
(1 row)
```

*Efecto Verificado en Órdenes:* Se creó la orden con prioridad `CRITICA` y diagnóstico automático sin intervención humana.

**Sentencia para verificar la bitácora de auditoría:**

```sql
SELECT id_bitacora, tabla_origen, tipo_evento, momento FROM bitacora_auditoria_maquinaria ORDER BY id_bitacora DESC LIMIT 1;
```

*Salida en consola (Bitácora de Auditoría Maquinaria):*

```
id_bitacora |    tabla_origen     | tipo_evento |          momento           
-------------+---------------------+-------------+----------------------------
           2 | lecturas_telemetria | INSERT      | 2026-11-17 23:36:33.577342
(1 row)
```

---

### Showcase 2.2: Trigger BEFORE UPDATE en Órdenes de Trabajo (`trg_ordenes_trabajo_before_update`)

#### 1\. Narrativa para la Sustentación

> *"Una vez que la cuadrilla de mecánicos e ingenieros resuelve la anomalía en campo reemplazando el filtro y renovando el aceite hidráulico, el jefe de taller procede a cerrar la Orden de Trabajo pasando su estado a `FINALIZADA`. En este showcase demostramos cómo el trigger `BEFORE UPDATE` captura el cierre, estampa automáticamente el timestamp de `fecha_cierre`, restablece la maquinaria al estado `OPERATIVO` y renueva su `fecha_ultimo_mantenimiento`."*

#### 2\. Paso 1: Consulta del Estado Previo de la Tabla (Antes del Cambio)

Consultamos la orden abierta generada en el paso anterior y el estado actual de la máquina 3\.

**Sentencia para consultar la orden de trabajo antes de ser cerrada:**

```sql
SELECT id_orden, id_maquinaria, estado_orden, fecha_cierre, tecnico_asignado FROM ordenes_trabajo WHERE id_maquinaria = 3 AND estado_orden = 'ABIERTA' ORDER BY id_orden DESC LIMIT 1;
```

*Salida en consola (Orden Abierta Previa al Cierre):*

```
id_orden | id_maquinaria | estado_orden | fecha_cierre | tecnico_asignado 
----------+---------------+--------------+--------------+------------------
        3 |             3 | ABIERTA      |              | 
(1 row)
```

**Sentencia para consultar la máquina antes del cierre de la orden:**

```sql
SELECT id_maquinaria, codigo_equipo, estado_operativo, fecha_ultimo_mantenimiento FROM maquinarias WHERE id_maquinaria = 3;
```

*Salida en consola (Maquinaria Antes del Cierre):*

```
id_maquinaria | codigo_equipo | estado_operativo  | fecha_ultimo_mantenimiento 
---------------+---------------+-------------------+----------------------------
             3 | VOL-L250H     | ALERTA_PREDICTIVA | 2026-11-01 10:00:00
(1 row)
```

*Diagnóstico del Estado Previo:* La orden tiene estado `ABIERTA`, `fecha_cierre` es nulo y la maquinaria continúa en `ALERTA_PREDICTIVA`.

#### 3\. Paso 2: Explicación de la Sentencia a Ejecutar

El jefe de taller ejecuta la actualización de cierre:

```sql
UPDATE ordenes_trabajo 
SET estado_orden = 'FINALIZADA',
    tecnico_asignado = 'Ing. Sergio Valenzuela',
    diagnostico_resolucion = 'Sustitución de filtro coalescente y cambio de fluido sintético ISO-VG-46. Partículas normalizadas en 120 ppm.'
WHERE id_maquinaria = 3 AND estado_orden = 'ABIERTA';
```

Nótese que la sentencia no incluye el campo `fecha_cierre` ni modifica directamente la tabla `maquinarias`.

#### 4\. Paso 3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia

El trigger `trg_ordenes_trabajo_before_update` (`BEFORE UPDATE ON ordenes_trabajo FOR EACH ROW EXECUTE FUNCTION fn_trg_orden_trabajo_before_update()`):

1. Evalúa la condición de cierre: `IF NEW.estado_orden = 'FINALIZADA' AND OLD.estado_orden != 'FINALIZADA' THEN`.  
2. Asigna en memoria el timestamp de culminación: `NEW.fecha_cierre := CURRENT_TIMESTAMP;`.  
3. Ejecuta un `UPDATE` colateral sobre la tabla de activos: `UPDATE maquinarias SET estado_operativo = 'OPERATIVO', fecha_ultimo_mantenimiento = CURRENT_TIMESTAMP WHERE id_maquinaria = NEW.id_maquinaria;`.  
4. Inserta un registro en `bitacora_auditoria_maquinaria` con el diff transaccional.

#### 5\. Paso 4: Ejecución de la Sentencia de Acción (Copiar y Pegar)

```sql
UPDATE ordenes_trabajo 
SET estado_orden = 'FINALIZADA',
    tecnico_asignado = 'Ing. Sergio Valenzuela',
    diagnostico_resolucion = 'Sustitución de filtro coalescente y cambio de fluido sintético ISO-VG-46. Partículas normalizadas en 120 ppm.'
WHERE id_maquinaria = 3 AND estado_orden = 'ABIERTA';
```

*Resultado emitido por PostgreSQL:*

```
UPDATE 1
```

#### 6\. Paso 5: Consulta para Mostrar la Tabla Después del Cambio (`ordenes_trabajo`)

Consultamos nuevamente la orden de trabajo para corroborar la asignación de la fecha de cierre:

```sql
SELECT id_orden, id_maquinaria, estado_orden, fecha_cierre, tecnico_asignado FROM ordenes_trabajo WHERE id_maquinaria = 3 ORDER BY id_orden DESC LIMIT 1;
```

*Salida en consola (Orden Cerrada con Timestamp Asignado por el Trigger):*

```
id_orden | id_maquinaria | estado_orden |        fecha_cierre        |    tecnico_asignado    
----------+---------------+--------------+----------------------------+------------------------
        3 |             3 | FINALIZADA   | 2026-11-17 23:36:33.940096 | Ing. Sergio Valenzuela
(1 row)
```

*Análisis del Cambio en la Tabla Directa:* El estado pasó a `FINALIZADA` y la `fecha_cierre` fue sellada con milisegundos.

#### 7\. Paso 6: Consultas para Mostrar Tablas Secundarias Afectadas y Auditoría Forense

**Sentencia para verificar el retorno de la maquinaria a estado OPERATIVO (Misma sentencia del Paso 1):**

```sql
SELECT id_maquinaria, codigo_equipo, estado_operativo, fecha_ultimo_mantenimiento FROM maquinarias WHERE id_maquinaria = 3;
```

*Salida en consola (Maquinaria Restaurada a OPERATIVO):*

```
id_maquinaria | codigo_equipo | estado_operativo | fecha_ultimo_mantenimiento 
---------------+---------------+------------------+----------------------------
             3 | VOL-L250H     | OPERATIVO        | 2026-11-17 23:36:33.940096
(1 row)
```

*Efecto Verificado en Maquinaria:* `estado_operativo` volvió a `OPERATIVO` y `fecha_ultimo_mantenimiento` fue actualizada.

---

### Showcase 2.3: Trigger BEFORE DELETE en Órdenes de Trabajo (`trg_ordenes_trabajo_before_delete`)

#### 1\. Narrativa para la Sustentación

> *"Bajo los estándares de confiabilidad operacional y la norma ISO 55000, las órdenes de mantenimiento activas o históricas constituyen evidencia legal y contable de la preservación de activos, por lo que su eliminación está prohibida por código en la base de datos. En este showcase demostramos primero el rechazo contundente al intentar borrar una orden histórica (ID 1). Posteriormente, mostramos el borrado admisible de una orden preliminar que fue cancelada por reprogramación, evidenciando el snapshot guardado en la bitácora."*

#### 2\. Escenario A: Intento de Borrado de Orden Activa/Histórica (Bloqueo ISO 55000\)

**Paso 2.3.A.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):**

```sql
SELECT id_orden, id_maquinaria, tipo_mantenimiento, estado_orden, costo_repuestos FROM ordenes_trabajo WHERE id_orden = 1;
```

*Salida en consola (Orden Histórica Previa al Intento de Borrado):*

```
id_orden | id_maquinaria | tipo_mantenimiento | estado_orden | costo_repuestos 
----------+---------------+--------------------+--------------+-----------------
        1 |             2 | PREVENTIVO         | EN_EJECUCION |         1420.00
(1 row)
```

**Paso 2.3.A.2: Explicación de la Sentencia a Ejecutar:** Se intenta ejecutar `DELETE FROM ordenes_trabajo WHERE id_orden = 1;` sobre una orden en estado `EN_EJECUCION`.

**Paso 2.3.A.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_ordenes_trabajo_before_delete` se dispara `BEFORE DELETE FOR EACH ROW`:

1. Evalúa el estado: `IF OLD.estado_orden != 'CANCELADA' THEN`.  
2. Dispara un `RAISE EXCEPTION` invocando la norma ISO-55000 y cancela el comando inmediatamente.

**Paso 2.3.A.4: Sentencia de Borrado a Ejecutar (Copiar y Pegar):**

```sql
DELETE FROM ordenes_trabajo WHERE id_orden = 1;
```

*Excepción Emitida por PostgreSQL (Bloqueo ISO 55000):*

```
ERROR:  Norma ISO-55000: No se permite eliminar la orden ID 1 con estado EN_EJECUCION por integridad del historial de mantenimiento.
CONTEXT:  PL/pgSQL function fn_trg_orden_trabajo_before_delete() line 4 at RAISE
```

**Paso 2.3.A.5: Consulta para Mostrar la Tabla Después del Intento Fallido:**

```sql
SELECT id_orden, id_maquinaria, tipo_mantenimiento, estado_orden, costo_repuestos FROM ordenes_trabajo WHERE id_orden = 1;
```

*Salida en consola (Orden Protegida e Intacta):*

```
id_orden | id_maquinaria | tipo_mantenimiento | estado_orden | costo_repuestos 
----------+---------------+--------------------+--------------+-----------------
        1 |             2 | PREVENTIVO         | EN_EJECUCION |         1420.00
(1 row)
```

*Diagnóstico:* La orden permanece protegida y no se perdió historial.

#### 3\. Escenario B: Borrado Permitido sobre Orden Cancelada

**Paso 2.3.B.1: Inserción y Consulta del Estado Previo de la Tabla (Antes del Cambio):**

```sql
SELECT id_orden, id_maquinaria, estado_orden, diagnostico_resolucion FROM ordenes_trabajo WHERE diagnostico_resolucion LIKE '%calibracion cancelada%';
```

*Salida en consola (Orden Cancelada Lista para Depuración):*

```
id_orden | id_maquinaria | estado_orden |              diagnostico_resolucion               
----------+---------------+--------------+---------------------------------------------------
        4 |             1 | CANCELADA    | Orden de calibracion cancelada por reprogramacion
(1 row)
```

**Paso 2.3.B.2: Explicación de la Sentencia a Ejecutar:** Se ejecuta `DELETE FROM ordenes_trabajo WHERE diagnostico_resolucion LIKE '%calibracion cancelada%';`.

**Paso 2.3.B.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** Al confirmar que `OLD.estado_orden = 'CANCELADA'`, el trigger permite el borrado pero guarda un respaldo en `bitacora_auditoria_maquinaria` con `to_jsonb(OLD)`.

**Paso 2.3.B.4: Sentencia de Borrado a Ejecutar (Copiar y Pegar):**

```sql
DELETE FROM ordenes_trabajo WHERE diagnostico_resolucion LIKE '%calibracion cancelada%';
```

*Resultado emitido por PostgreSQL:*

```
DELETE 1
```

**Paso 2.3.B.5: Consulta para Mostrar la Tabla Después del Cambio:**

```sql
SELECT id_orden, id_maquinaria, estado_orden, diagnostico_resolucion FROM ordenes_trabajo WHERE diagnostico_resolucion LIKE '%calibracion cancelada%';
```

*Salida en consola (Confirmación de Borrado):*

```
id_orden | id_maquinaria | estado_orden | diagnostico_resolucion 
----------+---------------+--------------+------------------------
(0 rows)
```

**Paso 2.3.B.6: Consulta para Mostrar la Bitácora de Auditoría Forense:**

```sql
SELECT id_bitacora, tabla_origen, tipo_evento, datos_previos->>'estado_orden' AS estado_al_borrar, momento FROM bitacora_auditoria_maquinaria WHERE tipo_evento = 'DELETE' ORDER BY id_bitacora DESC LIMIT 1;
```

*Salida en consola (Snapshot Forense en Bitácora):*

```
id_bitacora |  tabla_origen   | tipo_evento | estado_al_borrar |          momento           
-------------+-----------------+-------------+------------------+----------------------------
           4 | ordenes_trabajo | DELETE      | CANCELADA        | 2026-11-17 23:36:34.350137
(1 row)
```

---

## 5\. Guión Showcase \- Caso 3: Flota de Carga Multimodal (`db_carga_multimodal`)

### Contexto del Negocio y Escenario

Una empresa logística de comercio internacional coordina envíos contenerizados a través de combinaciones terrestres, marítimas y ferroviarias. La base de datos debe impedir la sobrecarga física de vehículos por normas viales del Ministerio de Transporte, actualizar en tiempo real el tonelaje ocupado de camiones y trenes, sincronizar las transiciones de los envíos de `REGISTRADO` a `EN_TRANSITO` y `ENTREGADO`, registrar eventos GPS satelitales automáticos y blindar las declaraciones aduaneras DIAN contra la eliminación no autorizada de registros comerciales.

```
erDiagram
    envios_carga ||--o{ tramos_multimodales : "se_divide_en"
    vehiculos_transporte ||--o{ tramos_multimodales : "opera"
    envios_carga ||--o{ eventos_rastreo : "genera_trazabilidad"
    envios_carga {
        int id_envio PK
        varchar codigo_tracking UK
        varchar estado_envio
        numeric peso_total_kg
        numeric valor_declarado_usd
        timestamp fecha_entrega
    }
    vehiculos_transporte {
        int id_vehiculo PK
        varchar matricula_identificador UK
        varchar modo_transporte
        numeric capacidad_peso_kg
        numeric carga_actual_kg
        varchar estado_operativo
    }
    tramos_multimodales {
        int id_tramo PK
        int id_envio FK
        int id_vehiculo FK
        varchar modo_tramo
        varchar estado_tramo
        timestamp fecha_fin_real
    }
```

---

### Showcase 3.1: Trigger AFTER INSERT en Tramos Multimodales (`trg_tramos_multimodales_after_insert`)

#### 1\. Narrativa para la Sustentación

> *"En este escenario, probamos primero el control de sobrepeso vial: un despachador intenta asignar una carga minera de 40,000 kg a un tractocamión Kenworth (ID 3\) que solo tiene 13,500 kg de capacidad libre. El trigger calcula el exceso de tonelaje y aborta la transacción con una excepción explicativa. Luego, demostramos la asignación legítima de una carga farmacéutica de 12,000 kg a un tren de carga (ID 2), observando cómo el trigger valida la capacidad, suma el peso al convoy ferroviario, promueve el vehículo a `CARGANDO`, cambia el envío a `EN_TRANSITO` y genera la auditoría correspondiente."*

#### 2\. Escenario A: Intento de Sobrecarga en Vehículo Terrestre (Bloqueo de Seguridad Vial)

**Paso 3.1.A.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):** Registramos primero el envío sobredimensionado y consultamos el estado del tractocamión ID 3\.

```sql
SELECT id_vehiculo, matricula_identificador, modo_transporte, capacidad_peso_kg, carga_actual_kg, estado_operativo FROM vehiculos_transporte WHERE id_vehiculo = 3;
```

*Salida en consola (Estado Previo del Camión):*

```
id_vehiculo | matricula_identificador | modo_transporte | capacidad_peso_kg | carga_actual_kg | estado_operativo 
-------------+-------------------------+-----------------+-------------------+-----------------+------------------
           3 | TRK-KENWORTH-99         | TERRESTRE       |          32000.00 |        18500.00 | CARGANDO
(1 row)
```

*Diagnóstico del Estado Previo:* El camión tiene una capacidad máxima de 32,000 kg y ya transporta 18,500 kg (Espacio disponible: 13,500 kg).

**Paso 3.1.A.2: Explicación de la Sentencia a Ejecutar:** Se intenta registrar un tramo terrestre asignando el envío `TRK-OVERLOAD-TEST` (40,000 kg) a dicho camión:

```sql
INSERT INTO tramos_multimodales (id_envio, id_vehiculo, secuencia_tramo, puerto_terminal_origen, puerto_terminal_destino, modo_tramo, estado_tramo) VALUES ((SELECT id_envio FROM envios_carga WHERE codigo_tracking = 'TRK-OVERLOAD-TEST'), 3, 1, 'Bodega Cali', 'Puerto Buenaventura', 'TERRESTRE', 'PROGRAMADO');
```

**Paso 3.1.A.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_tramos_multimodales_after_insert` ejecuta `fn_trg_tramo_multimodal_after_insert()`:

1. Obtiene el peso del envío a través de `SELECT peso_total_kg FROM envios_carga WHERE id_envio = NEW.id_envio` (40,000 kg).  
2. Consulta el estado del vehículo receptor en `vehiculos_transporte`.  
3. Evalúa la condición de seguridad: `IF (v_carga_actual + v_peso_envio) > v_capacidad_maxima THEN` (18,500 \+ 40,000 \= 58,500 \> 32,000 kg).  
4. Lanza un `RAISE EXCEPTION` detallando la sobrecarga, bloqueando el despacho.

**Paso 3.1.A.4: Sentencia de Inserción a Ejecutar y Error Emitido (Copiar y Pegar):**

```sql
INSERT INTO tramos_multimodales (id_envio, id_vehiculo, secuencia_tramo, puerto_terminal_origen, puerto_terminal_destino, modo_tramo, estado_tramo) VALUES ((SELECT id_envio FROM envios_carga WHERE codigo_tracking = 'TRK-OVERLOAD-TEST'), 3, 1, 'Bodega Cali', 'Puerto Buenaventura', 'TERRESTRE', 'PROGRAMADO');
```

*Excepción Emitida por PostgreSQL (Bloqueo de Sobrecarga):*

```
ERROR:  Capacidad excedida: El vehículo ID 3 no soporta 40000.00 kg adicionales (Capacidad: 32000.00, Actual: 18500.00).
CONTEXT:  PL/pgSQL function fn_trg_tramo_multimodal_after_insert() line 19 at RAISE
```

**Paso 3.1.A.5: Consulta para Mostrar la Tabla Después del Intento Fallido:**

```sql
SELECT id_vehiculo, matricula_identificador, modo_transporte, capacidad_peso_kg, carga_actual_kg, estado_operativo FROM vehiculos_transporte WHERE id_vehiculo = 3;
```

*Salida en consola (Camión Preservado sin Sobrecarga):*

```
id_vehiculo | matricula_identificador | modo_transporte | capacidad_peso_kg | carga_actual_kg | estado_operativo 
-------------+-------------------------+-----------------+-------------------+-----------------+------------------
           3 | TRK-KENWORTH-99         | TERRESTRE       |          32000.00 |        18500.00 | CARGANDO
(1 row)
```

*Diagnóstico:* La carga actual se mantiene en 18,500 kg. No hubo sobrepeso en la flota.

#### 3\. Escenario B: Inserción Válida en Modo Ferroviario

**Paso 3.1.B.1: Inserción y Consulta del Estado Previo de las Tablas (Antes del Cambio):** Registramos un envío farmacéutico de 12,000 kg y consultamos el estado del tren de carga pacífico (ID 2). **Sentencia para ver el envío antes de asignar tramo:**

```sql
SELECT id_envio, codigo_tracking, peso_total_kg, estado_envio FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004';
```

*Salida en consola (Envío en Estado REGISTRADO):*

```
id_envio |  codigo_tracking   | peso_total_kg | estado_envio 
----------+--------------------+---------------+--------------
        5 | TRK-ANDES-2026-004 |      12000.00 | REGISTRADO
(1 row)
```

**Sentencia para ver el tren receptor antes de la asignación:**

```sql
SELECT id_vehiculo, matricula_identificador, modo_transporte, capacidad_peso_kg, carga_actual_kg, estado_operativo FROM vehiculos_transporte WHERE id_vehiculo = 2;
```

*Salida en consola (Tren de Carga Previo a la Asignación):*

```
id_vehiculo | matricula_identificador | modo_transporte | capacidad_peso_kg | carga_actual_kg | estado_operativo 
-------------+-------------------------+-----------------+-------------------+-----------------+------------------
           2 | TREN-CARGO-PAC          | FERROVIARIO     |         150000.00 |            0.00 | DISPONIBLE
(1 row)
```

*Diagnóstico:* El tren tiene capacidad de 1,200,000 kg, carga actual de 0 kg y el envío está en `REGISTRADO`.

**Paso 3.1.B.2: Explicación de la Sentencia a Ejecutar:** Se asigna el primer tramo del envío en modo ferroviario entre Buenaventura y Bogotá en el tren 2:

```sql
INSERT INTO tramos_multimodales (id_envio, id_vehiculo, secuencia_tramo, puerto_terminal_origen, puerto_terminal_destino, modo_tramo, estado_tramo) VALUES ((SELECT id_envio FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004'), 2, 1, 'Terminal Ferreo Buenaventura', 'Hub Bogota', 'FERROVIARIO', 'PROGRAMADO');
```

**Paso 3.1.B.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_tramos_multimodales_after_insert`:

1. Verifica que el peso (12,000 kg) no supera la capacidad del tren (1,200,000 kg).  
2. Ejecuta un `UPDATE` sobre `vehiculos_transporte`: suma 12,000 kg a `carga_actual_kg` y cambia el estado a `'CARGANDO'`.  
3. Ejecuta un `UPDATE` sobre `envios_carga`: promueve el estado del envío a `'EN_TRANSITO'`.  
4. Inserta un registro en `auditoria_carga_multimodal`.

**Paso 3.1.B.4: Sentencia de Inserción a Ejecutar (Copiar y Pegar):**

```sql
INSERT INTO tramos_multimodales (id_envio, id_vehiculo, secuencia_tramo, puerto_terminal_origen, puerto_terminal_destino, modo_tramo, estado_tramo) VALUES ((SELECT id_envio FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004'), 2, 1, 'Terminal Ferreo Buenaventura', 'Hub Bogota', 'FERROVIARIO', 'PROGRAMADO');
```

*Resultado emitido por PostgreSQL:*

```
INSERT 0 1
```

#### 4\. Paso 5: Consulta para Mostrar la Tabla Después del Cambio (`tramos_multimodales`)

```sql
SELECT id_tramo, id_envio, id_vehiculo, secuencia_tramo, modo_tramo, estado_tramo FROM tramos_multimodales WHERE id_envio = (SELECT id_envio FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004');
```

*Salida en consola (Tramo Registrado):*

```
id_tramo | id_envio | id_vehiculo | secuencia_tramo | modo_tramo  | estado_tramo 
----------+----------+-------------+-----------------+-------------+--------------
        6 |        5 |           2 |               1 | FERROVIARIO | PROGRAMADO
(1 row)
```

#### 5\. Paso 6: Consultas para Mostrar Tablas Secundarias Afectadas y Auditoría Forense

**Sentencia para verificar la actualización automática del envío (Misma sentencia del inicio):**

```sql
SELECT id_envio, codigo_tracking, peso_total_kg, estado_envio FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004';
```

*Salida en consola (Envío Promovido a EN\_TRANSITO por el Trigger):*

```
id_envio |  codigo_tracking   | peso_total_kg | estado_envio 
----------+--------------------+---------------+--------------
        5 | TRK-ANDES-2026-004 |      12000.00 | EN_TRANSITO
(1 row)
```

*Efecto Verificado en Envío:* El estado cambió automáticamente de `REGISTRADO` a `EN_TRANSITO`.

**Sentencia para verificar el tren receptor (Misma sentencia del inicio):**

```sql
SELECT id_vehiculo, matricula_identificador, modo_transporte, capacidad_peso_kg, carga_actual_kg, estado_operativo FROM vehiculos_transporte WHERE id_vehiculo = 2;
```

*Salida en consola (Tren con Carga Asignada):*

```
id_vehiculo | matricula_identificador | modo_transporte | capacidad_peso_kg | carga_actual_kg | estado_operativo 
-------------+-------------------------+-----------------+-------------------+-----------------+------------------
           2 | TREN-CARGO-PAC          | FERROVIARIO     |         150000.00 |        12000.00 | CARGANDO
(1 row)
```

*Efecto Verificado en Tren:* `carga_actual_kg` subió a **12000.00** y su estado cambió a `CARGANDO`.

**Sentencia para verificar la auditoría transaccional:**

```sql
SELECT id_auditoria, entidad, accion, estado_nuevo->>'modo_tramo' AS modo, fecha FROM auditoria_carga_multimodal WHERE accion = 'INSERT' ORDER BY id_auditoria DESC LIMIT 1;
```

*Salida en consola (Auditoría Forense Carga):*

```
id_auditoria |       entidad       | accion |    modo     |           fecha            
--------------+---------------------+--------+-------------+----------------------------
            5 | tramos_multimodales | INSERT | FERROVIARIO | 2026-11-17 23:37:32.849818
(1 row)
```

---

### Showcase 3.2: Trigger AFTER UPDATE en Tramos Multimodales (`trg_tramos_multimodales_after_update`)

#### 1\. Narrativa para la Sustentación

> *"Cuando el tren arriba al Hub de Bogotá y se descarga la mercancía, el despachador marca el tramo ferroviario como `COMPLETADO`. En este showcase demostramos cómo el trigger `AFTER UPDATE` libera automáticamente el tonelaje del tren volviendo su carga a 0.00 kg y colocándolo en `DISPONIBLE`; comprueba si es el tramo final del trayecto para pasar el envío a `ENTREGADO` estampando su `fecha_entrega`, y autogenera una entrada en la tabla satelital `eventos_rastreo` con la ubicación GPS final."*

#### 2\. Paso 1: Consulta del Estado Previo de las Tablas (Antes del Cambio)

**Sentencia para ver el tramo antes de completarse:**

```sql
SELECT id_tramo, id_envio, secuencia_tramo, estado_tramo, fecha_fin_real FROM tramos_multimodales WHERE id_envio = (SELECT id_envio FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004');
```

*Salida en consola (Tramo en Estado PROGRAMADO):*

```
id_tramo | id_envio | secuencia_tramo | estado_tramo | fecha_fin_real 
----------+----------+-----------------+--------------+----------------
        6 |        5 |               1 | PROGRAMADO   | 
(1 row)
```

**Sentencia para ver el tren y el envío antes de la entrega:**

```sql
SELECT id_vehiculo, matricula_identificador, modo_transporte, capacidad_peso_kg, carga_actual_kg, estado_operativo FROM vehiculos_transporte WHERE id_vehiculo = 2;
SELECT id_envio, codigo_tracking, peso_total_kg, estado_envio FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004';
```

*Salida en consola (Tren Ocupado y Envío en Tránsito):*

```
id_vehiculo | matricula_identificador | modo_transporte | capacidad_peso_kg | carga_actual_kg | estado_operativo 
-------------+-------------------------+-----------------+-------------------+-----------------+------------------
           2 | TREN-CARGO-PAC          | FERROVIARIO     |         150000.00 |        12000.00 | CARGANDO
(1 row)
id_envio |  codigo_tracking   | peso_total_kg | estado_envio 
----------+--------------------+---------------+--------------
        5 | TRK-ANDES-2026-004 |      12000.00 | EN_TRANSITO
(1 row)
```

#### 3\. Paso 2: Explicación de la Sentencia a Ejecutar

El operador finaliza el tramo:

```sql
UPDATE tramos_multimodales 
SET estado_tramo = 'COMPLETADO', fecha_fin_real = CURRENT_TIMESTAMP 
WHERE id_envio = (SELECT id_envio FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004')
  AND secuencia_tramo = 1;
```

Nótese que no se modifican manualmente las tablas `vehiculos_transporte`, `envios_carga` ni `eventos_rastreo`.

#### 4\. Paso 3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia

El trigger `trg_tramos_multimodales_after_update` ejecuta `fn_trg_tramo_multimodal_after_update()`:

1. Evalúa `IF NEW.estado_tramo = 'COMPLETADO' AND OLD.estado_tramo != 'COMPLETADO' THEN`.  
2. **Descarga física del vehículo:** Descuenta el peso del envío (12,000 kg) de `vehiculos_transporte` ejecutando: `carga_actual_kg = GREATEST(0, carga_actual_kg - v_peso_envio)`. Al llegar a 0 kg, fija el estado en `'DISPONIBLE'`.  
3. **Verificación de entrega final:** Comprueba si restan tramos pendientes en el envío. Al no haber más tramos, actualiza `envios_carga`: pasa a `'ENTREGADO'` y asigna `fecha_entrega = CURRENT_TIMESTAMP`.  
4. **Telemetría satelital automática:** Inserta una fila en `eventos_rastreo` registrando la llegada al destino geográfico (`puerto_terminal_destino = 'Hub Bogota'`).

#### 5\. Paso 4: Ejecución de la Sentencia de Acción (Copiar y Pegar)

```sql
UPDATE tramos_multimodales 
SET estado_tramo = 'COMPLETADO', fecha_fin_real = CURRENT_TIMESTAMP 
WHERE id_envio = (SELECT id_envio FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004')
  AND secuencia_tramo = 1;
```

*Resultado emitido por PostgreSQL:*

```
UPDATE 1
```

#### 6\. Paso 5: Consulta para Mostrar la Tabla Después del Cambio (`tramos_multimodales`)

```sql
SELECT id_tramo, id_envio, secuencia_tramo, estado_tramo, fecha_fin_real FROM tramos_multimodales WHERE id_envio = (SELECT id_envio FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004');
```

*Salida en consola (Tramo Completado):*

```
id_tramo | id_envio | secuencia_tramo | estado_tramo |       fecha_fin_real       
----------+----------+-----------------+--------------+----------------------------
        6 |        5 |               1 | COMPLETADO   | 2026-11-17 23:37:33.269777
(1 row)
```

#### 7\. Paso 6: Consultas para Mostrar Tablas Secundarias Afectadas y Telemetría

**Sentencia para verificar la liberación del tren de carga (Misma sentencia del inicio):**

```sql
SELECT id_vehiculo, matricula_identificador, modo_transporte, capacidad_peso_kg, carga_actual_kg, estado_operativo FROM vehiculos_transporte WHERE id_vehiculo = 2;
```

*Salida en consola (Tren Liberado y Disponible):*

```
id_vehiculo | matricula_identificador | modo_transporte | capacidad_peso_kg | carga_actual_kg | estado_operativo 
-------------+-------------------------+-----------------+-------------------+-----------------+------------------
           2 | TREN-CARGO-PAC          | FERROVIARIO     |         150000.00 |            0.00 | DISPONIBLE
(1 row)
```

*Efecto Verificado en Tren:* La carga actual volvió a **0.00 kg** y su estado retornó a `DISPONIBLE`.

**Sentencia para verificar la entrega del envío (Misma sentencia del inicio):**

```sql
SELECT id_envio, codigo_tracking, estado_envio, fecha_entrega FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004';
```

*Salida en consola (Envío Entregado con Timestamp de Cierre):*

```
id_envio |  codigo_tracking   | estado_envio |       fecha_entrega        
----------+--------------------+--------------+----------------------------
        5 | TRK-ANDES-2026-004 | ENTREGADO    | 2026-11-17 23:37:33.269777
(1 row)
```

*Efecto Verificado en Envío:* Pasó a `ENTREGADO` y se registró la `fecha_entrega` automáticamente.

**Sentencia para verificar el evento GPS satelital autogenerado:**

```sql
SELECT id_evento, id_envio, ubicacion_geografica, descripcion_evento, fecha_hora_evento FROM eventos_rastreo ORDER BY id_evento DESC LIMIT 1;
```

*Salida en consola (Evento Satelital Generado por el Trigger):*

```
id_evento | id_envio | ubicacion_geografica |                    descripcion_evento                     |     fecha_hora_evento      
-----------+----------+----------------------+-----------------------------------------------------------+----------------------------
         3 |        5 | Hub Bogota           | Tramo #1 culminado exitosamente con destino en Hub Bogota | 2026-11-17 23:37:33.269777
(1 row)
```

---

### Showcase 3.3: Trigger BEFORE DELETE en Envíos de Carga (`trg_envios_carga_before_delete`)

#### 1\. Narrativa para la Sustentación

> *"De acuerdo con los requerimientos aduaneros de comercio internacional, todo despacho en curso o entregado tiene valor probatorio fiscal y su eliminación física está terminantemente bloqueada en la base de datos. En este showcase demostramos primero el rechazo al intentar eliminar el envío entregado `TRK-ANDES-2026-004`. Luego, demostramos la eliminación válida del envío fallido de prueba `TRK-OVERLOAD-TEST`, mostrando cómo el trigger respalda la fila en la bitácora antes de destruirla."*

#### 2\. Escenario A: Intento de Borrado de Envío Entregado (Bloqueo Legal Aduanero)

**Paso 3.3.A.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):**

```sql
SELECT id_envio, codigo_tracking, estado_envio, fecha_entrega FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004';
```

*Salida en consola (Envío Entregado Previo al Borrado):*

```
id_envio |  codigo_tracking   | estado_envio |       fecha_entrega        
----------+--------------------+--------------+----------------------------
        5 | TRK-ANDES-2026-004 | ENTREGADO    | 2026-11-17 23:37:33.269777
(1 row)
```

**Paso 3.3.A.2: Explicación de la Sentencia a Ejecutar:** Se intenta ejecutar `DELETE FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004';`.

**Paso 3.3.A.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_envios_carga_before_delete` (`BEFORE DELETE FOR EACH ROW`):

1. Evalúa `IF OLD.estado_envio IN ('EN_TRANSITO', 'ENTREGADO') THEN`.  
2. Dispara un `RAISE EXCEPTION` protegiendo los registros aduaneros e impidiendo la eliminación.

**Paso 3.3.A.4: Sentencia de Borrado a Ejecutar (Copiar y Pegar):**

```sql
DELETE FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004';
```

*Excepción Emitida por PostgreSQL (Bloqueo Legal Aduanero):*

```
ERROR:  Restricción Legal Aduanera: No se puede eliminar el envío con tracking TRK-ANDES-2026-004 en estado ENTREGADO por regulaciones fiscales.
CONTEXT:  PL/pgSQL function fn_trg_envio_carga_before_delete() line 4 at RAISE
```

**Paso 3.3.A.5: Consulta para Mostrar la Tabla Después del Intento Fallido:**

```sql
SELECT id_envio, codigo_tracking, estado_envio, fecha_entrega FROM envios_carga WHERE codigo_tracking = 'TRK-ANDES-2026-004';
```

*Salida en consola (Envío Protegido):*

```
id_envio |  codigo_tracking   | estado_envio |       fecha_entrega        
----------+--------------------+--------------+----------------------------
        5 | TRK-ANDES-2026-004 | ENTREGADO    | 2026-11-17 23:37:33.269777
(1 row)
```

#### 3\. Escenario B: Borrado Permitido sobre Envío de Prueba Cancelado

**Paso 3.3.B.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):**

```sql
SELECT id_envio, codigo_tracking, estado_envio, peso_total_kg FROM envios_carga WHERE codigo_tracking = 'TRK-OVERLOAD-TEST';
```

*Salida en consola (Envío Registrado sin Tramos Válidos):*

```
id_envio |  codigo_tracking  | estado_envio | peso_total_kg 
----------+-------------------+--------------+---------------
        4 | TRK-OVERLOAD-TEST | REGISTRADO   |      40000.00
(1 row)
```

**Paso 3.3.B.2: Explicación de la Sentencia a Ejecutar:** Se ejecuta `DELETE FROM envios_carga WHERE codigo_tracking = 'TRK-OVERLOAD-TEST';`.

**Paso 3.3.B.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** Al estar en estado `'REGISTRADO'`, el trigger autoriza la eliminación, pero antes respalda la fila en `auditoria_carga_multimodal`.

**Paso 3.3.B.4: Sentencia de Borrado a Ejecutar (Copiar y Pegar):**

```sql
DELETE FROM envios_carga WHERE codigo_tracking = 'TRK-OVERLOAD-TEST';
```

*Resultado emitido por PostgreSQL:*

```
DELETE 1
```

**Paso 3.3.B.5: Consulta para Mostrar la Tabla Después del Cambio:**

```sql
SELECT id_envio, codigo_tracking, estado_envio, peso_total_kg FROM envios_carga WHERE codigo_tracking = 'TRK-OVERLOAD-TEST';
```

*Salida en consola (Confirmación de Borrado):*

```
id_envio | codigo_tracking | estado_envio | peso_total_kg 
----------+-----------------+--------------+---------------
(0 rows)
```

**Paso 3.3.B.6: Consulta para Mostrar la Bitácora de Auditoría Forense:**

```sql
SELECT id_auditoria, entidad, accion, estado_previo->>'codigo_tracking' AS eliminado, fecha FROM auditoria_carga_multimodal WHERE accion = 'DELETE' ORDER BY id_auditoria DESC LIMIT 1;
```

*Salida en consola (Copia Forense Guardada en Bitácora):*

```
id_auditoria |   entidad    | accion |     eliminado     |           fecha            
--------------+--------------+--------+-------------------+----------------------------
            7 | envios_carga | DELETE | TRK-OVERLOAD-TEST | 2026-11-17 23:37:33.733078
(1 row)
```

---

## 6\. Guión Showcase \- Caso 4: Programación y Despacho de Transporte Urbano (`db_transporte_urbano`)

### Contexto del Negocio y Escenario

En una empresa metropolitana de transporte masivo de pasajeros, la regulación de tránsito impone un límite infranqueable de 8 horas de conducción diaria por chofer para mitigar riesgos de fatiga laboral y accidentalidad. Al mismo tiempo, ningún autobús con orden de taller abierta puede despacharse a prestar servicio público. La base de datos debe gobernar la asignación de recursos, detectar retrasos de salida en patio (\>10 minutos), liquidar odómetros y horas de chofer al arribar a destino, y blindar los despachos cumplidos contra la evasión fiscal y tarifaria.

```
erDiagram
    rutas_urbanas ||--o{ despachos_programados : "asigna"
    buses ||--o{ despachos_programados : "opera"
    conductores ||--o{ despachos_programados : "conduce"
    buses {
        int id_bus PK
        varchar placa UK
        varchar numero_interno UK
        numeric kilometraje_acumulado
        varchar estado_operativo
    }
    conductores {
        int id_conductor PK
        varchar nombre_completo
        numeric horas_conduccion_hoy
        varchar estado
    }
    despachos_programados {
        int id_despacho PK
        int id_ruta FK
        int id_bus FK
        int id_conductor FK
        time hora_salida_programada
        time hora_salida_real
        int minutos_retraso
        varchar estado_despacho
    }
```

---

### Showcase 4.1: Triggers INSERT en Despachos (`trg_despachos_before_insert` y `trg_despachos_after_insert`)

#### 1\. Narrativa para la Sustentación

> *"En este escenario, sometemos a prueba las defensas de seguridad operativa de la empresa. Primero, intentamos despachar a un conductor que ya alcanzó el límite legal de 8 horas de turno diario, provocando el bloqueo automático del sistema. Luego, intentamos asignar un bus que se encuentra en mantenimiento en taller, verificando el rechazo inmediato de la flota inoperativa. Finalmente, registramos un despacho con recursos habilitados, observando cómo el trigger `BEFORE` valida las condiciones y promueve el bus a `EN_RUTA` y al chofer a `EN_TURNO`, mientras el trigger `AFTER` audita el despacho."*

#### 2\. Escenario A: Bloqueo por Límite de Jornada Laboral de Conductor (\>8 Horas)

**Paso 4.1.A.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):** Consultamos el perfil del conductor 4 (Rodrigo Mendoza Londoño) para revisar sus horas acumuladas hoy.

```sql
SELECT id_conductor, nombre_completo, numero_licencia, horas_conduccion_hoy, estado FROM conductores WHERE id_conductor = 4;
```

*Salida en consola (Estado Previo del Conductor 4):*

```
id_conductor |     nombre_completo     | numero_licencia | horas_conduccion_hoy |   estado   
--------------+-------------------------+-----------------+----------------------+------------
            4 | Rodrigo Mendoza Londoño | LIC-C3-11234    |                 8.00 | DISPONIBLE
(1 row)
```

*Diagnóstico del Estado Previo:* El conductor 4 ya cuenta con exactamente **8.00 horas** al volante en el día.

**Paso 4.1.A.2: Explicación de la Sentencia a Ejecutar:** Se intenta asignar un nuevo despacho matutino (08:30:00) en la Ruta 3 al conductor 4:

```sql
INSERT INTO despachos_programados (id_ruta, id_bus, id_conductor, fecha_servicio, hora_salida_programada) VALUES (3, 3, 4, CURRENT_DATE, '08:30:00');
```

**Paso 4.1.A.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_despachos_before_insert` ejecuta `fn_trg_despacho_before_insert()`:

1. Consulta `conductores` para `NEW.id_conductor` obteniendo `horas_conduccion_hoy`.  
2. Evalúa la regla de seguridad vial: `IF v_horas_hoy >= 8.00 THEN`.  
3. Emite un `RAISE EXCEPTION` abortando la transacción por exceso de jornada laboral.

**Paso 4.1.A.4: Sentencia de Inserción a Ejecutar y Error Emitido (Copiar y Pegar):**

```sql
INSERT INTO despachos_programados (id_ruta, id_bus, id_conductor, fecha_servicio, hora_salida_programada) VALUES (3, 3, 4, CURRENT_DATE, '08:30:00');
```

*Excepción Emitida por PostgreSQL (Bloqueo por Fatiga Laboral):*

```
ERROR:  Seguridad Vial: El conductor ID 4 ha acumulado 8.00 horas al volante hoy. Supera el límite legal de 8 horas.
CONTEXT:  PL/pgSQL function fn_trg_despacho_before_insert() line 14 at RAISE
```

**Paso 4.1.A.5: Consulta para Mostrar la Tabla Después del Intento Fallido:**

```sql
SELECT count(*) FROM despachos_programados WHERE id_conductor = 4 AND fecha_servicio = CURRENT_DATE AND hora_salida_programada = '08:30:00';
```

*Salida en consola (Confirmación de No Creación del Despacho):*

```
count 
-------
     0
(1 row)
```

*Diagnóstico:* Conteo `0`. Ningún despacho ilegal fue registrado.

#### 3\. Escenario B: Bloqueo por Bus No Disponible (En Taller Mecánico)

**Paso 4.1.B.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):**

```sql
SELECT id_bus, numero_interno, placa, estado_operativo FROM buses WHERE id_bus = 4;
```

*Salida en consola (Estado Previo del Bus 4):*

```
id_bus | numero_interno |  placa  | estado_operativo 
--------+----------------+---------+------------------
      4 | ALM-088        | SHK-104 | TALLER
(1 row)
```

*Diagnóstico del Estado Previo:* El bus 4 se encuentra en estado `TALLER`.

**Paso 4.1.B.2: Explicación de la Sentencia a Ejecutar:** Se intenta despachar este bus inoperativo:

```sql
INSERT INTO despachos_programados (id_ruta, id_bus, id_conductor, fecha_servicio, hora_salida_programada) VALUES (3, 4, 3, CURRENT_DATE, '08:30:00');
```

**Paso 4.1.B.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_despachos_before_insert`:

1. Consulta `buses` para `NEW.id_bus` obteniendo `estado_operativo`.  
2. Evalúa: `IF v_estado_bus != 'DISPONIBLE' THEN`.  
3. Lanza un `RAISE EXCEPTION` impidiendo que una unidad averiada salga a la vía pública.

**Paso 4.1.B.4: Sentencia de Inserción a Ejecutar y Error Emitido (Copiar y Pegar):**

```sql
INSERT INTO despachos_programados (id_ruta, id_bus, id_conductor, fecha_servicio, hora_salida_programada) VALUES (3, 4, 3, CURRENT_DATE, '08:30:00');
```

*Excepción Emitida por PostgreSQL (Bloqueo de Bus en Taller):*

```
ERROR:  Flota no disponible: El bus ID 4 se encuentra en estado TALLER.
CONTEXT:  PL/pgSQL function fn_trg_despacho_before_insert() line 27 at RAISE
```

**Paso 4.1.B.5: Consulta para Mostrar la Tabla Después del Intento Fallido:**

```sql
SELECT id_bus, numero_interno, placa, estado_operativo FROM buses WHERE id_bus = 4;
```

*Salida en consola (Bus Preservado en Taller):*

```
id_bus | numero_interno |  placa  | estado_operativo 
--------+----------------+---------+------------------
      4 | ALM-088        | SHK-104 | TALLER
(1 row)
```

#### 4\. Escenario C: Inserción Válida de Despacho Operativo

**Paso 4.1.C.1: Consulta del Estado Previo de las Tablas (Antes del Cambio):** Inspeccionamos el bus habilitado (ID 3\) y el conductor disponible (ID 5 \- Luis Fernando Vargas).

```sql
SELECT id_bus, numero_interno, placa, estado_operativo, kilometraje_acumulado FROM buses WHERE id_bus = 3;
SELECT id_conductor, nombre_completo, horas_conduccion_hoy, estado FROM conductores WHERE id_conductor = 5;
```

*Salida en consola (Recursos Habilitados Previos al Despacho):*

```
id_bus | numero_interno |  placa  | estado_operativo | kilometraje_acumulado 
--------+----------------+---------+------------------+-----------------------
      3 | PAD-204        | SHK-103 | DISPONIBLE       |              28150.00
(1 row)
id_conductor |   nombre_completo    | horas_conduccion_hoy |   estado   
--------------+----------------------+----------------------+------------
            5 | Luis Fernando Vargas |                 1.00 | DISPONIBLE
(1 row)
```

*Diagnóstico del Estado Previo:* El bus 3 y el conductor 5 están en estado `DISPONIBLE` y con jornada legal vigente.

**Paso 4.1.C.2: Explicación de la Sentencia a Ejecutar:** Se programa el despacho oficial:

```sql
INSERT INTO despachos_programados (id_ruta, id_bus, id_conductor, fecha_servicio, hora_salida_programada) VALUES (3, 3, 5, CURRENT_DATE, '08:30:00');
```

**Paso 4.1.C.3: Explicación Detallada de Qué Hacen los Triggers en esa Sentencia:**

1. **Trigger `trg_despachos_before_insert`:**  
   - Valida la disponibilidad de ambos recursos.  
   - Actualiza automáticamente la tabla `buses`: pasa a `estado_operativo = 'EN_RUTA'`.  
   - Actualiza automáticamente la tabla `conductores`: pasa a `estado = 'EN_TURNO'`.  
2. **Trigger `trg_despachos_after_insert`:**  
   - Inserta una entrada en `auditoria_despachos_urbano` con los datos del despacho recién creado.

**Paso 4.1.C.4: Sentencia de Inserción a Ejecutar (Copiar y Pegar):**

```sql
INSERT INTO despachos_programados (id_ruta, id_bus, id_conductor, fecha_servicio, hora_salida_programada) VALUES (3, 3, 5, CURRENT_DATE, '08:30:00');
```

*Resultado emitido por PostgreSQL:*

```
INSERT 0 1
```

#### 5\. Paso 5: Consulta para Mostrar la Tabla Después del Cambio (`despachos_programados`)

```sql
SELECT id_despacho, id_ruta, id_bus, id_conductor, fecha_servicio, hora_salida_programada, estado_despacho FROM despachos_programados WHERE id_bus = 3 ORDER BY id_despacho DESC LIMIT 1;
```

*Salida en consola (Despacho Programado Creado):*

```
id_despacho | id_ruta | id_bus | id_conductor | fecha_servicio | hora_salida_programada | estado_despacho 
-------------+---------+--------+--------------+----------------+------------------------+-----------------
           5 |       3 |      3 |            5 | 2026-11-17     | 08:30:00               | PROGRAMADO
(1 row)
```

#### 6\. Paso 6: Consultas para Mostrar Tablas Secundarias Afectadas y Auditoría Forense

**Sentencia para verificar el bus en ruta (Misma sentencia del inicio):**

```sql
SELECT id_bus, numero_interno, placa, estado_operativo FROM buses WHERE id_bus = 3;
```

*Salida en consola (Bus Promovido a EN\_RUTA):*

```
id_bus | numero_interno |  placa  | estado_operativo 
--------+----------------+---------+------------------
      3 | PAD-204        | SHK-103 | EN_RUTA
(1 row)
```

*Efecto Verificado en Bus:* Pasó automáticamente a `EN_RUTA`.

**Sentencia para verificar el conductor en turno (Misma sentencia del inicio):**

```sql
SELECT id_conductor, nombre_completo, estado FROM conductores WHERE id_conductor = 5;
```

*Salida en consola (Conductor Promovido a EN\_TURNO):*

```
id_conductor |   nombre_completo    |  estado  
--------------+----------------------+----------
            5 | Luis Fernando Vargas | EN_TURNO
(1 row)
```

*Efecto Verificado en Conductor:* Pasó automáticamente a `EN_TURNO`.

**Sentencia para verificar la auditoría transaccional:**

```sql
SELECT id_auditoria, tabla, accion, id_registro, valores_nuevos->>'hora_salida_programada' AS hora_prog, timestamp_evento FROM auditoria_despachos_urbano WHERE accion = 'INSERT' ORDER BY id_auditoria DESC LIMIT 1;
```

*Salida en consola (Auditoría Forense Despacho):*

```
id_auditoria |         tabla         | accion | id_registro | hora_prog |      timestamp_evento      
--------------+-----------------------+--------+-------------+-----------+----------------------------
            4 | despachos_programados | INSERT |           5 | 08:30:00  | 2026-11-17 23:38:42.347608
(1 row)
```

---

### Showcase 4.2: Trigger BEFORE UPDATE en Despachos (`trg_despachos_before_update`)

#### 1\. Narrativa para la Sustentación

> *"La dinámica del transporte en tiempo real requiere monitorear la puntualidad y liquidar la jornada. En este showcase demostramos primero cómo el trigger detecta un retraso de 18 minutos en la salida del patio, asignando automáticamente los minutos de penalización y degradando el servicio a `RETRASADO`. Posteriormente, cuando el bus concluye el recorrido, demostramos cómo el trigger calcula los kilómetros de la ruta (8.50 km), los suma al odómetro del autobús, contabiliza las horas de conducción del chofer y libera a ambos recursos a estado `DISPONIBLE`."*

#### 2\. Escenario A: Salida Real y Detección Automática de Retraso (\>10 Minutos)

**Paso 4.2.A.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):**

```sql
SELECT id_despacho, hora_salida_programada, hora_salida_real, minutos_retraso, estado_despacho FROM despachos_programados WHERE id_bus = 3 ORDER BY id_despacho DESC LIMIT 1;
```

*Salida en consola (Despacho Previo a la Salida Real):*

```
id_despacho | hora_salida_programada | hora_salida_real | minutos_retraso | estado_despacho 
-------------+------------------------+------------------+-----------------+-----------------
           5 | 08:30:00               |                  |               0 | PROGRAMADO
(1 row)
```

*Diagnóstico del Estado Previo:* Salida programada a las `08:30:00`, `hora_salida_real` nulo, `minutos_retraso = 0` y estado `PROGRAMADO`.

**Paso 4.2.A.2: Explicación de la Sentencia a Ejecutar:** El bus parte efectivamente del patio a las `08:48:00` con 48 pasajeros a bordo (18 minutos después de lo previsto):

```sql
UPDATE despachos_programados SET hora_salida_real = '08:48:00', pasajeros_registrados = 48 WHERE id_bus = 3 AND estado_despacho = 'PROGRAMADO';
```

Nótese que la sentencia no envía el estado `RETRASADO` ni calcula los minutos de penalización.

#### 3\. Paso 4.2.A.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia

El trigger `trg_despachos_before_update` ejecuta `fn_trg_despacho_before_update()`:

1. Detecta `NEW.hora_salida_real IS NOT NULL AND OLD.hora_salida_real IS NULL`.  
2. Calcula la diferencia en minutos: `EXTRACT(EPOCH FROM (NEW.hora_salida_real - NEW.hora_salida_programada)) / 60 = 18`.  
3. Asigna en memoria `NEW.minutos_retraso := 18`.  
4. Al verificar que 18 \> 10, conmuta automáticamente `NEW.estado_despacho := 'RETRASADO'`.

**Paso 4.2.A.4: Sentencia de Actualización a Ejecutar (Copiar y Pegar):**

```sql
UPDATE despachos_programados SET hora_salida_real = '08:48:00', pasajeros_registrados = 48 WHERE id_bus = 3 AND estado_despacho = 'PROGRAMADO';
```

*Resultado emitido por PostgreSQL:*

```
UPDATE 1
```

**Paso 4.2.A.5: Consulta para Mostrar la Tabla Después del Cambio:**

```sql
SELECT id_despacho, hora_salida_programada, hora_salida_real, minutos_retraso, estado_despacho FROM despachos_programados WHERE id_bus = 3 ORDER BY id_despacho DESC LIMIT 1;
```

*Salida en consola (Retraso Detectado y Estado Degradado por el Trigger):*

```
id_despacho | hora_salida_programada | hora_salida_real | minutos_retraso | estado_despacho 
-------------+------------------------+------------------+-----------------+-----------------
           5 | 08:30:00               | 08:48:00         |              18 | RETRASADO
(1 row)
```

*Análisis del Cambio:* `minutos_retraso` se fijó en **18** y `estado_despacho` cambió a `RETRASADO`.

#### 4\. Escenario B: Culminación y Liquidación del Servicio (`CUMPLIDO`)

**Paso 4.2.B.1: Consulta del Estado Previo de las Tablas (Antes del Cambio):** Consultamos el bus 3 y el conductor 5 antes de reportar la llegada final:

```sql
SELECT id_bus, placa, kilometraje_acumulado, estado_operativo FROM buses WHERE id_bus = 3;
SELECT id_conductor, nombre_completo, horas_conduccion_hoy, estado FROM conductores WHERE id_conductor = 5;
```

*Salida en consola (Bus y Conductor en Operación Activa):*

```
id_bus |  placa  | kilometraje_acumulado | estado_operativo 
--------+---------+-----------------------+------------------
      3 | SHK-103 |              28150.00 | EN_RUTA
(1 row)
id_conductor |   nombre_completo    | horas_conduccion_hoy |  estado  
--------------+----------------------+----------------------+----------
            5 | Luis Fernando Vargas |                 1.00 | EN_TURNO
(1 row)
```

*Diagnóstico del Estado Previo:* Bus con odómetro en **28,150.00 km** (`EN_RUTA`); Conductor con **1.00 hora** registrada (`EN_TURNO`).

**Paso 4.2.B.2: Explicación de la Sentencia a Ejecutar:** El bus arriba a la terminal final a las `09:15:00` y el despacho se sella como `CUMPLIDO`:

```sql
UPDATE despachos_programados SET hora_llegada_real = '09:15:00', estado_despacho = 'CUMPLIDO' WHERE id_bus = 3 AND estado_despacho = 'RETRASADO';
```

**Paso 4.2.B.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** Al detectar la transición a `CUMPLIDO`:

1. Obtiene la longitud de la Ruta 3 desde `rutas_urbanas` (8.50 km).  
2. **Liquidación del Autobús:** Suma 8.50 km al odómetro: `kilometraje_acumulado = kilometraje_acumulado + 8.50` (28,150.00 \+ 8.50 \= 28,158.50 km) y restablece `estado_operativo = 'DISPONIBLE'`.  
3. **Liquidación del Conductor:** Calcula la duración efectiva de conducción (08:48:00 a 09:15:00 \= 27 minutos \= 0.42 horas), sumándola a `horas_conduccion_hoy` (1.00 \+ 0.42 \= 1.42 horas) y liberándolo a `estado = 'DISPONIBLE'`.

**Paso 4.2.B.4: Sentencia de Actualización a Ejecutar (Copiar y Pegar):**

```sql
UPDATE despachos_programados SET hora_llegada_real = '09:15:00', estado_despacho = 'CUMPLIDO' WHERE id_bus = 3 AND estado_despacho = 'RETRASADO';
```

*Resultado emitido por PostgreSQL:*

```
UPDATE 1
```

#### 5\. Paso 5: Consulta para Mostrar la Tabla Después del Cambio (`despachos_programados`)

```sql
SELECT id_despacho, hora_salida_real, hora_llegada_real, estado_despacho FROM despachos_programados WHERE id_bus = 3 ORDER BY id_despacho DESC LIMIT 1;
```

*Salida en consola (Despacho Cumplido):*

```
id_despacho | hora_salida_real | hora_llegada_real | estado_despacho 
-------------+------------------+-------------------+-----------------
           5 | 08:48:00         | 09:15:00          | CUMPLIDO
(1 row)
```

#### 6\. Paso 6: Consultas para Mostrar Tablas Secundarias Afectadas y Liquidación

**Sentencia para verificar el odómetro y liberación del autobús (Misma sentencia del inicio):**

```sql
SELECT id_bus, placa, kilometraje_acumulado, estado_operativo FROM buses WHERE id_bus = 3;
```

*Salida en consola (Bus con Odómetro Liquidado y Disponible):*

```
id_bus |  placa  | kilometraje_acumulado | estado_operativo 
--------+---------+-----------------------+------------------
      3 | SHK-103 |              28158.50 | DISPONIBLE
(1 row)
```

*Efecto Verificado en Bus:* El odómetro subió a **28158.50 km** (+8.50 km) y volvió a `DISPONIBLE`.

**Sentencia para verificar las horas y liberación del conductor (Misma sentencia del inicio):**

```sql
SELECT id_conductor, nombre_completo, horas_conduccion_hoy, estado FROM conductores WHERE id_conductor = 5;
```

*Salida en consola (Conductor con Horas Acumuladas y Disponible):*

```
id_conductor |   nombre_completo    | horas_conduccion_hoy |   estado   
--------------+----------------------+----------------------+------------
            5 | Luis Fernando Vargas |                 1.42 | DISPONIBLE
(1 row)
```

*Efecto Verificado en Conductor:* Acumuló **1.42 horas** (+0.42 h) y volvió a `DISPONIBLE`.

---

### Showcase 4.3: Trigger BEFORE DELETE en Despachos (`trg_despachos_before_delete`)

#### 1\. Narrativa para la Sustentación

> *"Por normas de fiscalización tarifaria del ministerio de transporte, ningún despacho marcado como `CUMPLIDO` puede eliminarse de la base de datos para prevenir el fraude en recaudo de pasajes. En este showcase demostramos primero cómo el trigger bloquea el borrado de un servicio prestado. Luego, mostramos la depuración autorizada de un servicio cancelado, observando cómo el trigger libera preventivamente la flota y genera el registro en la auditoría."*

#### 2\. Escenario A: Intento de Borrado de Despacho Cumplido (Bloqueo Fiscal Tarifario)

**Paso 4.3.A.1: Consulta del Estado Previo de la Tabla (Antes del Cambio):**

```sql
SELECT id_despacho, id_bus, id_conductor, estado_despacho, pasajeros_registrados FROM despachos_programados WHERE id_bus = 3 AND estado_despacho = 'CUMPLIDO';
```

*Salida en consola (Despacho Cumplido Previo al Intento de Borrado):*

```
id_despacho | id_bus | id_conductor | estado_despacho | pasajeros_registrados 
-------------+--------+--------------+-----------------+-----------------------
           5 |      3 |            5 | CUMPLIDO        |                    48
(1 row)
```

**Paso 4.3.A.2: Explicación de la Sentencia a Ejecutar:** Se intenta ejecutar `DELETE FROM despachos_programados WHERE id_bus = 3 AND estado_despacho = 'CUMPLIDO';`.

**Paso 4.3.A.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger `trg_despachos_before_delete` (`BEFORE DELETE FOR EACH ROW`):

1. Evalúa `IF OLD.estado_despacho = 'CUMPLIDO' THEN`.  
2. Dispara un `RAISE EXCEPTION` que cancela la eliminación para preservar la fiscalización de ingresos de pasajes.

**Paso 4.3.A.4: Sentencia de Borrado a Ejecutar y Error Emitido (Copiar y Pegar):**

```sql
DELETE FROM despachos_programados WHERE id_bus = 3 AND estado_despacho = 'CUMPLIDO';
```

*Excepción Emitida por PostgreSQL (Bloqueo Tarifario):*

```
ERROR:  Auditoría Tarifaria: Imposible eliminar el despacho ID 5 en estado CUMPLIDO por registro de operación pública.
CONTEXT:  PL/pgSQL function fn_trg_despacho_before_delete() line 4 at RAISE
```

**Paso 4.3.A.5: Consulta para Mostrar la Tabla Después del Intento Fallido:**

```sql
SELECT id_despacho, id_bus, id_conductor, estado_despacho, pasajeros_registrados FROM despachos_programados WHERE id_bus = 3 AND estado_despacho = 'CUMPLIDO';
```

*Salida en consola (Despacho Protegido e Intacto):*

```
id_despacho | id_bus | id_conductor | estado_despacho | pasajeros_registrados 
-------------+--------+--------------+-----------------+-----------------------
           5 |      3 |            5 | CUMPLIDO        |                    48
(1 row)
```

#### 3\. Escenario B: Borrado Permitido sobre Despacho Cancelado

**Paso 4.3.B.1: Inserción y Consulta del Estado Previo de la Tabla (Antes del Cambio):**

```sql
SELECT id_despacho, id_ruta, id_bus, id_conductor, hora_salida_programada, estado_despacho FROM despachos_programados WHERE id_ruta = 4 AND hora_salida_programada = '11:00:00';
```

*Salida en consola (Despacho Cancelado Listo para Depuración):*

```
id_despacho | id_ruta | id_bus | id_conductor | hora_salida_programada | estado_despacho 
-------------+---------+--------+--------------+------------------------+-----------------
           6 |       4 |      3 |            5 | 11:00:00               | CANCELADO
(1 row)
```

**Paso 4.3.B.2: Explicación de la Sentencia a Ejecutar:** Se ejecuta `DELETE FROM despachos_programados WHERE id_ruta = 4 AND hora_salida_programada = '11:00:00';`.

**Paso 4.3.B.3: Explicación Detallada de Qué Hace el Trigger en esa Sentencia:** El trigger verifica `OLD.estado_despacho = 'CANCELADO'`, libera preventivamente los recursos a `DISPONIBLE`, respalda el registro en `auditoria_despachos_urbano` y autoriza el borrado físico.

**Paso 4.3.B.4: Sentencia de Borrado a Ejecutar (Copiar y Pegar):**

```sql
DELETE FROM despachos_programados WHERE id_ruta = 4 AND hora_salida_programada = '11:00:00';
```

*Resultado emitido por PostgreSQL:*

```
DELETE 1
```

**Paso 4.3.B.5: Consulta para Mostrar la Tabla Después del Cambio:**

```sql
SELECT id_despacho, id_ruta, id_bus, id_conductor, hora_salida_programada, estado_despacho FROM despachos_programados WHERE id_ruta = 4 AND hora_salida_programada = '11:00:00';
```

*Salida en consola (Confirmación de Borrado):*

```
id_despacho | id_ruta | id_bus | id_conductor | hora_salida_programada | estado_despacho 
-------------+---------+--------+--------------+------------------------+-----------------
(0 rows)
```

**Paso 4.3.B.6: Consulta para Mostrar la Bitácora de Auditoría Forense:**

```sql
SELECT id_auditoria, tabla, accion, valores_anteriores->>'estado_despacho' AS estado_borrado, timestamp_evento FROM auditoria_despachos_urbano WHERE accion = 'DELETE' ORDER BY id_auditoria DESC LIMIT 1;
```

*Salida en consola (Copia Forense Guardada en Auditoría):*

```
id_auditoria |         tabla         | accion | estado_borrado |      timestamp_evento      
--------------+-----------------------+--------+----------------+----------------------------
            8 | despachos_programados | DELETE | CANCELADO      | 2026-11-17 23:38:43.335786
(1 row)
```

---

## 7\. Verificación de Integridad y Conclusiones Técnicas

### Resumen de Pruebas de Integridad Ejecutadas

A lo largo de los 4 casos de estudio de ingeniería, se evaluaron sistemáticamente todas las combinaciones de eventos de base de datos relacional:

1. **Triggers INSERT:**  
   - *Cálculos Matemáticos Autónomos:* Suma de costos de partes al chasis (+6,800 USD) en el Caso 1, y suma de tonelaje al convoy ferroviario (+12,000 kg) en el Caso 3\.  
   - *Protección y Bloqueo Preventivo:* Rechazo de sobrepeso vial (\>32,000 kg) en el Caso 3, y rechazo de despacho por exceso de jornada laboral (\>8h) y bus inoperativo en el Caso 4\.  
   - *Alertas IoT y Autogeneración:* Detección de anomalía telemática (\>350 ppm) con autogeneración de Órdenes de Trabajo Críticas en el Caso 2\.  
2. **Triggers UPDATE:**  
   - *Transiciones de Ciclo de Vida y Detección de Retrasos:* Bloqueo de saltos de estado inválidos en manufactura (Caso 1\) y detección matemática de retrasos (\>10 min) en transporte (Caso 4).  
   - *Estampado Temporal Inviolable y Liquidación:* Asignación automática de timestamps de culminación (`fecha_fin`, `fecha_cierre`, `fecha_entrega`) y liquidación de odómetros y horas de conducción al cerrar servicios.  
   - *Restauración de Activos:* Retorno automático de maquinaria a estado `OPERATIVO` al completar el mantenimiento.  
3. **Triggers DELETE:**  
   - *Blindaje Regulatorio y Cumplimiento Normativo:* Prohibición por software del borrado de chasis en producción (IATF 16949 / ISO 9001), órdenes de trabajo históricas (ISO 55000), declaraciones aduaneras (Comercio Exterior) y servicios públicos cumplidos (Control Tarifario).  
   - *Auditoría Forense Inmutable en JSONB:* Registro automático de copias de seguridad forenses estructuradas para todas las eliminaciones autorizadas de borradores cancelados.