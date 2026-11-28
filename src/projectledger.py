#!/usr/bin/env python3
"""ProjectLedger — local-first multi-pack evidence aggregator and sealer for Operator Pages suite.

Collects individual QuantumGuard sealed packs (DailySeal, CloseoutSeal, etc.),
builds a deterministic index, and seals the ledger itself.

Offline. Deterministic. Pay once.
"""

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric import ed25519
    from cryptography.hazmat.primitives import serialization
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False
    print("Warning: cryptography not installed. Signatures will be placeholder.", file=sys.stderr)

def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()

def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def load_or_generate_key(key_path="projectledger-private.pem"):
    if not HAS_CRYPTO:
        return None
    if os.path.exists(key_path):
        with open(key_path, "rb") as f:
            return serialization.load_pem_private_key(f.read(), password=None)
    private_key = ed25519.Ed25519PrivateKey.generate()
    pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    with open(key_path, "wb") as f:
        f.write(pem)
    print(f"Generated new private key: {key_path}")
    return private_key

def seal_package(payload: dict, private_key) -> dict:
    payload_bytes = canonical_json(payload)
    payload_hash = hashlib.sha256(payload_bytes).digest()
    if private_key and HAS_CRYPTO:
        signature = private_key.sign(payload_hash)
        public_key = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )
        sig_hex = signature.hex()
        pub_hex = public_key.hex()
    else:
        sig_hex = "placeholder-signature-install-cryptography"
        pub_hex = "placeholder-public-key"
    return {
        "version": "1",
        "type": "project_ledger",
        "payload": json.loads(payload_bytes.decode()),  # keep structured for readability
        "payload_hash": payload_hash.hex(),
        "signature": sig_hex,
        "public_key": pub_hex,
        "alg": "ed25519",
        "sealed_at": datetime.now(timezone.utc).isoformat()
    }

def scan_packs(directory: str) -> list:
    packs = []
    dir_path = Path(directory)
    if not dir_path.exists():
        return packs
    for f in sorted(dir_path.glob("*.json")):
        try:
            with open(f) as fh:
                data = json.load(fh)
            # Heuristic: look for common sealed pack fields
            if "payload_hash" in data or "signature" in data or "alg" in data:
                pack_info = {
                    "filename": f.name,
                    "path": str(f),
                    "size": f.stat().st_size,
                    "payload_hash": data.get("payload_hash", ""),
                    "alg": data.get("alg", ""),
                    "type": data.get("type") or data.get("payload", {}).get("type", "unknown"),
                    "project": data.get("payload", {}).get("project", "unknown") if isinstance(data.get("payload"), dict) else "unknown"
                }
                packs.append(pack_info)
        except Exception:
            continue
    return packs

def build_index(packs: list, project_name: str) -> dict:
    # Deterministic sort by filename
    sorted_packs = sorted(packs, key=lambda p: p["filename"])
    index_entries = []
    for p in sorted_packs:
        index_entries.append({
            "filename": p["filename"],
            "payload_hash": p["payload_hash"],
            "type": p["type"],
            "size": p["size"]
        })
    return {
        "type": "project_evidence_ledger",
        "project": project_name,
        "pack_count": len(index_entries),
        "packs": index_entries,
        "index_created_at": datetime.now(timezone.utc).isoformat(),
        "note": "Master ledger of Operator Pages sealed evidence packs. Verify individual packs with qg verify, then this ledger."
    }

def main():
    parser = argparse.ArgumentParser(description="ProjectLedger — aggregate and seal Operator Pages evidence packs")
    parser.add_argument("--dir", default=".", help="Directory containing sealed JSON packs")
    parser.add_argument("--project", default="Demo Project", help="Project name for the ledger")
    parser.add_argument("--out", default="project-ledger.json", help="Output sealed ledger")
    parser.add_argument("--demo", action="store_true", help="Run demo with synthetic packs")
    parser.add_argument("--list", action="store_true", help="Just list packs found, do not seal")
    args = parser.parse_args()

    private_key = load_or_generate_key()

    if args.demo:
        print("Running demo with synthetic evidence packs...")
        packs = [
            {"filename": "sealed-daily-001.json", "payload_hash": "a1b2c3...", "type": "daily_report", "size": 2048, "project": args.project},
            {"filename": "sealed-rfi-042.json", "payload_hash": "d4e5f6...", "type": "rfi", "size": 1536, "project": args.project},
            {"filename": "sealed-closeout.json", "payload_hash": "g7h8i9...", "type": "closeout_package", "size": 4096, "project": args.project},
        ]
    else:
        packs = scan_packs(args.dir)
        print(f"Found {len(packs)} sealed packs in {args.dir}")

    if args.list:
        for p in packs:
            print(f"  {p['filename']}  type={p.get('type')}  hash={p.get('payload_hash','')[:12]}...")
        return

    if not packs:
        print("No packs found. Use --demo or place sealed JSON files in the directory.")
        return

    payload = build_index(packs, args.project)
    sealed = seal_package(payload, private_key)

    with open(args.out, "w") as f:
        json.dump(sealed, f, indent=2)
    print(f"Project ledger sealed to {args.out}")
    print(f"Packs indexed: {payload['pack_count']}")
    print("Verify individual packs with: qg verify <pack>")
    print("Then verify this ledger (future QuantumGuard support or custom check).")

if __name__ == "__main__":
    main()
