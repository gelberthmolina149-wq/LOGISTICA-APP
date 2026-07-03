# 📦 NeoLogis - BI Dropshipping

**Plataforma de Inteligencia Logística para Operaciones de Dropshipping**

---

## 📋 Tabla de Contenidos

1. [Descripción del Proyecto](#descripción-del-proyecto)
2. [Estado Actual del Proyecto](#estado-actual-del-proyecto)
3. [Arquitectura del Sistema](#arquitectura-del-sistema)
4. [Módulos](#módulos)
5. [Instalación y Configuración](#instalación-y-configuración)
6. [Guía de Uso](#guía-de-uso)
7. [Estructura de Datos](#estructura-de-datos)
8. [Roadmap Sugerido](#roadmap-sugerido)

---

## Descripción del Proyecto

**NeoLogis** es una aplicación de Business Intelligence (BI) desarrollada con **Streamlit** para la gestión y control logístico de un negocio de dropshipping, inspirada en la estructura de módulos de **Logiskei**. El sistema permite:

- Monitorear el estado de todos los pedidos en tiempo real, con KPIs financieros y operativos.
- Detectar automáticamente guías estancadas, acumulando días sin cambio de estado contra el histórico persistido (no depende de la fecha de "último movimiento" del reporte, que Dropy no siempre actualiza).
- Registrar notas por pedido y por cliente, vinculadas al ID/teléfono.
- Gestionar productos (laboratorio), costeo, gasto publicitario diario y evolución mensual del negocio.
- Analizar efectividad por transportadora, departamento, ciudad y producto, con recomendaciones automáticas.
- Validar cobertura logística, zonas excluidas e IDs excluidos del cálculo de cancelados.
- Coordinar tareas y miembros del equipo.

El proyecto usa una **arquitectura de memoria persistente basada en archivos locales**: `config.py` centraliza todas las rutas (`memoria/`, `data/`, `historial_reportes/`, `output/`, JSONs en la raíz). Es una app de un solo usuario — todavía no tiene login, multiusuario en la nube ni cobro de suscripción como Logiskei; ver [Roadmap](#roadmap-sugerido).

---

## Estado Actual del Proyecto

| Módulo | Estado |
|--------|--------|
| 📊 Tablero Financiero | ✅ Completado |
| 📁 Historial de Cargas | ✅ Completado |
| 🕵️ Trazabilidad (Sin Cambios) | ✅ Completado |
| 👥 Histórico por Cliente | ✅ Completado |
| 🧪 Laboratorio de Productos | ✅ Completado |
| 🧮 Calculadora | ✅ Completado |
| 📢 Diario de Pauta | ✅ Completado |
| 📈 Crecimiento | ✅ Completado |
| 🔍 Efectividad Transportadoras | ✅ Completado |
| 🏥 Salud Operativa | ✅ Completado |
| 🚦 Mi Semáforo | ✅ Completado |
| 🌍 Cobertura de Transportadoras | ✅ Completado |
| 🛑 Zonas Excluidas | ✅ Completado |
| 🚫 IDs Excluidos | ✅ Completado |
| ✅ Tareas del Equipo | ✅ Completado |
| 💼 Mi Equipo | ✅ Completado (sin aplicación real de permisos, ver Roadmap) |

---

## Arquitectura del Sistema

```
app.py (enrutador + sidebar + carga de reportes)
  │
  ├── procesador.py           → homologa columnas, normaliza ESTATUS_BASE,
  │                              consolida por ID y calcula DIAS_SIN_MOVIMIENTO
  │                              acumulado contra data/base_maestra.csv
  │
  ├── utils/procesador.py     → validar_columnas() + helpers de JSON
  │                              (cargar_json/guardar_json/asegurar_carpetas)
  │
  ├── config.py                → única fuente de rutas (memoria/, data/,
  │                              historial_reportes/, output/, JSONs raíz)
  │
  └── modulos/                 → 16 módulos, cada uno con render(df) o
                                  render() si no depende del reporte cargado
```

### Flujo de Datos

```
1. CARGA
   Usuario sube Reporte de HOY (y opcionalmente el de AYER)
   → procesador.cargar_y_limpiar_datos() homologa columnas y normaliza estatus
   → Se persiste en data/base_maestra.csv

2. SEGUIMIENTO DIARIO
   Si se sube AYER (o ya existe base_maestra.csv previa):
   → procesar_seguimiento_diario() cruza por ID
   → Acumula DIAS_SIN_MOVIMIENTO si el ESTATUS_BASE no cambió
   → Conserva ESTATUS_BASE_ANTERIOR para que Trazabilidad clasifique
     cambios / sin cambios / entradas-salidas de novedad u oficina / nuevos

3. ANÁLISIS
   Los 16 módulos leen el DataFrame ya procesado y sus propios JSON en data/
```

---

## Módulos

Todos viven en `modulos/`, exponen `render(df)` (si usan el reporte cargado) o `render()` (si son independientes: Laboratorio, Calculadora, Diario de Pauta, Tareas, Equipo).

| Archivo | Módulo | Qué hace |
|---|---|---|
| `tablero.py` | 📊 Tablero Financiero | KPIs por producto, guías, unidades, estados descargables, estancados, finanzas proyectadas por escenario de entrega, finanzas reales con gastos adicionales, rentabilidad por producto, comparativo de transportadoras |
| `historial.py` | 📁 Historial de Cargas | Guarda snapshots del reporte en `historial_reportes/`, compara dos reportes guardados (KPIs con delta) |
| `trazabilidad.py` | 🕵️ Trazabilidad (Sin Cambios) | Pestañas: cambiaron, sin cambios (con filtros de urgencia/estado/recaudo), nuevos, entradas/salidas de novedad y oficina; notas por pedido |
| `historial_cliente.py` | 👥 Histórico por Cliente | Búsqueda por teléfono, comportamiento de recompra, direcciones usadas, bitácora |
| `laboratorio.py` | 🧪 Laboratorio de Productos | Kanban por estado, costeo integrado, checklist, ángulos de venta, copys, links de investigación, vínculo con tareas |
| `calculadora.py` | 🧮 Calculadora | Costeo rápido standalone, con opción de crear el producto en el Laboratorio |
| `diario_pauta.py` | 📢 Diario de Pauta | Gasto publicitario diario por cuenta/producto, CPA, utilidad proyectada, reporte acumulado |
| `crecimiento.py` | 📈 Crecimiento | Cierres mensuales y gráfico de evolución (facturación, utilidad, gasto en pauta) |
| `efectividad_transportadoras.py` | 🔍 Efectividad Transportadoras | Buscador rápido de efectividad por ciudad/departamento |
| `salud_operativa.py` | 🏥 Salud Operativa | Filtros cruzados producto × transportadora × depto × ciudad, semáforo crítico/riesgo/óptimo, recomendaciones automáticas |
| `semaforo.py` | 🚦 Mi Semáforo | Transportadora recomendada por zona (manual, con sugerencia automática) |
| `motor_cobertura.py` | 🌍 Cobertura de Transportadoras | Verificación de cobertura por municipio/transportadora |
| `zonas_excluidas.py` | 🛑 Zonas Excluidas | Ciudades a las que no se envía |
| `ids_excluidos.py` | 🚫 IDs Excluidos | Excluir IDs puntuales del cálculo de cancelados (individual o carga masiva) |
| `tareas.py` | ✅ Tareas del Equipo | Tareas con responsable, fecha de entrega y vínculo opcional a un producto |
| `equipo.py` | 💼 Mi Equipo | Roster del equipo con módulos sensibles marcados como visibles (sin aplicación real de permisos aún, no hay login) |

---

## Instalación y Configuración

### Requisitos

- Python 3.11+
- pip

### Instalación

```bash
# Clonar el repositorio (o navegar al directorio)
cd C:\Users\User\Desktop\logistica-app

# Crear entorno virtual
python -m venv venv
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### Dependencias

```
streamlit
pandas
openpyxl
plotly
```

### Ejecución

```bash
streamlit run app.py
```

La aplicación se abrirá en `http://localhost:8501`.

---

## Guía de Uso

### Primera Vez / Uso Diario

1. **Abrir la app**: `streamlit run app.py`
2. **Subir el Reporte de HOY** (Excel o CSV de Dropy) en la barra lateral. Con solo eso ya puedes ver el Tablero.
3. **Subir también el Reporte de AYER** para activar la Trazabilidad "Sin Cambios" — si no lo subes, el sistema compara automáticamente contra `data/base_maestra.csv` (el histórico ya persistido).
4. 🔍 Revisa la pestaña **Sin Cambios** de Trazabilidad y deja notas en los pedidos que necesiten seguimiento.
5. 💾 La base maestra se actualiza automáticamente en cada carga.

Los módulos **Laboratorio de Productos, Calculadora, Diario de Pauta, Tareas del Equipo y Mi Equipo** no requieren un reporte cargado — son independientes.

### Resetear la Base de Datos

En **Tablero Financiero** → expandir **⚙️ Configuración del Sistema** → **🗑️ Reiniciar Base de Datos**.

---

## Estructura de Datos

### `data/base_maestra.csv` (auto-generado, una fila por `ID` de pedido)

| Columna | Descripción |
|---------|-------------|
| ID | Identificador único del pedido |
| NUMERO_GUIA | Número de guía de la transportadora |
| ESTATUS_BASE | Estado normalizado (ver mapeo en `procesador.py`: `ENTREGADO`, `DEVOLUCION`, `CANCELADO`, `RECHAZADO`, `NOVEDAD`, `EN_REPARTO`, `EN_BODEGA_TRANSP`, `RECLAMAR_OFICINA`, `PENDIENTE_DESPACHO`, `GUIA_GENERADA`, `PENDIENTE_CONFIRMACION`, `OTROS_TRANSITO`) |
| TRANSPORTADORA, CIUDAD_DESTINO, DEPARTAMENTO_DESTINO | Ubicación y transportadora |
| PRODUCTO, CANTIDAD | Producto vendido y cantidad |
| TOTAL_ORDEN, COSTO_PROVEEDOR, PRECIO_FLETE, COSTO_DEVOLUCION_FLETE | Valores financieros |
| TELEFONO, CLIENTE, DIRECCION | Datos del cliente (si el reporte los trae) |
| DIAS_SIN_MOVIMIENTO | Días consecutivos con el mismo ESTATUS_BASE |

### `memoria/Cobertura_Maestra.csv` (manual, vía módulo Cobertura de Transportadoras)

| Columna | Descripción |
|---------|-------------|
| MUNICIPIO | Nombre del municipio |
| TRANSPORTADORA | Nombre de la transportadora |

### JSON en `data/` y raíz (uno por módulo, ver `config.py` para las rutas exactas)

`productos_db.json`, `notas_pedidos.json`, `notas_clientes.json`, `tareas.json`, `semaforo.json`, `equipo.json`, `zonas_excluidas.json`, `ids_excluidos.json`, `diario_pauta.json`, `crecimiento.json`, `gastos_adicionales.json`, `cancelados_manual.json`, `gasto_pauta_producto.json`.

---

## Estructura del Proyecto

```
LOGISTICA-APP/
├── app.py                        # Enrutador principal (sidebar, carga, filtros, router)
├── config.py                     # Única fuente de rutas y parámetros del sistema
├── procesador.py                 # Homologación de columnas, normalización, consolidación
├── requirements.txt
├── README.md
├── .gitignore
├── productos_db.json             # Semilla de ejemplo del Laboratorio de Productos
├── notas_pedidos.json            # Semilla de ejemplo de notas por pedido
│
├── modulos/                      # 16 módulos de la interfaz (ver tabla arriba)
│   ├── __init__.py
│   ├── tablero.py
│   ├── historial.py
│   ├── trazabilidad.py
│   ├── historial_cliente.py
│   ├── laboratorio.py
│   ├── calculadora.py
│   ├── diario_pauta.py
│   ├── crecimiento.py
│   ├── efectividad_transportadoras.py
│   ├── salud_operativa.py
│   ├── semaforo.py
│   ├── motor_cobertura.py
│   ├── zonas_excluidas.py
│   ├── ids_excluidos.py
│   ├── tareas.py
│   └── equipo.py
│
├── utils/
│   ├── __init__.py
│   └── procesador.py             # validar_columnas() + helpers de JSON
│
├── memoria/                      # Generado en runtime (gitignored)
├── data/                         # Generado en runtime (gitignored)
├── historial_reportes/           # Generado en runtime (gitignored)
└── output/                       # Generado en runtime (gitignored)
```

---

## Roadmap Sugerido

Comparado con Logiskei (la app de referencia), esta implementación es de **un solo usuario, con persistencia local en archivos** — sin backend, base de datos en la nube, ni cobro. Lo pendiente para acercarse más:

### Prioridad Alta
- [ ] **Autenticación**: login básico (usuario/contraseña) como primer paso hacia el multiusuario.
- [ ] **Base de datos real**: migrar de CSV/JSON locales a SQLite o Postgres para no perder datos entre despliegues y soportar más volumen.
- [ ] **Aplicar permisos de Mi Equipo**: hoy el módulo solo registra preferencias; falta que el login las haga cumplir.

### Prioridad Media
- [ ] **Multi-país**: parametrizar moneda/símbolo/flete promedio por país (la base ya existe en `productos_db.json` → `config_pais`).
- [ ] **Etiqueta "repetido"**: detectar automáticamente pedidos etiquetados en Dropy para excluirlos sin acción manual.
- [ ] **Exportación de reportes**: permitir exportar tablas de Salud Operativa y Crecimiento a Excel.

### Prioridad Baja
- [ ] **Tests automatizados** para `procesador.py` y la lógica de estancamiento.
- [ ] **Guardado en la nube**: sincronizar `data/`, `memoria/` e `historial_reportes/` a un storage remoto.
- [ ] **Cobro/suscripción**: si se despliega para más de un negocio.

---

## Notas de Desarrollo

- El proyecto usa **Streamlit** como framework de UI, **Pandas** para el procesamiento y **Plotly** para gráficos.
- Todas las rutas de archivos viven en `config.py` — al agregar un módulo nuevo, la ruta de su(s) archivo(s) de datos debe declararse ahí.
- Convención de nombres: cada módulo en `modulos/` expone `render(df)` si consume el reporte cargado, o `render()` si es independiente (ver lista de `MODULOS_SIN_REPORTE` en `app.py`).
