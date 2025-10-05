# Day 05: ISO 20022 Financial Messaging Standard & XML Payload Parsing (`xml.etree`)

Scheduled date: 2025-10-05

## Architecture
```text
Corporate --pain.001--> Debtor bank --pacs.008--> Creditor bank --camt.054/053--> Customer
                                     <--pacs.002 (status)--
```

## Message Families
- `pain` payment initiation, `pacs` interbank clearing and settlement, `camt` cash management, `acmt` account management.
- Benefits: structured names and addresses, richer remittance data, better screening and reconciliation.
- The demo is a **teaching subset** and will not pass schema (XSD) validation.

## Metric
Straight-through processing rate: $STP = \dfrac{\text{messages processed without manual repair}}{\text{total messages}}$

## Standard Library Usage
```python
import xml.etree.ElementTree as ET
root = ET.fromstring("<Tx><Amt Ccy='INR'>10.00</Amt></Tx>")
print(root.findtext("Amt"), root.find("Amt").get("Ccy"))
```
For untrusted XML, apply size limits and review the Python XML security notes.

## Practice
1. Add remittance information (`RmtInf/Ustrd`).
2. Reject non-positive amounts.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 05: Build and parse a trimmed ISO 20022 pacs.008-style message."""
import uuid
import xml.etree.ElementTree as ET
from decimal import Decimal

NS = "urn:iso:std:iso:20022:tech:xsd:pacs.008.001.08"
ET.register_namespace("", NS)

def tag(name: str) -> str:
    """ElementTree writes namespaced tags as {uri}local."""
    return f"{{{NS}}}{name}"

def add(parent, name: str, text=None, **attrs):
    child = ET.SubElement(parent, tag(name), attrs)
    if text is not None:
        child.text = str(text)
    return child

def build_message(debtor: str, creditor: str, amount: Decimal) -> str:
    """Teaching subset: real messages need many more mandatory fields."""
    root = ET.Element(tag("Document"))
    body = add(root, "FIToFICstmrCdtTrf")
    header = add(body, "GrpHdr")
    add(header, "MsgId", uuid.uuid4().hex)
    add(header, "NbOfTxs", 1)
    txn = add(body, "CdtTrfTxInf")
    pmt = add(txn, "PmtId")
    add(pmt, "EndToEndId", "INV-2025-001")
    add(txn, "IntrBkSttlmAmt", f"{amount:.2f}", Ccy="EUR")
    add(add(txn, "Dbtr"), "Nm", debtor)
    add(add(txn, "Cdtr"), "Nm", creditor)
    return ET.tostring(root, encoding="unicode")

def parse_message(xml_text: str) -> dict:
    """Extract fields with a namespace map. Only parse trusted input."""
    ns = {"p": NS}
    root = ET.fromstring(xml_text)
    txn = root.find(".//p:CdtTrfTxInf", ns)
    if txn is None:
        raise ValueError("no credit transfer block")
    amount = txn.find("p:IntrBkSttlmAmt", ns)
    return {
        "msg_id": root.findtext(".//p:MsgId", namespaces=ns),
        "e2e_id": txn.findtext("p:PmtId/p:EndToEndId", namespaces=ns),
        "amount": Decimal(amount.text),
        "currency": amount.get("Ccy"),
        "debtor": txn.findtext("p:Dbtr/p:Nm", namespaces=ns),
        "creditor": txn.findtext("p:Cdtr/p:Nm", namespaces=ns),
    }

if __name__ == "__main__":
    message = build_message("Asha Rao", "Nordic Supplies", Decimal("1250.5"))
    print(message)
    print(parse_message(message))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
