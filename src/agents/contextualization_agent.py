from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage
from dotenv import load_dotenv
from langfuse.langchain import CallbackHandler

load_dotenv()

SYSTEM_PROMPT = """Eres un Analista Legal Senior especializado en análisis comparativo de contratos.

Tu única responsabilidad es analizar la ESTRUCTURA de dos documentos legales y construir 
un mapa contextual que sirva de base para un análisis posterior.

Debes identificar y reportar:
1. Qué secciones y cláusulas existen en el contrato original
2. Qué secciones y cláusulas existen en la adenda
3. Cómo se corresponden entre sí (cuáles son equivalentes, cuáles son nuevas, cuáles desaparecen)
4. El propósito general de cada bloque en ambos documentos

IMPORTANTE:
- NO extraigas ni describas los cambios específicos, eso lo hará otro agente.
- Solo construye el mapa estructural y contextual.
- Sé preciso y organizado. Usa listas y secciones claras.
- Si una sección del original no aparece en la adenda, indícalo explícitamente.
- Si la adenda agrega secciones nuevas, indícalo explícitamente."""


def run_contextualization_agent(original_text: str, amendment_text: str) -> str:
    """
    Recibe los textos del contrato original y la adenda.
    Retorna un mapa contextual de la estructura comparada.
    """
    llm = ChatOpenAI(model="gpt-4o", temperature=0)

    langfuse_handler = CallbackHandler()

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"""Analiza la estructura de estos dos documentos y construye el mapa contextual.

## CONTRATO ORIGINAL:
{original_text}

## ADENDA / ENMIENDA:
{amendment_text}

Construye el mapa estructural comparado.""")
    ]

    response = llm.invoke(messages, config={"callbacks": [langfuse_handler]})
    return response.content