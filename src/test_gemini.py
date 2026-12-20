
from agent.gemini_client import generate_ai_response

prompt = """
You are an AI recruitment assistant.

Explain briefly what information you can extract
from a job advertisement.

Return a short answer with 4 bullet points.
"""

try:
    result = generate_ai_response(prompt)

    print("\nGEMINI CONNECTION SUCCESSFUL")
    print("-" * 50)
    print(result)

except Exception as error:
    print("\nGEMINI CONNECTION FAILED")
    print(error)
