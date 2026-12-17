# Invoice Exception Agent

An accounts-payable assistant that compares supplier invoices with expected prices, flags exceptions, and remembers past manager decisions using Hindsight memory.

## What it does
- Compares each invoice against the supplier's expected price (suppliers.json, invoices.json).
- Recalls earlier manager decisions from Hindsight memory.
- Uses Groq to recommend APPROVE or FLAG.
- Lets a manager approve or reject with a reason in a Streamlit UI.

The agent only gives a recommendation. Final approval is always a human manager decision.

## Demo: memory changes the outcome
Example: Ramesh Snacks, 100 samosas, billed Rs 1,050 vs expected Rs 1,000 (difference Rs 50, note: rain delivery charge).

1. Select INV003 and click Ask agent. It is flagged, because a supplier note is not authorization.
2. Manager approves with reason "rain delivery charge". The decision is saved to memory.
3. Select INV006 (same supplier, same Rs 50 charge) with Memory OFF and click Ask agent. Result: FLAG.
4. Turn Memory ON and click Ask agent again. Result: APPROVE, based on the recalled manager decision.

## Tech stack
- Python
- Streamlit (UI)
- Groq (recommendations)
- Hindsight (manager-decision memory)
- python-dotenv (API keys)

## Setup
1. Clone the repo.
2. Install dependencies:

        pip install streamlit groq hindsight-client python-dotenv

3. Create a .env file in the project folder and add your Groq and Hindsight API keys, using the variable names that app.py reads. Never commit this file.
4. Run the app:

        python -m streamlit run app.py

## Files
- app.py: Streamlit app
- suppliers.json: supplier expected prices
- invoices.json: sample invoices (INV001-INV006)
- .gitignore: keeps .env out of the repo

## Notes
- Click Ask agent again after toggling Memory ON/OFF to get a fresh answer.
- Sample data is for demonstration only.
