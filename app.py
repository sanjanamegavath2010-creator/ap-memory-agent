import os, json, threading
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from hindsight_client import Hindsight

load_dotenv()
BANK = "ap-agent-ui"
llm = Groq(api_key=os.getenv("GROQ_API_KEY"))


def hs_call(method, **kwargs):
    out = {}

    def work():
        try:
            client = Hindsight(
                base_url="https://api.hindsight.ai",
                api_key=os.getenv("HINDSIGHT_API_KEY"),
            )
            out["v"] = getattr(client, method)(**kwargs)
        except Exception as e:
            out["e"] = e

    t = threading.Thread(target=work)
    t.start()
    t.join()
    if "e" in out:
        raise out["e"]
    return out.get("v")


suppliers = {s["supplier_id"]: s for s in json.load(open("suppliers.json"))}
invoices = {i["invoice_id"]: i for i in json.load(open("invoices.json"))}

st.title("Invoice Exception Agent")
use_memory = st.checkbox("Memory ON (Hindsight)", value=True)
inv_id = st.selectbox("Select invoice", list(invoices.keys()))
inv = invoices[inv_id]
s = suppliers[inv["supplier_id"]]
expected = s["unit_price"] * inv["quantity"]
diff = inv["billed_amount"] - expected

st.write(f"**Supplier:** {s['name']}")
st.write(f"**Expected:** ₹{expected} | **Billed:** ₹{inv['billed_amount']} | **Difference:** ₹{diff}")
st.write(f"**Note:** {inv['note']}")

if diff == 0:
    st.success("APPROVE: amount matches supplier price.")
else:
    memories = "Memory is OFF. No past decisions available."
    if use_memory:
        try:
            res = hs_call("recall", bank_id=BANK, query=f"{s['name']} extra charge {diff}")
            memories = "\n".join(f"- {m.text}" for m in res.results) or "No past memories yet."
        except Exception:
            memories = "No past memories yet."

    st.subheader("Memory used")
    st.code(memories[:1500])

    if st.button("Ask agent"):
        prompt = f"""You are an accounts payable assistant.
Supplier: {s['name']}. Expected: {expected}. Billed: {inv['billed_amount']}. Difference: {diff}.
Invoice note: {inv['note']}
Past manager decisions (memory): {memories}
Reply with one word APPROVE, FLAG or ESCALATE, then one short reason."""
        r = llm.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": prompt}],
        )
        st.session_state["answer"] = r.choices[0].message.content

    if "answer" in st.session_state:
        st.info(st.session_state["answer"])

    reason = st.text_input("Manager reason")
    c1, c2 = st.columns(2)
    for col, label, word in [(c1, "Approve", "approved"), (c2, "Reject", "rejected")]:
         if col.button(label):
            if not reason.strip():
                st.warning("Please enter a reason first.")
                st.stop()
            hs_call(
                "retain",
                bank_id=BANK,
                content=f"Invoice {inv_id} from {s['name']}: billed {inv['billed_amount']} vs expected {expected} (difference {diff}). Manager {word}. Reason: {reason}",
            )
            st.success(f"Saved to memory: {word}")