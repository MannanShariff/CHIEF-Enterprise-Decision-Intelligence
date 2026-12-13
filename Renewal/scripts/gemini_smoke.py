"""One synthetic Gemini smoke call. Never prints credentials or source data."""
import json
import sys
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from product_ai import settings  # noqa: E402


def main():
    config = settings()
    key = config.get('GEMINI_API_KEY', '')
    if not key:
        print(json.dumps({'ok': False, 'category': 'missing_key'}))
        return 1
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=15000))
        models = list(client.models.list())
        available = {m.name.removeprefix('models/'): m for m in models
                     if 'generateContent' in (m.supported_actions or [])}
        preferred = [config.get('GEMINI_MODEL', ''), 'gemini-3.5-flash-lite',
                     'gemini-2.5-flash-lite', 'gemini-2.5-flash']
        model = next((name for name in preferred if name in available), None)
        if model is None:
            print(json.dumps({'ok': False, 'category': 'no_supported_flash_model',
                              'flash_candidates': [n for n in available if 'flash' in n][:10]}))
            return 1
        start = perf_counter()
        response = client.models.generate_content(
            model=model, contents='For a fictional training demo, reply with exactly: Synthetic check passed.',
            config=types.GenerateContentConfig(temperature=0, max_output_tokens=30))
        elapsed = round((perf_counter() - start) * 1000)
        parsed = (response.text or '').strip()
        usage = response.usage_metadata
        print(json.dumps({'ok': bool(parsed), 'model': model, 'latency_ms': elapsed,
                          'parsed_response': parsed[:120],
                          'input_tokens': getattr(usage, 'prompt_token_count', None),
                          'output_tokens': getattr(usage, 'candidates_token_count', None),
                          'api_calls': 1}))
        return 0 if parsed else 1
    except Exception as exc:
        message = str(exc).replace(key, '[redacted]')
        print(json.dumps({'ok': False, 'category': type(exc).__name__, 'error': message[:400]}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
