# Agente de Tarifas 10TEL

Agente de IA multiagente para la **gestión de tarifas, routing y tráfico VoIP wholesale** de
10TEL. Combina un grafo de agentes (LangGraph) con un **motor determinista en Python**: el LLM
coordina, pregunta y redacta, pero **todos los números (precios, routing, límites, márgenes)
salen de código determinista sobre los datos reales de MVTS**, nunca inventados por el modelo.

Construido sobre FastAPI (API + interfaz web) con branding corporativo de 10TEL.

---

## Arquitectura

```
Frontend (chat web 10TEL)
        │
   FastAPI (main.py)
   ├── /chat, /agent      -> Grafo de agentes (LangGraph)
   ├── /procesar          -> Cambio de tarifas (PL -> OPEN/CLOSE/reporte)
   ├── /stats             -> Análisis de tráfico (Stats + rutas más baratas)
   └── /health, /descargar
        │
   core/  (motores deterministas)
   ├── graph.py           -> coordinador + nodos (LangGraph)
   ├── tools.py           -> herramientas @tool del agente
   ├── tarifas_motor.py   -> precios, routing, límites, histórico, anomalías
   ├── stats_motor.py     -> KPIs de tráfico + comparación de rutas
   ├── procesar_pl.py     -> orquesta mvts_rate_changes
   └── structured.py      -> salida estructurada (Pydantic)
        │
   data/02_base_tarifas/  (datos reales MVTS)
   ├── base_consulta.parquet   (tarifas activas)
   ├── historico_tarifas.csv   (cambios de tarifa)
   ├── destinos_index.csv      (diccionario de destinos)
   └── _analisis/routing_plans.csv
```

El grafo (diagrama completo en `docs/arquitectura.md`):

```
START → coordinador → { informacion | analisis | reporte | conversacion } → END
```

- **coordinador**: clasifica la intención del usuario en una de 4 categorías.
- **informacion**: agente con 5 herramientas (precios, routing, límites, histórico, anomalías).
- **analisis**: equipo de 3 pasos — Investigador → Analista → Redactor.
- **reporte**: salida estructurada con Pydantic (resumen, alertas, oportunidades).
- **conversacion**: charla general y ayuda.

---

## Funcionalidades

| Botón / intención | Qué hace |
|---|---|
| **Consultar precios** | Flujo guiado: destino → más barato / más caro / rango / proveedor. Excluye EUR por defecto. |
| **Verificar routing** | Routing de un destino o de un routing plan; prioridad vs porcentaje. |
| **Límites** | Límite de un destino (diario/mensual) en segundos y minutos; omite RP Default. |
| **Cambios recientes / Histórico** | Qué tarifas cambiaron y cuándo. |
| **Reporte ejecutivo** | Salida estructurada de cambios de billing y movimientos de mercado. |
| **Detectar anomalías** | Conversacional: últimas cargas / proveedor / destino. Cambios atípicos y precios fuera de rango. |
| **Cambio de tarifas** | Sube el PL de un proveedor → genera OPEN, CLOSE y reporte de cambios para MVTS. |
| **Análisis de tráfico** | Sube el Stats (+ netos opcional) → reporte de **rutas más baratas** por destino, KPIs de calidad y margen neto. |

---

## Requisitos

- Python 3.11+
- Dependencias: `pip install -r requirements.txt`

## Variables de entorno (`.env`)

```
LLM_PROVIDER=groq
GROQ_MODEL=openai/gpt-oss-120b
GROQ_API_KEY=tu_clave_groq
AGENT_NAME=Asistente de Tarifas 10TEL
AGENT_ROLE=asistente de operaciones de tarifas VoIP de 10TEL
```

El proveedor de LLM es intercambiable (`groq`, `claude`, `ollama`) vía `s6_llm_factory.py`.

## Correr en local

```bash
pip install -r requirements.txt
uvicorn main:app --port 8000
```

Abre http://localhost:8000 — interfaz de chat 10TEL. Docs de la API en `/docs`.

> **Importante**: cualquier cambio en el código Python requiere **reiniciar uvicorn**
> (`Ctrl+C` y volver a levantar); refrescar el navegador no basta.

---

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Interfaz de chat |
| POST | `/chat`, `/agent` | Conversar con el grafo de agentes |
| POST | `/procesar` | Procesar un PL de proveedor |
| POST | `/stats` | Analizar un Stats y comparar rutas |
| GET | `/descargar/{nombre}` | Descargar un archivo generado |
| GET | `/health` | Estado del servicio |

---

## Datos

Los datos viven en `data/02_base_tarifas/`. La base de consulta (`base_consulta.parquet`, ~22 MB)
es lo único necesario para las consultas, el routing, las anomalías y la comparación de rutas.
El procesamiento de PLs y la reconstrucción de la base usan los `dial_peer_*.csv` (varios GB,
**solo locales**, no se despliegan).

## Despliegue

Configurado para **Railway** (`railway.toml`, `Procfile`). Las funciones de consulta, anomalías
y análisis de rutas se despliegan con el `base_consulta.parquet`. El procesamiento de PLs queda
en local por el tamaño de los dial peers.

URL de producción: _(pendiente de desplegar)_
