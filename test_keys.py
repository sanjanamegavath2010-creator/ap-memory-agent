import os
from dotenv import load_dotenv

load_dotenv()

for name in ["GROQ_API_KEY", "HINDSIGHT_API_KEY"]:
    value = os.getenv(name)
    print(name, "FOUND" if value else "MISSING")