import base64
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv
from langfuse import get_client

load_dotenv()

client = OpenAI()


def encode_image_to_base64(image_path: str) -> str:
    """Convierte una imagen a base64."""
    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(f"No se encontró la imagen: {image_path}")

    if path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
        raise ValueError(f"Formato no soportado: {path.suffix}. Usa JPG o PNG.")

    with open(path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def parse_contract_image(image_path: str) -> str:
    """
    Recibe el path de una imagen de contrato,
    la envía a GPT-4o Vision y retorna el texto extraído.
    """
    base64_image = encode_image_to_base64(image_path)

    suffix = Path(image_path).suffix.lower()
    media_type = "image/png" if suffix == ".png" else "image/jpeg"

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{media_type};base64,{base64_image}"
                        }
                    },
                    {
                        "type": "text",
                        "text": (
                            "Eres un experto en análisis de documentos legales. "
                            "Extrae el texto completo de este contrato de forma fiel y precisa. "
                            "Respeta la estructura original: mantén los títulos de secciones, "
                            "numeración de cláusulas y formato de párrafos tal como aparecen. "
                            "No agregues interpretaciones ni comentarios. Solo extrae el texto."
                        )
                    }
                ]
            }
        ],
        max_tokens=4096
    )

    get_client().update_current_generation(
        model="gpt-4o",
        usage_details={
            "input": response.usage.prompt_tokens,
            "output": response.usage.completion_tokens,
        },
    )

    return response.choices[0].message.content