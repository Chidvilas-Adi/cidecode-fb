"""
Garudatva v3 — Hardcoded Secrets Scanner
Detects API keys, tokens, and private keys within application strings.
"""

from __future__ import annotations

import re
from typing import Dict, List

# High-fidelity regex patterns for common hardcoded secrets
SECRET_PATTERNS: Dict[str, str] = {
    "Google API Key": r"\bAIza[0-9A-Za-z-_]{35}\b",
    "Firebase URL": r"https?://[a-zA-Z0-9-]+\.firebaseio\.com",
    "AWS Access Key ID": r"\bAKIA[0-9A-Z]{16}\b",
    "AWS Secret Access Key": r"\b[a-zA-Z0-9+/]{40}\b",
    "Slack Webhook URL": r"https://hooks\.slack\.com/services/T[a-zA-Z0-9_]+/B[a-zA-Z0-9_]+/[a-zA-Z0-9_]+",
    "JSON Web Token (JWT)": r"\beyJ[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*\b",
    "Generic Private Key": r"-----BEGIN\s+([A-Z\s]+)?PRIVATE\s+KEY-----",
    "Generic API Key / Auth Token": r"(?i)\b(api_key|apikey|auth_token|secret_key|secretkey|access_token|client_secret)\b[\s:='\"]+[A-Za-z0-9-_]{16,64}",
    "Database URL (Postgres/MySQL/Mongo)": r"\b(postgres|mongodb|mysql|redis)://[a-zA-Z0-9_]+:[a-zA-Z0-9_]+@[a-zA-Z0-9.-]+:\d+\b"
}

class SecretMatch:
    def __init__(self, secret_type: str, matched_value: str, source: str):
        self.secret_type = secret_type
        # Mask the middle section of the secret for safe UI display & court records
        if len(matched_value) > 8:
            self.value = f"{matched_value[:4]}...{matched_value[-4:]}"
        else:
            self.value = matched_value
        self.source = source

    def to_dict(self) -> dict:
        return {
            "secret_type": self.secret_type,
            "value": self.value,
            "source": self.source
        }

def scan_for_secrets(strings_list: List[str], source_label: str) -> List[SecretMatch]:
    """Scan list of strings using the predefined patterns."""
    results: List[SecretMatch] = []
    
    compiled_patterns = {name: re.compile(pat) for name, pat in SECRET_PATTERNS.items()}
    
    # De-duplicate input strings to improve speed
    unique_strings = list(set(strings_list))
    
    for s in unique_strings:
        if not s or len(s) < 8:
            continue
        for name, rx in compiled_patterns.items():
            match = rx.search(s)
            if match:
                results.append(
                    SecretMatch(
                        secret_type=name,
                        matched_value=match.group(0),
                        source=source_label
                    )
                )
                
    return results
