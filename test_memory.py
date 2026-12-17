import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

client = Hindsight(
    base_url="https://api.hindsight.ai",
    api_key=os.getenv("HINDSIGHT_API_KEY"),
)

client.retain(
    bank_id="ap-agent-test",
    content="Ramesh Snacks charged Rs 50 extra as rain delivery charge on 100 samosas. Manager approved it.",
)

result = client.recall(
    bank_id="ap-agent-test",
    query="Ramesh Snacks extra charge",
)
print(result)