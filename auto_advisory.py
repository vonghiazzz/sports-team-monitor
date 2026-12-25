"""Attach review-only advice to the existing receipt notification."""
from orchestrator import classify
from advisory import advisory

def notification(body, registry, receipt_url, original):
    record = classify(body, registry)
    if not record or record['state'] not in ('REVIEW_REQUIRED', 'BLOCKED_REVIEW'):
        return original
    return original + '\n\n' + advisory(record, registry, receipt_url)
