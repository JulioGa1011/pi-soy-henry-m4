# 🔍 Contract Analysis Agent

Sistema multi-agente autónomo para comparación de contratos legales, potenciado por GPT-4o Vision y LangChain.

---

## 📋 Descripción

Este sistema recibe imágenes escaneadas de un contrato original y su adenda, extrae el texto usando visión multimodal (GPT-4o), y lo procesa a través de dos agentes especializados para identificar y resumir todos los cambios legales. El resultado es un JSON estructurado y validado por Pydantic, con trazabilidad completa en Langfuse.

---

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────────────────┐
│                     main.py (Pipeline)                  │
│                                                         │
│  [Imagen Original] ──► parse_contract_image()           │
│  [Imagen Adenda]   ──► parse_contract_image()           │
│                              │                          │
│                              ▼                          │
│                  ┌─────────────────────┐                │
│                  │  Agente 1           │                │
│                  │  Contextualización  │                │
│                  │  (mapa estructural) │                │
│                  └─────────┬───────────┘                │
│                            │                            │
│                            ▼                            │
│                  ┌─────────────────────┐                │
│                  │  Agente 2           │                │
│                  │  Extracción         │                │
│                  │  (cambios JSON)     │                │
│                  └─────────┬───────────┘                │
│                            │                            │
│                            ▼                            │
│                  ┌─────────────────────┐                │
│                  │  Validación         │                │
│                  │  Pydantic           │                │
│                  └─────────┬───────────┘                │
│                            │                            │
│                            ▼                            │
│                  ContractChangeOutput (JSON)             │
└─────────────────────────────────────────────────────────┘
                             │
                             ▼
                    Langfuse Dashboard
              (trazabilidad completa del pipeline)
```

---

## 📁 Estructura del repositorio

```
contract-analysis/
├── src/
│   ├── main.py                          # Entry point del pipeline
│   ├── image_parser.py                  # Parsing multimodal con GPT-4o Vision
│   ├── models.py                        # Modelos Pydantic de validación
│   └── agents/
│       ├── contextualization_agent.py   # Agente 1: análisis estructural
│       └── extraction_agent.py          # Agente 2: extracción de cambios
├── data/
│   └── test_contracts/
│       ├── par1_original.png            # Contrato de servicios original
│       ├── par1_adenda.png              # Adenda con cambios simples
│       ├── par2_original.png            # NDA original
│       ├── par2_adenda.png              # Adenda con cambios complejos
│       └── README.md                    # Descripción de los casos de prueba
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Stack técnico

| Tecnología | Uso |
|---|---|
| **GPT-4o Vision** | Extracción de texto de imágenes de contratos |
| **LangChain** | Orquestación e implementación de los agentes |
| **Pydantic** | Validación y estructura del output final |
| **Langfuse** | Observabilidad y trazabilidad del pipeline |
| **Python + python-dotenv** | Lenguaje base y manejo de variables de entorno |

---

## 🚀 Setup e instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/contract-analysis.git
cd contract-analysis
```

### 2. Crear y activar el entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copia el archivo de ejemplo y completa tus credenciales:

```bash
cp .env.example .env
```

Edita `.env` con tus keys:

```
OPENAI_API_KEY=tu-key-aqui
LANGFUSE_PUBLIC_KEY=pk-lf-xxx
LANGFUSE_SECRET_KEY=sk-lf-xxx
LANGFUSE_HOST=https://cloud.langfuse.com
```

### 5. Crear cuenta en Langfuse

1. Regístrate en [cloud.langfuse.com](https://cloud.langfuse.com)
2. Crea un nuevo proyecto
3. Ve a **Settings → API Keys** y copia tus keys al `.env`

---

## ▶️ Uso

Ejecutar el pipeline con dos imágenes desde la carpeta `src/`:

```bash
cd src
python main.py ../data/test_contracts/par1_original.png ../data/test_contracts/par1_adenda.png
```

### Salida esperada

```
🚀 Iniciando pipeline de análisis de contratos...

