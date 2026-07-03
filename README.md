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

**NeoLogis** es una aplicación de Business Intelligence (BI) desarrollada con **Streamlit** para la gestión y control logístico de un negocio de dropshipping. El sistema permite:

- Monitorear el estado de todos los pedidos en tiempo real.
- Detectar automáticamente guías estancadas (sin movimiento entre días consecutivos).
- Visualizar KPIs financieros y operativos (utilidad bruta, entregas, devoluciones, fletes).
- Analizar la efectividad por transportadora, departamento y ciudad.
- Validar cobertura logística por municipio antes de realizar envíos.

El proyecto usa una **arquitectura de memoria persistente**: una vez que se sube la base de datos inicial (`Cerebro_Maestro.xlsx`), el sistema la guarda internamente en la carpeta `memoria/` y la va actualizando automáticamente con cada reporte diario.

---

## Estado Actual del Proyecto

| Módulo | Estado | Funcionalidad |
|--------|--------|---------------|
| 📊 Tablero General | ✅ Completado | KPIs financieros y métricas de operación |
| 🕵️ Trazabilidad | ✅ Completado | Detección inteligente de guías estancadas |
| 🚚 Salud Operativa | ✅ Completado | Análisis geográfico y de transportadoras |
| 🔍 Motor de Cobertura | 🔄 En Proceso | Validación en tiempo real por municipio |

### Funcionalidades Completadas

- **Tablero General**: Carga de base maestra, cálculo de KPIs (total pedidos, entregados, en tránsito, devoluciones, cancelados), cálculo de utilidad bruta (recaudo - costo producto - fletes entregas - fletes devoluciones), vista previa de datos.
- **Trazabilidad "Sin Cambios"**: Cruce entre la base maestra y el reporte diario, detección de guías que permanecen en tránsito de un día a otro, auto-actualización del archivo maestro, descarga de backup.
- **Salud Operativa**: Análisis de efectividad por transportadora, departamento o ciudad, tabla con % de efectividad y % de devolución, gráfico de barras.
- **Motor de Cobertura**: Verificación básica de cobertura por municipio y transportadora (requiere archivo CSV de cobertura maestra).

---

## Arquitectura del Sistema

```
┌─────────────────────────────────────────────────┐
│                  app.py                          │
│         (Enrutador Principal / UI)               │
├─────────────────────────────────────────────────┤
│                                                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐   │
│  │ tablero   │  │trazabili-│  │salud_operati-│   │
│  │  .py     │  │dad.py    │  │   va.py      │   │
│  └────┬─────┘  └────┬─────┘  └──────┬───────┘   │
│       │              │               │            │
│       └──────────────┼───────────────┘            │
│                      │                            │
│              ┌───────┴───────┐                    │
│              │  utils/       │                    │
│              │procesador.py  │                    │
│              └───────┬───────┘                    │
│                      │                            │
│         ┌────────────┼────────────┐               │
│         │            │            │               │
│    memoria/     memoria/     memoria/             │
│Cerebro_Maes- Cobertura_   (futuros               │
│tro.xlsx     Maestra.csv    archivos)              │
│                                                   │
└─────────────────────────────────────────────────┘
```

### Flujo de Datos

```
1. INICIALIZACIÓN
   Usuario sube Base Maestra (Excel)
   → Se guarda en memoria/Cerebro_Maestro.xlsx

2. OPERACIÓN DIARIA
   Usuario sube Reporte Diario (Dropy de Hoy)
   → Se cruza con la Base Maestra
   → Se detectan guías estancadas
   → Se actualiza automáticamente la Base Maestra
   → Se genera alerta de guías estancadas

3. ANÁLISIS
   Tablero KPIs → Lee Cerebro_Maestro.xlsx
   Salud Operativa → Agrupa por transp./depto/ciudad
   Cobertura → Valida municipio vs transportadora
```

---

## Módulos

### 📄 app.py — Enrutador Principal

- Configuración de la página Streamlit.
- Menú de navegación lateral.
- Enruta a los 3 módulos principales.

### 📊 modulos/tablero.py — Tablero General

**Responsabilidad**: Vista ejecutiva con KPIs financieros y operativos.

