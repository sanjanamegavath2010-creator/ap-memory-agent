# ap-memory-agent
# Invoice Exception Agent

An accounts payable assistant that compares invoices with supplier prices and flags exceptions. It uses Hindsight to remember past manager decisions and Groq to recommend an action.

## How it works
1. Pick an invoice in the Streamlit app.
2. The agent compares the billed price with the supplier price.
3. With Memory ON, it recalls past manager decisions from Hindsight.
4. Groq recommends APPROVE or FLAG.
5. The manager approves or rejects with a reason, and the decision is saved to memory.

The agent only recommends. The manager makes the final decision.

## Setup
pip install streamlit groq hindsight-client python-dotenv

Create a `.env` file with your Groq and Hindsight API keys. Never commit this file.

## Run
python -m streamlit run app.py

## Demo
- INV003: Ramesh Snacks bills Rs 1,050 vs expected Rs 1,000. The agent flags it, and the manager approves it with the reason "rain delivery charge".
- INV006: the same surcharge appears again.
  - Memory OFF: the agent flags it.
  - Memory ON: the agent recalls the earlier approval and recommends APPROVE.