import sys
import os


# Add project root to Python path

ROOT_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.insert(0, ROOT_DIR)


from scanners_v75.ai.providers.ollama_provider import OllamaProvider



provider = OllamaProvider()


result = provider.generate(
    """
Return JSON:

{
"approved":true,
"confidence":90,
"risk":"LOW",
"summary":"test"
}
"""
)


print("\n========== OLLAMA TEST ==========")

print(result)

print("=================================")