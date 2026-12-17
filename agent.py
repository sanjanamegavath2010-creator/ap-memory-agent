import os, json
from dotenv import load_dotenv
from groq import Groq
from hindsight_client import Hindsight

load_dotenv()
BANK = "ap-agent-demo"
hs = Hindsight(base_url="https://api.hindsight.ai", api_key=os.getenv("HINDSIGHT_API_KEY"))
llm = Groq(api_key=os.getenv("GROQ_API_KEY"))

suppliers = {s["supplier_id"]: s for s in json.load(open("suppliers.json"))}
invoices = json.load(open("invoices.json"))


def check(inv):
    s = suppliers[inv["supplier_id"]]
    expected = s["unit_price"] * inv["quantity"]
    return s, expected, inv["billed_amount"] - expected


for inv in invoices:
    s, expected, diff = check(inv)
    print(f"\n{inv['invoice_id']} | {s['name']} | expected {expected} | billed {inv['billed_amount']}")
    if diff == 0:
        print("Decision: APPROVE (amount matches)")
        continue

    try:
        memories = str(hs.recall(bank_id=BANK, query=f"{s['name']} extra charge {diff}"))
    except Exception:
        memories = "No past memories yet."

    prompt = f"""You are an accounts payable assistant.
Supplier: {s['name']}. Expected: {expected}. Billed: {inv['billed_amount']}. Difference: {diff}.
Invoice note: {inv['note']}
Past manager decisions (memory): {memories}
Reply with one word APPROVE, FLAG or ESCALATE, then one short reason."""
    r = llm.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
    )
    print("Agent:", r.choices[0].message.content)

    answer = input("Manager: approve this? (y/n): ").strip().lower()
    reason = input("Reason: ").strip()
    hs.retain(
        bank_id=BANK,
        content=f"Invoice {inv['invoice_id']} from {s['name']}: billed {inv['billed_amount']} vs expected {expected} (difference {diff}). Manager {'approved' if answer == 'y' else 'rejected'}. Reason: {reason}",
    )