📄 Extrayendo texto del contrato original...
📄 Extrayendo texto de la adenda...
🧠 Agente 1: construyendo mapa contextual...
🔍 Agente 2: extrayendo cambios...
✅ Validando output con Pydantic...

📊 RESULTADO FINAL:
{
  "sections_changed": [
    "Cláusula 2 - Monto y Forma de Pago",
    "Cláusula 3 - Vigencia"
  ],
  "topics_touched": [
    "Monto mensual",
    "Fecha de vencimiento",
    "Vigencia contractual"
  ],
  "summary_of_the_change": "La adenda modifica dos cláusulas del contrato original..."
}
```

---

## 🧪 Casos de prueba

### Par 1 — Cambios simples (Contrato de Servicios)

| Archivo | Descripción |
|---|---|
| `par1_original.png` | Contrato SVC-2024-001: monto $45,000 MXN, vigencia hasta dic 2024 |
| `par1_adenda.png` | Adenda A1: monto sube a $58,000 MXN, vigencia se extiende a jun 2025 |

Cambios esperados: modificación de monto mensual y fecha de vencimiento.

### Par 2 — Cambios complejos (NDA)

| Archivo | Descripción |
|---|---|
| `par2_original.png` | NDA CONF-2024-007: alcance solo México, con restricción de uso competitivo |
| `par2_adenda.png` | Adenda A1: nueva cláusula de penalización, alcance ampliado a 4 países, eliminación de restricción de uso |

Cambios esperados: adición de cláusula, modificación de alcance territorial y eliminación de cláusula.

---

## 📊 Trazabilidad en Langfuse

El pipeline genera automáticamente una traza jerárquica en Langfuse:

```
contract-analysis  (traza raíz)
├── parse_original_contract    → texto extraído del contrato original
├── parse_amendment_contract   → texto extraído de la adenda
├── contextualization_agent    → mapa estructural comparado
└── extraction_agent           → JSON con cambios identificados
```

Puedes visualizar latencia, tokens consumidos y el input/output de cada etapa en tu dashboard de [cloud.langfuse.com](https://cloud.langfuse.com).

---

## 🧩 Decisiones técnicas

**¿Por qué dos agentes separados?**
Separar contextualización de extracción reduce alucinaciones. El Agente 1 construye un mapa estructural que permite al Agente 2 enfocarse exclusivamente en identificar cambios con mayor precisión, sin distracciones sobre la estructura del documento.

**¿Por qué `temperature=0`?**
Los contratos legales requieren precisión máxima. Con temperatura 0, el modelo es determinístico y consistente entre ejecuciones, lo cual es crítico para entornos de producción.

**¿Por qué Pydantic para validación?**
Pydantic garantiza que el output del Agente 2 cumpla estrictamente el esquema requerido antes de ser entregado. Cualquier campo faltante o tipo incorrecto lanza una excepción controlada, lo que hace el sistema confiable para integración con otros sistemas.

**¿Por qué Langfuse?**
Langfuse permite auditar cada paso del pipeline (inputs, outputs, latencia, tokens), lo cual es esencial para debugging y para garantizar la integridad del proceso en producción.

---

## 📦 Dependencias

```
openai
langchain
langchain-openai
pydantic
langfuse
python-dotenv
```

Versiones fijadas en `requirements.txt`.

---

## 🔑 Variables de entorno requeridas

| Variable | Descripción |
|---|---|
| `OPENAI_API_KEY` | API key de OpenAI |
| `LANGFUSE_PUBLIC_KEY` | Public key del proyecto en Langfuse |
| `LANGFUSE_SECRET_KEY` | Secret key del proyecto en Langfuse |
| `LANGFUSE_HOST` | Host de Langfuse (por defecto: https://cloud.langfuse.com) |