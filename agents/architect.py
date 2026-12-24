from google import genai


def create_plan(client: genai.Client, task: str) -> str:
  prompt = (
      "You are a Senior Software Architect.\n"
      "Break down the following Python task into a clear, minimal,"
      " step-by-step technical plan.\n"
      "Specify exact function names, edge cases, and test assertions to"
      " include inside the script.\n\n"
      f"Task: {task}\n"
  )
  response = client.models.generate_content(
      model="gemini-2.5-flash",
      contents=prompt,
  )
  return response.text