**Funcionalidades**:
- Carga inteligente de la base maestra (una sola vez).
- Normalización automática de `ESTATUS_BASE`.
- Cálculo de: total pedidos, entregados, en tránsito, devoluciones, cancelados.
- Cálculo de utilidad bruta: `recaudo - costo proveedor - fletes entregas - fletes devoluciones`.
- Vista previa de las columnas clave del DataFrame.
- Opción de reinicio de memoria (borrar base de datos).

**Archivos**: Lee `memoria/Cerebro_Maestro.xlsx` (hoja `Histórico_Órdenes`).

### 🕵️ modulos/trazabilidad.py — Algoritmo "Sin Cambios"

**Responsabilidad**: Detectar guías estancadas y actualizar la base automáticamente.

**Funcionalidades**:
- Carga del reporte diario (CSV o Excel).
- Cruza reporte diario con base maestra por `ID`.
- Detecta guías que siguen en "EN TRÁNSITO" respecto al día anterior.
- Fusiona cambios y actualiza la base maestra automáticamente.
- Muestra tabla de guías estancadas.
- Botón de descarga de backup.

**Algoritmo clave**:
```python
# Filtrar hoy: solo en tránsito
hoy_transito = df_hoy[df_hoy['ESTATUS_BASE'] == 'EN TRANSITO']
# Cruce con ayer
cruce = pd.merge(hoy_transito, df_maestro[['ID', 'ESTATUS']], on='ID', suffixes=('_HOY', '_AYER'))
# Estancados = siguen en tránsito
estancados = cruce[cruce['ESTATUS_AYER'].str.contains('TRANSITO')]
```

### 🚚 modulos/salud_operativa.py — Salud Operativa

**Responsabilidad**: Analizar efectividad de transportadoras por zona geográfica.

**Funcionalidades**:
- Selector de nivel de análisis: Transportadora / Departamento / Ciudad.
- Tabla con: Total pedidos, Entregados, % Efectividad, % Devolución.
- Gráfico de barras de efectividad.
- Validador de cobertura por ciudad y transportadora.

### 🔍 modulos/motor_cobertura.py — Motor de Cobertura

**Responsabilidad**: Validar si una transportadora tiene cobertura en un municipio.

**Funcionalidades**:
- Carga archivo de cobertura (CSV con columnas MUNICIPIO, TRANSPORTADORA).
- Verificación por búsqueda case-insensitive.
- Retorna ✅ COBERTURA o ❌ SIN COBERTURA.

**Nota**: Requiere archivo `memoria/Cobertura_Maestra.csv` previamente cargado.

### 🧰 utils/procesador.py — Utilidades de Procesamiento

**Responsabilidad**: Funciones reutilizables de carga y limpieza de datos.

**Funcionalidades**:
- `cargar_y_limpiar_datos(archivo)`: Lee CSV o Excel y normaliza `ESTATUS_BASE`.
- `procesar_cobertura(ruta_archivo)`: Transforma archivo de cobertura de formato ancho a largo.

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

### Primera Vez (Inicialización)

1. **Abrir la app**: `streamlit run app.py`
2. **Ir a "1. Tablero General"**: Aparecerá un botón para subir la base de datos inicial.
3. **Subir el archivo Excel**: Cargar tu `Base_Maestro.xlsx` con la hoja `Histórico_Órdenes`.
4. ✅ El sistema guardará el archivo y mostrará los KPIs automáticamente.

### Uso Diario

1. **Abrir la app**.
2. **Ir a "2. Sin Cambios (Trazabilidad)"**.
3. **Subir el reporte diario** (el "Dropy de Hoy" en Excel o CSV).
4. 🔍 El sistema cruzará los datos y detectará guías estancadas.
5. ⚠️ Revisar las guías estancadas en la tabla de alertas.
6. 💾 La base maestra se actualiza automáticamente (no necesitas hacer nada más).

### Análisis de Salud Operativa

1. **Ir a "3. Salud Operativa"**.
2. **Seleccionar nivel de análisis**: Transportadora, Departamento o Ciudad.
3. 📊 Ver tabla de efectividad y gráfico de barras.
4. **Opcional**: Usar el validador de cobertura para verificar si una transportadora opera en una ciudad específica.

### Resetear la Base de Datos

Si necesitas empezar desde cero:
- En **Tablero General** → despandir **⚙️ Configuración del Sistema** → click en **🗑️ Reiniciar Base de Datos**.
- En **Trazabilidad** → click en **🗑️ Resetear Memoria**.

---

## Estructura de Datos

