import sys
import json
import warnings
warnings.filterwarnings("ignore", category=Warning, module="urllib3")
from dotenv import load_dotenv
from langfuse import observe, Langfuse

from image_parser import parse_contract_image
from agents.contextualization_agent import run_contextualization_agent
from agents.extraction_agent import run_extraction_agent
from models import ContractChangeOutput

load_dotenv()

langfuse = Langfuse()


@observe(name="parse_original_contract", as_type="generation")
def step_parse_original(original_path: str) -> str:
    return parse_contract_image(original_path)


@observe(name="parse_amendment_contract", as_type="generation")
def step_parse_amendment(amendment_path: str) -> str:
    return parse_contract_image(amendment_path)


@observe(name="contextualization_agent")
def step_contextualize(original_text: str, amendment_text: str) -> str:
    return run_contextualization_agent(original_text, amendment_text)


@observe(name="extraction_agent")
def step_extract(original_text: str, amendment_text: str, contextual_map: str) -> dict:
    return run_extraction_agent(original_text, amendment_text, contextual_map)


@observe(name="contract-analysis")
def run_pipeline(original_path: str, amendment_path: str) -> ContractChangeOutput:

    # ── Paso 1: Parsing del contrato original ──────────────────────────
    print("📄 Extrayendo texto del contrato original...")
    original_text = step_parse_original(original_path)

    # ── Paso 2: Parsing de la adenda ───────────────────────────────────
    print("📄 Extrayendo texto de la adenda...")
    amendment_text = step_parse_amendment(amendment_path)

    # ── Paso 3: Agente 1 - Contextualización ──────────────────────────
    print("🧠 Agente 1: construyendo mapa contextual...")
    contextual_map = step_contextualize(original_text, amendment_text)

    # ── Paso 4: Agente 2 - Extracción de cambios ──────────────────────
    print("🔍 Agente 2: extrayendo cambios...")
    raw_output = step_extract(original_text, amendment_text, contextual_map)

    # ── Paso 5: Validación con Pydantic ───────────────────────────────
    print("✅ Validando output con Pydantic...")
    try:
        validated_output = ContractChangeOutput.model_validate(raw_output)
    except Exception as e:
        raise ValueError(f"Error de validación Pydantic: {e}")

    langfuse.flush()
    return validated_output


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python main.py <path_contrato_original> <path_adenda>")
        print("Ejemplo: python main.py ../data/test_contracts/par1_original.png ../data/test_contracts/par1_adenda.png")
        sys.exit(1)

    original_path = sys.argv[1]
    amendment_path = sys.argv[2]

    print("\n🚀 Iniciando pipeline de análisis de contratos...\n")

    try:
        result = run_pipeline(original_path, amendment_path)
        print("\n📊 RESULTADO FINAL:")
        print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))

    except FileNotFoundError as e:
        print(f"\n❌ Archivo no encontrado: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"\n❌ Error de validación: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        sys.exit(1)