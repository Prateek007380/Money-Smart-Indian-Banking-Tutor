"""Evaluate Module 3 RAG retrieval hit rate on 20 Indian banking literacy test questions."""

import json
from pathlib import Path
from rag_service import ingest_knowledge_base, retrieve_chunks

TEST_CASES = [
    ("Do I need to enter my UPI PIN to receive money?", "upi_safety"),
    ("Someone asked me to install AnyDesk for KYC update. Is it safe?", "upi_safety"),
    ("Within how many days should I report an unauthorized bank transaction for zero liability?", "fraud_reporting"),
    ("What is the national helpline number to report cyber financial fraud in India?", "fraud_reporting"),
    ("What is the maximum daily P2P transaction limit on UPI?", "upi_safety"),
    ("What is the per-transaction limit for UPI Lite?", "upi_safety"),
    ("How much of my bank deposit is insured by DICGC?", "deposit_insurance"),
    ("When was the DICGC deposit insurance limit increased to Rs 5 lakh?", "deposit_insurance"),
    ("Are fixed deposits and recurring deposits covered by DICGC?", "deposit_insurance"),
    ("Are inter-bank deposits covered by DICGC insurance?", "deposit_insurance"),
    ("Do banks charge a prepayment penalty on floating-rate home loans for individuals?", "loans_and_fees"),
    ("What is a Key Fact Statement (KFS) in digital lending?", "loans_and_fees"),
    ("Does a BSBDA basic savings account require a minimum balance?", "loans_and_fees"),
    ("Can banks charge compounding penal interest on overdue EMIs?", "loans_and_fees"),
    ("What are the charges for online NEFT from a savings account?", "loans_and_fees"),
    ("What does Opening Balance mean on a bank statement?", "statements_and_cheques"),
    ("What is the difference between Debit and Credit in a bank statement?", "statements_and_cheques"),
    ("What is an IFSC code and how many characters does it have?", "statements_and_cheques"),
    ("For how many months is an Indian cheque valid from its date?", "statements_and_cheques"),
    ("What does drawing two parallel lines on a cheque (Account Payee) do?", "statements_and_cheques"),
]


def run_evaluation(top_k: int = 5) -> dict:
    ingest_knowledge_base()
    hits = 0
    details = []
    for idx, (question, expected_cat) in enumerate(TEST_CASES, start=1):
        chunks = retrieve_chunks(question, top_k=top_k)
        categories = [c["category"] for c in chunks]
        hit = expected_cat in categories
        if hit:
            hits += 1
        details.append(
            {
                "id": idx,
                "question": question,
                "expected_category": expected_cat,
                "top_categories": categories,
                "hit": hit,
            }
        )
    hit_rate = round(hits / len(TEST_CASES), 4)
    report = {
        "total_questions": len(TEST_CASES),
        "top_k": top_k,
        "hits": hits,
        "retrieval_hit_rate": hit_rate,
        "details": details,
    }
    out_path = Path(__file__).resolve().parent / "eval_report.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Retrieval Hit Rate@{top_k}: {hits}/{len(TEST_CASES)} ({hit_rate * 100:.1f}%)")
    return report


if __name__ == "__main__":
    run_evaluation()
