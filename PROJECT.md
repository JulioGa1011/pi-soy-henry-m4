# project.md — Contract Analysis Agent

## Descripción general

Sistema multi-agente autónomo desarrollado en Python para comparación de contratos legales. Recibe imágenes escaneadas de un contrato original y su adenda, extrae el texto utilizando visión multimodal (GPT-4o Vision), y lo procesa a través de dos agentes especializados orquestados con LangChain para identificar, clasificar y resumir los cambios legales introducidos. El resultado es un JSON estructurado y validado por Pydantic, con trazabilidad completa del pipeline registrada en Langfuse.

---

## Contexto del proyecto

El sistema simula un entorno real de una empresa de tecnología legal (LegalMove) donde el equipo de Compliance dedica más de 40 horas semanales a comparar contratos manualmente. Este proyecto automatiza ese proceso mediante IA, reduciendo errores humanos y eliminando el cuello de botella operativo.

---

## Stack técnico

| Tecnología | Versión | Rol en el proyecto |
|---|---|---|
| Python | 3.9+ | Lenguaje base |
| OpenAI GPT-4o | Vision API | Extracción de texto de imágenes de contratos |
| LangChain | Latest | Orquestación e implementación de los agentes |
| langchain-openai | Latest | Integración de LangChain con OpenAI |
| Pydantic | v2 | Validación y estructura del output final |
| Langfuse | v3.7 | Observabilidad y trazabilidad del pipeline |
| python-dotenv | Latest | Manejo seguro de variables de entorno |

---

## Arquitectura del sistema

El pipeline se compone de 5 etapas secuenciales:

### Etapa 1 — Parsing multimodal (`image_parser.py`)
- Recibe el path de una imagen (JPG/PNG)
- Codifica la imagen en base64
- Realiza una llamada a la API de GPT-4o con capacidad multimodal
- El prompt instruye al modelo a extraer el texto completo respetando jerarquías (títulos, cláusulas, numeración)
- Se ejecuta dos veces: una para el contrato original y otra para la adenda

### Etapa 2 — Agente 1: Contextualización (`agents/contextualization_agent.py`)
- Recibe los dos textos extraídos en la etapa anterior
- Su responsabilidad exclusiva es construir un **mapa estructural comparado**: qué secciones existen en cada documento, cómo se corresponden, qué es nuevo y qué desaparece
- No extrae cambios ni los describe — solo construye el contexto para el Agente 2
- Usa `temperature=0` para máxima consistencia
- Retorna texto estructurado (no JSON)

### Etapa 3 — Agente 2: Extracción (`agents/extraction_agent.py`)
- Recibe los dos textos originales más el mapa contextual del Agente 1
- Su responsabilidad exclusiva es identificar, clasificar y describir cada cambio (adición, eliminación, modificación)
- El system prompt le exige responder únicamente con JSON válido, sin texto adicional
- Incluye limpieza defensiva de bloques markdown que el modelo pueda agregar
- Retorna un `dict` listo para validación Pydantic

### Etapa 4 — Validación Pydantic (`models.py`)
- Define el modelo `ContractChangeOutput` con tres campos obligatorios:
  - `sections_changed: List[str]` — secciones modificadas
  - `topics_touched: List[str]` — categorías legales o comerciales afectadas
  - `summary_of_the_change: str` — descripción detallada de los cambios
- Valida el output del Agente 2 usando `model_validate()`
- Lanza excepciones controladas si el schema no se cumple

### Etapa 5 — Trazabilidad Langfuse (`main.py`)
- Usa el decorador `@observe` de Langfuse v3 para instrumentar cada función del pipeline
- Genera una traza jerárquica automática con la siguiente estructura:
  ```
  contract-analysis
  ├── parse_original_contract
  ├── parse_amendment_contract
  ├── contextualization_agent
  └── extraction_agent
  ```
- Registra inputs, outputs y latencia de cada etapa en el dashboard de Langfuse

---

## Estructura de archivos

```
contract-analysis/
├── src/
│   ├── main.py                          # Entry point y orquestador del pipeline
│   ├── image_parser.py                  # Parsing multimodal con GPT-4o Vision
│   ├── models.py                        # Modelo Pydantic ContractChangeOutput
│   └── agents/
│       ├── contextualization_agent.py   # Agente 1: análisis estructural
│       └── extraction_agent.py          # Agente 2: extracción de cambios
├── data/
│   └── test_contracts/
│       ├── par1_original.png            # Contrato de servicios original
│       ├── par1_adenda.png              # Adenda con cambios simples (monto y fecha)
│       ├── par2_original.png            # NDA original
│       └── par2_adenda.png              # Adenda con cambios complejos
├── requirements.txt
├── .env.example
├── README.md
└── PROJECT.md
```

---

## Variables de entorno requeridas

```
OPENAI_API_KEY=tu-key-aqui
LANGFUSE_PUBLIC_KEY=pk-lf-xxx
LANGFUSE_SECRET_KEY=sk-lf-xxx
LANGFUSE_HOST=https://cloud.langfuse.com
```

---

## Casos de prueba

### Par 1 — Cambios simples (Contrato de Servicios SVC-2024-001)
Empresa proveedora: TechSolutions S.A. de C.V. / Cliente: Corporativo Norteño S.A. de C.V.
- Cambio en Cláusula 2: monto mensual de $45,000 MXN a $58,000 MXN
- Cambio en Cláusula 3: fecha de vencimiento de dic 2024 a jun 2025

### Par 2 — Cambios complejos (NDA CONF-2024-007)
Parte divulgante: InnovaGroup S.A. de C.V. / Parte receptora: DataPartners S.A. de C.V.
- Adición: nueva cláusula de penalización por incumplimiento ($500,000 MXN por evento)
- Modificación en Cláusula 3: alcance territorial ampliado de México a 4 países (México, Guatemala, Colombia, Chile)
- Eliminación: Cláusula 4 de restricciones de uso competitivo

---
