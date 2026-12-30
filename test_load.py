import csv


def load_claims(path):
    claims = {}
    with open(path, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            claim_id = row["claim_id"]
            if claim_id in claims:
                print(f"Duplicate claim ID found: {claim_id}. Skipping this row.")
                continue
            try:
                claims[claim_id] = {
                    "type": row["type"],
                    "amount": int(row["amount"]),
                    "status": row["status"],
                }
            except ValueError as e:
                print(f"Skipped bad row {row}: {e}")
    return claims


CLAIM_DETAILS = load_claims("claims.csv")