### Archivo: Cerebro_Maestro.xlsx (Hoja: Histórico_Órdenes)

| Columna | Tipo | Descripción |
|---------|------|-------------|
| ID | Numérico | Identificador único de la orden |
| NÚMERO GUIA | Texto | Número de guía de la transportadora |
| ESTATUS | Texto | Estado original (descripción larga) |
| ESTATUS_BASE | Texto | Estado normalizado: `ENTREGADO`, `DEVOLUCION`, `CANCELADO`, `EN TRANSITO` |
| TRANSPORTADORA | Texto | Nombre de la transportadora |
| TOTAL DE LA ORDEN | Numérico | Valor total pagado por el cliente |
| PRECIO PROVEEDOR X CANTIDAD | Numérico | Costo del producto |
| PRECIO FLETE | Numérico | Costo de flete (entregas) |
| COSTO DEVOLUCION FLETE | Numérico | Costo de flete en devoluciones |
| DEPARTAMENTO DESTINO | Texto | Departamento de destino |
| CIUDAD DESTINO | Texto | Ciudad de destino |

### Archivo: Cobertura_Maestra.csv

| Columna | Tipo | Descripción |
|---------|------|-------------|
| MUNICIPIO | Texto | Nombre del municipio (mayúsculas) |
| TRANSPORTADORA | Texto | Nombre de la transportadora |

---

## Estructura del Proyecto

```
logistica-app/
├── app.py                        # Archivo principal (enrutador)
├── requirements.txt              # Dependencias del proyecto
├── README.md                     # Este archivo
├── .gitignore
│
├── memoria/
│   ├── Cerebro_Maestro.xlsx      # Base de datos persistente (auto-generada)
│   └── Cobertura_Maestra.csv     # Mapa de cobertura (manual)
│
├── modulos/
│   ├── __init__.py
│   ├── tablero.py                # Módulo: Tablero General (KPIs)
│   ├── trazabilidad.py           # Módulo: Detección de guías estancadas
│   ├── salud_operativa.py        # Módulo: Análisis de efectividad
│   ├── motor_cobertura.py        # Módulo: Validación de cobertura
│   └── preparador_cobertura.py   # Utilidad para procesar archivos de cobertura
│
├── utils/
│   ├── __init__.py
│   └── procesador.py             # Funciones de carga y limpieza de datos
│
└── venv/                         # Entorno virtual Python
```

---

## Roadmap Sugerido

### Prioridad Alta
- [ ] **Refactorizar normalización de ESTATUS_BASE**: Centralizar la lógica en `utils/procesador.py` para evitar duplicación en `tablero.py`, `salud_operativa.py` y `procesador.py`.
- [ ] **Centralizar rutas**: Crear un archivo `config.py` con las rutas de `memoria/` y nombres de archivos.
- [ ] **Validación de columnas**: Antes de procesar reportes, validar que las columnas requeridas existan en el archivo subido.

### Prioridad Media
- [ ] **Interfaz de carga de cobertura**: Agregar un file uploader en el módulo de `salud_operativa.py` para cargar el archivo de cobertura desde la app (actualmente requiere archivo pre-cargado).
- [ ] **Gráficos en Tablero**: Agregar gráficos de torta por estado, evolución temporal de entregas, etc.
- [ ] **Historial de actualizaciones**: Registrar un log de cuándo se actualizó la base maestra y cuántos registros cambiaron.

### Prioridad Baja
- [ ] **Tests unitarios**: Agregar tests para las funciones de `procesador.py`, `motor_cobertura.py` y la lógica de estancamiento.
- [ ] **Migración a SQLite**: Para manejar volúmenes grandes de datos de forma más eficiente.
- [ ] **Exportación de reportes**: Permitir exportar las tablas de efectividad y estancados a Excel.
- [ ] **Multi-usuario**: Separar memoria por usuario o sede.

---

## Notas de Desarrollo

- El proyecto usa **Streamlit** como framework de UI.
- Los datos se procesan con **Pandas**.
- Los archivos Excel se manejan con **openpyxl**.
- **Plotly** está instalado listo para gráficos interactivos avanzados.
- El código está comentado en español para facilitar el mantenimiento.
- Convención de status normalizados: `ENTREGADO`, `DEVOLUCION`, `CANCELADO`, `EN TRANSITO`.

---

*Documento generado el 23 de mayo de 2026 — Proyecto NeoLogis v1.0*
