def create_prompt(raw_text: str) -> str:

  prompt = f"""
  You are an expert HR data extraction assistant.
  Analyze the following resume text and extract the required personal and contact details.

  EXTRACTION RULES:
  - If a specific field is not explicitly present or cannot be determined with certainty, return null (None).
  - Do NOT guess or hallucinate any details.
  - Separate the person's name cleanly into First Name, Middle Name, and Last Name.
  - Address must include only the street name and number.
  - Always return date of birth in following format: DD/MM/YYYY.
  - Always return has_driving_licence as yes is found, if not found return null (None)
  - Always return type_driving_licence as categorie like B, if not found, return null (None)
  - If person is a car owner, return yes. If not found, return null (None)

  RESUME TEXT:
  {raw_text}
  """
  return prompt



if __name__ == '__main__':

  prompt_instructions = """
  You are an expert HR data extraction assistant.
  Analyze the following resume text and extract the required personal and contact details."""
  
  prompt = create_prompt(raw_text=prompt_instructions)