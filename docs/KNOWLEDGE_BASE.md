# Knowledge Base Catalog

Module 3 (`services/module3_rag/`) automatically ingests reference documents stored under `services/module3_rag/knowledge_base/` into ChromaDB on startup.

## Included Source Files

| File | Format | Topic / Scope | Primary Source |
| :--- | :---: | :--- | :--- |
| `cibil_and_credit_guide.json` | JSON | CIBIL score range (300–900), credit utilization, repayment habits | RBI Master Direction on Credit Information Reporting & TransUnion CIBIL |
| `dicgc_deposit_insurance.json` | JSON | DICGC deposit insurance coverage up to Rs 5,00,000 per depositor per bank (effective Feb 4, 2020) | Deposit Insurance and Credit Guarantee Corporation (DICGC) |
| `indian_bank_statement_and_cheque_guide.md` | Markdown | Opening/closing balance, DR/CR, IFSC, MICR, CTS-2010 cheques, 3-month validity, cheque bounce rules | RBI Consumer Education & NPCI CTS Guidelines |
| `rbi_loan_emi_and_charges.csv` | CSV | Floating-rate prepayment rules, Key Fact Statement (KFS), BSBDA vs regular savings minimum balance, EMI penal charges, online NEFT waiver | RBI Master Directions & Circulars |
| `rbi_upi_safety_guidelines.json` | JSON | UPI PIN rules, QR/collect-request fraud prevention, safe usage reminders | Reserve Bank of India (RBI - Kehta Hai) / NPCI UPI Safety |
| `upi_step_by_step_and_transfers.json` | JSON | Step-by-step UPI setup, PIN creation, and verifying recipient details before paying | NPCI UPI User Guide |

## Adding Custom Documents

Authenticated users with the `trainer` or `admin` role can ingest additional files through `POST /api/m3/ingest` with metadata fields (`title`, `source_name`, `source_url`, `published_date`, and `category`). Users with the `learner` role receive HTTP `403` on ingestion requests and have read-only access to `/api/m3/sources`, `/api/m3/search`, and `/api/m3/ask`.

## Safety & Attribution Policy

- All bundled knowledge base records retain source names, URLs, and publication dates for citation.
- Do not ingest documents containing real customer account numbers, UPI PINs, OTPs, CVVs, or passwords.
