"""Synthetic Indian Banking FAQ & Consumer-Education Dataset Builder for Module 2.

Source: Synthetic Indian Banking Education Corpus authored from public RBI/NPCI/DICGC concepts.
Licence: MIT (educational synthetic dataset).
"""

import json
import random
from pathlib import Path

PRODUCTS = [
    "savings_account",
    "loans_emi",
    "upi_safety",
    "cheques_statements",
    "deposit_insurance",
]

SEED_SAMPLES = [
    # savings_account
    ("What is a BSBDA zero balance savings account?", "savings_account",
     "Asha opened a zero-balance BSBDA account at her local bank branch with Aadhaar e-KYC and pays no minimum balance fee.",
     "BSBDA offers basic savings without minimum balance penalties.",
     "BSBDA stands for Basic Savings Bank Deposit Account. It requires zero minimum balance, allows four free withdrawals a month, and earns regular savings interest."),
    ("How much minimum balance is required in a regular savings account?", "savings_account",
     "Rohan checked his passbook and noticed his urban branch requires a Rs 3,000 monthly average balance to avoid penalty.",
     "Regular savings accounts require a monthly average balance or charge proportionate fees.",
     "Regular savings accounts require maintaining a Monthly Average Balance. Banks must give one month prior notice before charging a proportionate shortfall fee."),
    ("How is savings account interest calculated in India?", "savings_account",
     "Priya keeps Rs 25,000 in her savings account and earns daily-product interest credited every quarter.",
     "Savings interest is calculated on daily closing balance and credited quarterly.",
     "Under RBI rules, savings account interest is computed on the daily closing balance and credited to the account at quarterly intervals."),
    ("Are online NEFT transfers free for savings account holders?", "savings_account",
     "Kiran transferred Rs 15,000 to his parents via mobile banking NEFT with zero transaction fee.",
     "Online NEFT from savings accounts has zero bank charges under RBI rules.",
     "RBI mandated that banks shall not levy any charges on savings bank account holders for online NEFT transactions via internet or mobile banking."),
    # loans_emi
    ("What happens if I miss my monthly loan EMI?", "loans_emi",
     "Suresh missed his bike loan EMI due to low balance and paid a bounce charge plus overdue penal charge.",
     "Missing an EMI triggers bounce charges, penal charges, and lowers credit score.",
     "Missing an EMI causes NACH bounce fees, non-compounding penal charges on the overdue amount, and negatively affects your CIBIL credit score."),
    ("Is there a prepayment penalty on floating-rate home loans?", "loans_emi",
     "Anita prepaid Rs 1,00,000 toward her floating-rate home loan without paying any foreclosure penalty.",
     "Individual floating-rate loans carry zero prepayment or foreclosure penalty.",
     "Banks and NBFCs cannot charge foreclosure or prepayment penalties on floating-rate term loans sanctioned to individual borrowers."),
    ("What is a Key Fact Statement before taking a loan?", "loans_emi",
     "Vikram reviewed the Key Fact Statement showing the 14 percent APR and processing fee before signing his personal loan.",
     "KFS discloses APR, all fees, and loan terms clearly before signing.",
     "A Key Fact Statement is a mandatory standardized summary showing the Annual Percentage Rate, processing fees, and recovery terms before loan execution."),
    ("What is a CIBIL score and what is considered a good score?", "loans_emi",
     "Ananya paid all her EMIs on time and maintained a CIBIL score of 780, helping her qualify for a lower home loan interest rate.",
     "A CIBIL score ranges from 300 to 900, and 750 or above is considered good.",
     "A CIBIL score is a 3-digit credit score from 300 to 900. Paying EMIs on time and keeping credit utilization under 30 percent helps maintain a score above 750."),
    ("What is the difference between fixed and floating interest rates?", "loans_emi",
     "Meena chose a repo-linked floating loan whose EMI adjusts when the RBI changes the policy repo rate.",
     "Fixed rates stay constant while floating rates move with external benchmarks.",
     "Fixed interest rates remain constant for the agreed tenure, whereas floating rates are linked to external benchmarks like the RBI repo rate."),
    # upi_safety
    ("How do I set up and use UPI for the first time?", "upi_safety",
     "Ritu linked her bank-registered mobile number in BHIM, set her UPI PIN with her debit card, and verified the shopkeeper's name before paying.",
     "Link your registered mobile, set a UPI PIN, and verify the receiver name before paying.",
     "To use UPI, install an official UPI app on your bank-registered SIM, link your bank account, create a UPI PIN via debit card or Aadhaar, and verify the recipient name before confirming."),
    ("Do I need to enter my UPI PIN to receive money?", "upi_safety",
     "Deepak declined a fake QR code because he knew UPI PIN is only for sending money, never for receiving.",
     "Never enter your UPI PIN or scan a QR code to receive money.",
     "UPI PIN is required strictly to debit money from your account. Receiving money never requires entering a PIN or approving a collect request."),
    ("Should I install AnyDesk if a caller claims to be from my bank?", "upi_safety",
     "Sunita hung up immediately when a fraudster asked her to install AnyDesk for KYC verification.",
     "Never install screen-sharing apps for unknown callers claiming to be bank staff.",
     "Remote-access apps let fraudsters view OTPs and UPI screens. Banks never ask customers to install AnyDesk or TeamViewer for KYC."),
    ("Where should I report a UPI fraud in India?", "upi_safety",
     "Arjun called helpline 1930 within 20 minutes of an unauthorized UPI debit and froze the transaction.",
     "Report cyber financial fraud immediately on helpline 1930 or cybercrime.gov.in.",
     "Report unauthorized digital transactions immediately to your bank and call National Cyber Crime Helpline 1930 to qualify for RBI zero-liability protection."),
    ("What is UPI Lite and what is its transaction limit?", "upi_safety",
     "Neha paid Rs 120 for groceries in two seconds using UPI Lite without entering her UPI PIN.",
     "UPI Lite enables fast pinless payments up to Rs 500 per transaction.",
     "UPI Lite is an on-device wallet for small-value payments up to Rs 500 per transaction and a Rs 2,000 wallet balance limit."),
    # cheques_statements
    ("What does Debit and Credit mean in a bank statement?", "cheques_statements",
     "Geeta saw a Rs 500 Debit for her electricity bill and a Rs 12,000 Credit for her salary.",
     "Debit means money leaving your account; Credit means money entering your account.",
     "In a bank statement, Debit (DR) records withdrawals or payments going out, while Credit (CR) records deposits or refunds coming in."),
    ("For how many months is an Indian bank cheque valid?", "cheques_statements",
     "Rajesh deposited his cheque within 3 months of the issue date so the bank cleared it smoothly.",
     "A cheque in India is valid for 3 months from the date written on it.",
     "Under RBI CTS-2010 rules, a cheque is valid for three months from the date of issue; stale cheques are returned unpaid."),
    ("What is an IFSC code on a cheque or passbook?", "cheques_statements",
     "Pooja entered the 11-character IFSC code SBIN0001234 to send an NEFT transfer to her friend.",
     "IFSC is an 11-character code identifying a specific bank branch for transfers.",
     "The Indian Financial System Code (IFSC) is an 11-character alphanumeric code used by NEFT, RTGS, and IMPS to route electronic payments."),
    ("Why do people draw two parallel lines on a cheque?", "cheques_statements",
     "Manoj wrote Account Payee between two parallel lines so the cheque could only go into the recipient's bank account.",
     "Crossing a cheque as Account Payee prevents over-the-counter cash withdrawal.",
     "Drawing two parallel lines on the top-left corner marks a cheque as crossed, ensuring funds are credited only to the payee's bank account."),
    # deposit_insurance
    ("How much money in my bank account is insured by DICGC?", "deposit_insurance",
     "Kavita split her Rs 8 lakh savings across two different banks so each Rs 4 lakh deposit stays within DICGC's Rs 5 lakh cover.",
     "DICGC insures deposits up to Rs 5 lakh per depositor per bank.",
     "The Deposit Insurance and Credit Guarantee Corporation (DICGC) insures principal and interest up to Rs 5,00,000 per depositor per insured bank."),
    ("Are fixed deposits and recurring deposits covered under DICGC?", "deposit_insurance",
     "Harish confirmed that his savings account, FD, and RD at the same bank are combined under the Rs 5 lakh DICGC limit.",
     "Savings, FD, RD, and current accounts are covered up to Rs 5 lakh total.",
     "DICGC covers savings, fixed, current, and recurring deposits in commercial and cooperative banks up to Rs 5 lakh in the same right and capacity."),
]


