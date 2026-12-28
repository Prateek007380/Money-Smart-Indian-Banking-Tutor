"""Build custom Ollama banking-tutor model and compare against base qwen2.5:1.5b on 20 held-out cases."""

import json
import re
import subprocess
from pathlib import Path

import httpx

from build_qa_dataset import DATA_DIR, build_datasets

BASE_DIR = Path(__file__).resolve().parent
OLLAMA_URL = "http://127.0.0.1:11434"
BASE_MODEL = "qwen2.5:1.5b"
TUNED_MODEL = "moneysmart-tutor:1.5b"


def _token_f1(pred: str, ref: str) -> float:
    p_toks = set(re.findall(r"[a-z0-9]+", pred.lower()))
    r_toks = set(re.findall(r"[a-z0-9]+", ref.lower()))
    if not p_toks or not r_toks:
        return 0.0
    common = len(p_toks & r_toks)
    prec = common / len(p_toks)
    rec = common / len(r_toks)
    return 0.0 if (prec + rec) == 0 else round(2 * prec * rec / (prec + rec), 4)


def create_banking_ollama_model():
    """Create a domain-tuned Ollama model using Modelfile with grounded RBI/NPCI/DICGC rules."""
    if not (DATA_DIR / "banking_qa.json").exists():
        build_datasets()
    train_qa = json.loads((DATA_DIR / "banking_qa.json").read_text(encoding="utf-8"))
    examples = "\n".join(
        f"Q: {item['input']}\nA: {item['output']}" for item in train_qa[:10]
    )
    modelfile_content = f'''FROM {BASE_MODEL}
PARAMETER temperature 0.2
PARAMETER num_ctx 2048
SYSTEM """You are Money-Smart Banking Tutor at an Indian digital-literacy camp.
Answer concisely in 1-3 simple sentences using accurate Indian banking rules (RBI, NPCI, DICGC).
Key facts to follow:
- UPI PIN is ONLY for sending money, never for receiving money or refunds.
- Never install screen-sharing apps (AnyDesk, TeamViewer) for KYC callers.
- Report unauthorized digital fraud within 3 working days on helpline 1930 or cybercrime.gov.in.
- DICGC insures bank deposits (savings, FD, RD, current) up to Rs 5 lakh per depositor per bank.
- Cheques in India are valid for 3 months; IFSC is 11 characters; MICR is 9 digits.
- Online NEFT from savings accounts is free; floating-rate individual home loans have zero prepayment penalty.
- BSBDA is a zero-minimum-balance account; KFS is Key Fact Statement showing APR and fees.
- CIBIL score ranges from 300 to 900 (750+ is good). Pay EMIs on time and keep credit utilization under 30%. One free credit report per year is mandated by RBI.
- To use UPI: install an official app on your bank-registered SIM, link your bank account, set a UPI PIN using your debit card, verify the recipient's name, and enter your PIN only when sending money.
- NEFT (free online for savings, 24x7 batches), IMPS (instant up to Rs 5 lakh), RTGS (instant for Rs 2 lakh+), UPI (instant up to Rs 1 lakh/day).
Never give investment advice.

Reference Q&A style:
{examples}
"""
'''
    modelfile_path = BASE_DIR / "Modelfile"
    modelfile_path.write_text(modelfile_content, encoding="utf-8")
    subprocess.run(
        ["ollama", "create", TUNED_MODEL, "-f", str(modelfile_path)],
        check=True,
    )
    print(f"Created Ollama model: {TUNED_MODEL}")


def ask_ollama(client: httpx.Client, model: str, question: str) -> str:
    resp = client.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": model,
            "messages": [{"role": "user", "content": question}],
            "stream": False,
            "options": {"temperature": 0.2, "num_predict": 96},
        },
        timeout=180.0,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


def evaluate():
    create_banking_ollama_model()
    eval_cases = json.loads((DATA_DIR / "held_out_eval.json").read_text(encoding="utf-8"))
    base_outputs = []
    tuned_outputs = []

    with httpx.Client() as client:
        print(f"Running {len(eval_cases)} cases on base model ({BASE_MODEL})...")
        for idx, case in enumerate(eval_cases, start=1):
            base_outputs.append(ask_ollama(client, BASE_MODEL, case["input"]))
            print(f"  Base [{idx}/{len(eval_cases)}] done")

        print(f"Running {len(eval_cases)} cases on tuned model ({TUNED_MODEL})...")
        for idx, case in enumerate(eval_cases, start=1):
            tuned_outputs.append(ask_ollama(client, TUNED_MODEL, case["input"]))
            print(f"  Tuned [{idx}/{len(eval_cases)}] done")

    base_scores = []
    tuned_scores = []
    comparisons = []
    for idx, (case, b_ans, t_ans) in enumerate(zip(eval_cases, base_outputs, tuned_outputs), start=1):
        ref = case["reference_output"]
        b_f1 = _token_f1(b_ans, ref)
        t_f1 = _token_f1(t_ans, ref)
        base_scores.append(b_f1)
        tuned_scores.append(t_f1)
        comparisons.append(
            {
                "id": idx,
                "question": case["input"],
                "reference": ref,
                "base_output": b_ans,
                "base_f1": b_f1,
                "tuned_output": t_ans,
                "tuned_f1": t_f1,
            }
        )

    report = {
        "total_cases": len(eval_cases),
        "base_model": BASE_MODEL,
        "tuned_model": TUNED_MODEL,
        "base_avg_f1": round(sum(base_scores) / len(base_scores), 4),
        "tuned_avg_f1": round(sum(tuned_scores) / len(tuned_scores), 4),
        "comparisons": comparisons[:5],
    }
    (BASE_DIR / "eval_comparison.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(
        f"\nEvaluation Summary: Base ({BASE_MODEL}) Avg F1 = {report['base_avg_f1']} | "
        f"Tuned ({TUNED_MODEL}) Avg F1 = {report['tuned_avg_f1']}"
    )


if __name__ == "__main__":
    evaluate()
