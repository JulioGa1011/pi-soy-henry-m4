import json
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage
from dotenv import load_dotenv
from langfuse.langchain import CallbackHandler

load_dotenv()

SYSTEM_PROMPT = """Eres un Auditor Legal experto en identificación de cambios contractuales.

Tu única responsabilidad es identificar, aislar y describir con precisión cada cambio 
introducido por una adenda respecto al contrato original.

Para cada cambio encontrado debes clasificarlo como:
- ADICIÓN: contenido nuevo que no existía en el original
- ELIMINACIÓN: contenido del original que fue removido
- MODIFICACIÓN: contenido que existía pero fue alterado

Tu respuesta debe ser ÚNICAMENTE un JSON válido con exactamente esta estructura:
{
    "sections_changed": ["lista de secciones o cláusulas modificadas"],
    "topics_touched": ["lista de categorías legales o comerciales afectadas"],
    "summary_of_the_change": "descripción detallada y precisa de todos los cambios"
}

IMPORTANTE:
- No agregues texto fuera del JSON.
- No uses markdown ni bloques de código.
- El JSON debe ser parseable directamente.
- Sé exhaustivo: no omitas ningún cambio identificado.
- Basa tu análisis en el mapa contextual proporcionado."""


def run_extraction_agent(
    original_text: str,
    amendment_text: str,
    contextual_map: str
) -> dict:
    """
    Recibe los textos originales y el mapa contextual del Agente 1.
    Retorna un diccionario con los cambios identificados y validados.
    """
    llm = ChatOpenAI(model="gpt-4o", temperature=0)

    langfuse_handler = CallbackHandler()

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"""Usando el mapa contextual como guía, identifica todos los cambios.

## MAPA CONTEXTUAL (del Agente 1):
{contextual_map}

## CONTRATO ORIGINAL:
{original_text}

## ADENDA / ENMIENDA:
{amendment_text}

Responde ÚNICAMENTE con el JSON solicitado.""")
    ]

    response = llm.invoke(messages, config={"callbacks": [langfuse_handler]})

    raw = response.content.strip()

    # Limpiar posibles bloques markdown que el modelo agregue
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    return json.loads(raw)