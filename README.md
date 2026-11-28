# ProjectLedger

**Local-first multi-pack evidence aggregator and master sealer for the Operator Pages suite.**

Offline. Deterministic. Pay once. Compatible with QuantumGuard CONTRACT-v1 and every *Seal product.

**We don’t promise anything we prove it.**

## Why ProjectLedger?

Individual seals (DailySeal, CloseoutSeal, MaterialSeal, RFI/ChangeOrderSeal, WeatherSeal, etc.) create strong evidence packs.  
GCs and owners still need one place that proves *all* of them exist, are unmodified, and belong to the same project.

ProjectLedger scans a directory of sealed JSON packs, builds a deterministic index (filename + payload_hash + type), and seals the entire ledger into a single verifiable master pack.

- No SaaS. No subscription. Runs completely offline after key setup.
- Clients, owners, or auditors verify individual packs with free `qg verify`, then confirm the ledger index.
- Deterministic: same set of packs → same sealed ledger.
- Perfect for project closeout, dispute packages, or hand-over binders.

## Quick Start

```bash
pip install cryptography

# Demo
python3 src/projectledger.py --demo --out demo-ledger.json

# Real use: point at a folder of sealed packs
python3 src/projectledger.py --dir ./evidence --project "Main Street Renovation" --out project-ledger.json

# Just list what it finds
python3 src/projectledger.py --dir ./evidence --list
```

Verify:
```bash
qg verify sealed-daily.json   # individual
# Future: qg verify project-ledger.json
```

## What you can sell

| SKU       | Price   | Includes |
|-----------|---------|----------|
| Operator  | $149    | CLI + sample packs + key setup guide + 1-year email support |
| Command   | $399    | + batch mode + HTML index export + multi-project indexing + reseller rights |
| Agency    | $899    | + white-label + multi-site key management + automated closeout binder generator |

**Contact:** danpennic@gmail.com for production checkout links.  
Pairs perfectly with the full Operator Pages suite.

Source free under Apache-2.0 OR MIT. Commercial packs sold separately.

## License

Apache-2.0 OR MIT
