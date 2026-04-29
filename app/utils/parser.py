import json
import re


def parse_llm_response(result):
    """
    Ekstrak teks balasan dari respons JSON LLM.
    Menangani markdown code block yang kadang disertakan LLM.
    """
    try:
        content = result.get("response") or result

        # Hapus markdown ``` jika ada
        content = re.sub(r"```json\s*|\s*```", "", str(content)).strip()

        return content

    except Exception as e:
        raise Exception(f"Failed to parse LLM response: {str(e)}")


def parse_shoe_json(result):
    """
    Parse respons LLM yang berformat JSON list sepatu.
    Digunakan saat generate rekomendasi terstruktur.
    """
    try:
        content = result.get("response") or result
        content = re.sub(r"```json\s*|\s*```", "", str(content)).strip()
        parsed  = json.loads(content)
        return parsed.get("recommendations", [])
    except Exception as e:
        raise Exception(f"Invalid JSON from LLM: {str(e)}")