def build_dataset(output_dir: Path, seed: int = 42) -> dict:
    """Expand seed samples with clean paraphrases and save train/val/test splits."""
    rng = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)

    prefixes = [
        "",
        "Please explain: ",
        "In Indian banking, ",
        "For a first-time user, ",
        "Can you tell me: ",
    ]
    records = []
    for query, product, scenario, summary, terms_text in SEED_SAMPLES:
        for p in prefixes:
            q_clean = (p + query[0].lower() + query[1:]) if p else query
            records.append(
                {
                    "query": q_clean.strip(),
                    "product": product,
                    "scenario": scenario,
                    "summary": summary,
                    "terms_text": terms_text,
                }
            )

    rng.shuffle(records)
    n = len(records)
    n_train = int(n * 0.7)
    n_val = int(n * 0.15)
    splits = {
        "train": records[:n_train],
        "val": records[n_train : n_train + n_val],
        "test": records[n_train + n_val :],
    }

    for name, items in splits.items():
        (output_dir / f"{name}.json").write_text(
            json.dumps(items, indent=2), encoding="utf-8"
        )

    metadata = {
        "dataset_name": "Indian Banking Literacy Synthetic Corpus",
        "source": "Authored from RBI, NPCI, and DICGC public consumer-education guidelines",
        "licence": "MIT",
        "total_samples": n,
        "splits": {k: len(v) for k, v in splits.items()},
        "products": PRODUCTS,
    }
    (output_dir / "dataset_card.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    return metadata


if __name__ == "__main__":
    meta = build_dataset(Path(__file__).resolve().parent / "data")
    print(json.dumps(meta, indent=2))
