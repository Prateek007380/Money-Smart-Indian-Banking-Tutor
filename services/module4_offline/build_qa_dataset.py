"""Build Indian Banking Digital-Literacy Camp Q&A dataset for Module 4 QLoRA fine-tuning."""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"

TRAIN_QA = [
    ("What is a UPI PIN used for?", "A UPI PIN is a 4- or 6-digit secret code used ONLY to authorize sending money from your bank account. You never need a UPI PIN to receive money."),
    ("Someone sent me a QR code to receive a lottery prize. Should I scan it?", "No. Scanning a QR code and entering your UPI PIN always debits money from your account. Never scan QR codes to receive money."),
    ("What should I do if money is debited from my account without my permission?", "Call your bank immediately to block your UPI ID/card and report the fraud on the National Cyber Crime Helpline 1930 or cybercrime.gov.in within 3 working days."),
    ("What is the DICGC deposit insurance limit in India?", "DICGC insures bank deposits (savings, FD, RD, current) up to Rs 5,00,000 per depositor per bank for both principal and interest."),
    ("What does Debit (DR) mean on my bank statement?", "Debit (DR) means money has gone out of your bank account, such as a UPI payment, ATM withdrawal, or loan EMI."),
    ("What does Credit (CR) mean on my bank statement?", "Credit (CR) means money has entered your bank account, such as a salary deposit, refund, or interest credit."),
    ("How long is an Indian bank cheque valid?", "Under RBI rules, a cheque is valid for 3 months from the date written on it."),
    ("What is an Account Payee crossed cheque?", "Drawing two parallel lines on the top-left corner of a cheque ensures the money is deposited only into the payee's bank account and cannot be cashed at the counter."),
    ("What is an IFSC code?", "IFSC is an 11-character alphanumeric code that identifies a specific bank branch in India for NEFT, RTGS, and IMPS transfers."),
    ("Are online NEFT transfers charged for savings accounts?", "No. Under RBI guidelines, online NEFT transactions initiated by savings bank account holders are free of charge."),
    ("What is a BSBDA account?", "BSBDA (Basic Savings Bank Deposit Account) is a zero-minimum-balance savings account designed for financial inclusion."),
    ("Do banks charge a prepayment penalty on floating-rate home loans?", "No. RBI prohibits banks and NBFCs from charging foreclosure or prepayment penalties on floating-rate term loans for individual borrowers."),
    ("What is a Key Fact Statement (KFS)?", "A Key Fact Statement is a mandatory summary provided before loan signing that clearly shows the Annual Percentage Rate (APR), fees, and repayment terms."),
    ("What is EMI in a loan?", "EMI stands for Equated Monthly Instalment—a fixed monthly payment combining both loan principal and interest."),
    ("What happens if I miss an EMI payment?", "Missing an EMI leads to bounce charges, penal charges on the overdue amount, and a drop in your CIBIL credit score."),
    ("Should I install AnyDesk if a caller says they are from bank KYC support?", "No. Never install screen-sharing apps like AnyDesk or TeamViewer for unknown callers; fraudsters use them to steal OTPs and UPI PINs."),
    ("What is UPI Lite?", "UPI Lite is an on-device wallet for small pinless payments up to Rs 500 per transaction, with a maximum wallet balance of Rs 2,000."),
    ("What is the difference between Opening Balance and Closing Balance?", "Opening Balance is your balance at the start of the statement period; Closing Balance is your balance at the end after adding Credits and subtracting Debits."),
    ("Can I share my OTP with bank staff over the phone?", "No. Bank staff and RBI never ask for your OTP, UPI PIN, ATM PIN, or CVV over phone, SMS, or WhatsApp."),
    ("What is a MICR code on a cheque?", "MICR is a 9-digit numeric code at the bottom of a cheque used by banks for automated cheque clearing."),
    ("What is a CIBIL score and what is a good CIBIL score in India?", "A CIBIL score is a 3-digit creditworthiness score from 300 to 900. A score of 750 or higher is considered good for loan approvals. Pay EMIs on time and keep credit card usage below 30 percent to improve it."),
    ("How can I check my CIBIL score or credit report for free?", "Under RBI rules, every credit bureau (CIBIL, Experian, Equifax, CRIF) must give you one free full credit report every year. Errors must be resolved within 30 days."),
    ("How do I set up and use UPI step by step?", "Install an official UPI app (like BHIM or your bank app) on your bank-registered SIM, link your bank account, set a 4- or 6-digit UPI PIN using your debit card, then scan a QR or enter a UPI ID, check the receiver name, and enter your PIN to pay."),
    ("What is the difference between UPI, IMPS, NEFT, and RTGS?", "UPI is instant 24x7 for mobile/QR payments up to Rs 1 lakh/day. IMPS is instant 24x7 up to Rs 5 lakh. NEFT settles in half-hourly batches 24x7 and is free online for savings accounts. RTGS is instant for high-value transfers of Rs 2 lakh and above."),
]

