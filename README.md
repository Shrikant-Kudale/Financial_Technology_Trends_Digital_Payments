# Financial Technology Trends Digital Payments

A 31-day undergraduate FinTech curriculum with notes and small Python demos.
Dates (1 to 31 October 2025) are the curriculum schedule, not a record of when files were written or committed.

## Requirements
Python 3.8 or later, standard library only. Git for the commit pipeline.

## Usage
```bash
cd Day-01
python fintech_demo.py
```

## Publishing
```bash
python backdate_commit_pipeline.py
```
Run it from this folder. Despite its filename, it does **not** backdate: every commit carries the real current time.
It asks for an empty GitHub repository URL and 1 to 3 commits per day (default 2 to 3), commits each day's files,
prints a summary and asks before pushing. Local git commands time out after 15 s; the push after 120 s.
Set up GitHub authentication (credential helper or SSH key) first.

## Curriculum
| Folder | Date | Topic |
|---|---|---|
| [Day-01](Day-01/README.md) | 2025-10-01 | Evolution of FinTech (FinTech 1.0 to 4.0) & Digital Banking Unbundling |
| [Day-02](Day-02/README.md) | 2025-10-02 | Payment Rails — Clearing vs. Settlement, RTGS, NEFT, IMPS & ACH |
| [Day-03](Day-03/README.md) | 2025-10-03 | Unified Payments Interface (UPI) Architecture, VPA & Two-Factor Auth Flow |
| [Day-04](Day-04/README.md) | 2025-10-04 | Card Networks (4-Party Model), Interchange Fees & Tokenization (`secrets`) |
| [Day-05](Day-05/README.md) | 2025-10-05 | ISO 20022 Financial Messaging Standard & XML Payload Parsing (`xml.etree`) |
| [Day-06](Day-06/README.md) | 2025-10-06 | Precision Financial Arithmetic in Python (`decimal.Decimal` vs. Float Pitfalls) |
| [Day-07](Day-07/README.md) | 2025-10-07 | Double-Entry Bookkeeping & Immutable Ledger Data Modeling (`uuid`) |
| [Day-08](Day-08/README.md) | 2025-10-08 | Open Banking, Account Aggregators & PSD2 Consent APIs |
| [Day-09](Day-09/README.md) | 2025-10-09 | Cryptographic Hash Functions (`hashlib` SHA-256) & Tamper-Evident Audit Logs |
| [Day-10](Day-10/README.md) | 2025-10-10 | Merkle Trees — Building & Verifying Transaction Inclusion Proofs |
| [Day-11](Day-11/README.md) | 2025-10-11 | Blockchain Fundamentals — Blocks, Nonces, Proof-of-Work & Proof-of-Stake |
| [Day-12](Day-12/README.md) | 2025-10-12 | Smart Contracts, Gas Fees & Automated Market Makers ($x \cdot y = k$) |
| [Day-13](Day-13/README.md) | 2025-10-13 | Central Bank Digital Currencies (CBDC) — Retail vs. Wholesale Architectures |
| [Day-14](Day-14/README.md) | 2025-10-14 | Cross-Border Remittances, SWIFT gpi & Stablecoin Settlement Rails |
| [Day-15](Day-15/README.md) | 2025-10-15 | Digital Lending, P2P Platforms & Buy-Now-Pay-Later (BNPL) Economics |
| [Day-16](Day-16/README.md) | 2025-10-16 | Alternative Credit Scoring — Cash-Flow Underwriting & Scorecard Points |
| [Day-17](Day-17/README.md) | 2025-10-17 | Robo-Advisory — Risk Profiling & Automated Portfolio Rebalancing |
| [Day-18](Day-18/README.md) | 2025-10-18 | Algorithmic Trading Basics — Order Books, Bid-Ask Spread & VWAP/TWAP |
| [Day-19](Day-19/README.md) | 2025-10-19 | Moving Average Crossover & Momentum Signal Backtesting Basics |
| [Day-20](Day-20/README.md) | 2025-10-20 | InsurTech — Telematics, Parametric Insurance & Actuarial Risk Pooling |
| [Day-21](Day-21/README.md) | 2025-10-21 | WealthTech — Fractional Investing, Micro-Savings & Goal-Based SIP Calculators |
| [Day-22](Day-22/README.md) | 2025-10-22 | RegTech & SupTech — Automated Compliance Monitoring & Regulatory Sandboxes |
| [Day-23](Day-23/README.md) | 2025-10-23 | Digital Identity, e-KYC & Biometric Verification Workflows |
| [Day-24](Day-24/README.md) | 2025-10-24 | Anti-Money Laundering (AML) — Structuring/Smurfing Rule Detection |
| [Day-25](Day-25/README.md) | 2025-10-25 | Real-Time Payment Fraud Detection — Velocity Checks & Geo-Anomaly Rules |
| [Day-26](Day-26/README.md) | 2025-10-26 | API Security in FinTech — HMAC Request Signing & Webhook Verification (`hmac`) |
| [Day-27](Day-27/README.md) | 2025-10-27 | Cloud-Native Core Banking & Event-Driven Payment Microservices |
| [Day-28](Day-28/README.md) | 2025-10-28 | Green FinTech — ESG Scoring & Carbon Footprint Transaction Calculators |
| [Day-29](Day-29/README.md) | 2025-10-29 | Embedded Finance & Banking-as-a-Service (BaaS) Platforms |
| [Day-30](Day-30/README.md) | 2025-10-30 | FinTech Unit Economics — Take Rate, CAC, LTV & Churn Metrics |
| [Day-31](Day-31/README.md) | 2025-10-31 | Capstone — Mini UPI Payment Gateway with Merkle Ledger & AML Fraud Filter |

## Note
The code is educational, uses synthetic data and has not been executed or tested. Verify regulatory limits against current official sources.