HELD_OUT_QA = [
    ("Do I need to enter my UPI PIN to get a refund?", "No. Refunds are credited automatically without entering a UPI PIN or scanning a QR code."),
    ("What is the helpline number to report cyber financial fraud in India?", "Call 1930 (National Cyber Crime Helpline) or report on cybercrime.gov.in immediately."),
    ("How much of my fixed deposit is protected if a bank fails?", "Up to Rs 5 lakh per depositor per bank (combined across savings, FD, RD, and current accounts) is insured by DICGC."),
    ("What does CR mean in a passbook?", "CR stands for Credit, meaning money was deposited into your account."),
    ("How many months is a cheque valid from its issue date?", "A cheque is valid for 3 months from the date written on it."),
    ("How many characters are in an IFSC code?", "An IFSC code has 11 characters identifying the bank and branch."),
    ("Is there a fee for online NEFT from a savings account?", "No, online NEFT from a savings account is free under RBI rules."),
    ("Can a bank charge a prepayment penalty on an individual's floating-rate home loan?", "No, RBI prohibits prepayment penalties on floating-rate individual term loans."),
    ("Why should I never install TeamViewer for a KYC caller?", "Screen-sharing apps let fraudsters see your OTPs and steal money from your account."),
    ("What is the per-transaction limit for UPI Lite?", "UPI Lite supports pinless payments up to Rs 500 per transaction."),
    ("What is a zero-balance BSBDA account?", "BSBDA is a Basic Savings Bank Deposit Account with no minimum balance requirement."),
    ("What does KFS stand for in loans?", "KFS stands for Key Fact Statement, disclosing the APR and all loan fees before signing."),
    ("What happens to my credit score if I miss EMIs?", "Missing EMIs lowers your CIBIL credit score and adds bounce and overdue penal charges."),
    ("What is the purpose of crossing a cheque?", "Crossing a cheque ensures it is deposited into a bank account rather than paid in cash over the counter."),
    ("What does DR mean on a bank statement?", "DR stands for Debit, meaning money was withdrawn or paid out of your account."),
    ("Is a 24-hour cooling-off or lower limit applied to new UPI users?", "Yes, many banks enforce a lower limit such as Rs 5,000 during the first 24 hours of UPI activation."),
    ("What is the standard daily P2P UPI limit?", "The general daily P2P UPI limit is Rs 1,00,000 per day, subject to bank-specific rules."),
    ("What does Closing Balance show?", "Closing Balance shows the final amount remaining in your account at the end of the statement period."),
    ("Does RBI ever call customers asking for OTPs?", "No. Neither RBI nor any bank ever asks for OTPs, PINs, or passwords."),
    ("What is a Post-Dated Cheque?", "A Post-Dated Cheque carries a future date and can only be cleared on or after that date."),
]


def build_datasets():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    instruction = (
        "You are Money-Smart Banking Tutor at an Indian digital-literacy camp. "
        "Answer clearly in simple English using accurate RBI/NPCI/DICGC rules. Never give investment advice."
    )
    train_records = [
        {"instruction": instruction, "input": q, "output": a} for q, a in TRAIN_QA
    ]
    eval_records = [
        {"instruction": instruction, "input": q, "reference_output": a}
        for q, a in HELD_OUT_QA
    ]
    (DATA_DIR / "banking_qa.json").write_text(json.dumps(train_records, indent=2), encoding="utf-8")
    (DATA_DIR / "held_out_eval.json").write_text(json.dumps(eval_records, indent=2), encoding="utf-8")
    print(f"Saved {len(train_records)} train Q&A pairs and {len(eval_records)} held-out test cases.")


if __name__ == "__main__":
    build_datasets()
