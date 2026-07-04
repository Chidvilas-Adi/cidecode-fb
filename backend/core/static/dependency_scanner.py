"""
Garudatva v3 — Third-Party Dependency Scanner
Scans class names and assets to identify third-party SDKs and native libraries,
matching them against a database of known vulnerable dependency patterns.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional

# Dict mapping package/library regexes to SDK names, versions, and security status
KNOWN_LIBRARIES = {
    r"com\.facebook\.sdk": {
        "name": "Facebook SDK",
        "category": "Social Media / Analytics",
        "vuln_detected": True,
        "vuln_details": "Older versions permit arbitrary code execution via deep link processing flaws (CVE-2019-10210).",
        "severity": "HIGH"
    },
    r"org\.apache\.http": {
        "name": "Apache HTTP Client",
        "category": "Networking",
        "vuln_detected": True,
        "vuln_details": "Deprecated client. Transmits sensitive network data in cleartext by default without TLS validation.",
        "severity": "MEDIUM"
    },
    r"com\.google\.android\.gms\.ads": {
        "name": "Google Mobile Ads (AdMob)",
        "category": "Advertising",
        "vuln_detected": False,
        "vuln_details": "No outstanding CVEs detected. Ensure target SDK is up-to-date.",
        "severity": "NONE"
    },
    r"com\.onesignal": {
        "name": "OneSignal Push SDK",
        "category": "Push Notifications",
        "vuln_detected": True,
        "vuln_details": "Data leakage vulnerabilities in historical versions expose subscription identifiers.",
        "severity": "LOW"
    },
    r"com\.squareup\.okhttp3": {
        "name": "Square OkHttp3",
        "category": "Networking",
        "vuln_detected": False,
        "vuln_details": "Secure connection library. Ensure HTTP/2 cleartext bypass configurations are disabled.",
        "severity": "NONE"
    },
    r"libcrypto\.so": {
        "name": "OpenSSL Crypto Library",
        "category": "Native Security (Cryptography)",
        "vuln_detected": True,
        "vuln_details": "Old static builds contain critical memory corruption risks (Heartbleed / CVE-2014-0160).",
        "severity": "HIGH"
    },
    r"libsqlite\.so": {
        "name": "SQLite Native Engine",
        "category": "Native Storage",
        "vuln_detected": False,
        "vuln_details": "Standard Android database engine.",
        "severity": "NONE"
    }
}

class DependencyMatch:
    def __init__(self, name: str, category: str, detected_via: str, vuln_detected: bool, vuln_details: str, severity: str):
        self.name = name
        self.category = category
        self.detected_via = detected_via
        self.vuln_detected = vuln_detected
        self.vuln_details = vuln_details
        self.severity = severity

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "category": self.category,
            "detected_via": self.detected_via,
            "vuln_detected": self.vuln_detected,
            "vuln_details": self.vuln_details,
            "severity": self.severity
        }

def scan_dependencies(class_names: List[str], so_files: List[str]) -> List[DependencyMatch]:
    """Identify third-party libraries and native libraries."""
    matches: List[DependencyMatch] = []
    seen_libraries = set()

    # Match class names
    for cls in class_names:
        for pattern, info in KNOWN_LIBRARIES.items():
            if info["name"] in seen_libraries:
                continue
            if re.search(pattern, cls):
                seen_libraries.add(info["name"])
                matches.append(
                    DependencyMatch(
                        name=info["name"],
                        category=info["category"],
                        detected_via="DEX Package Signature",
                        vuln_detected=info["vuln_detected"],
                        vuln_details=info["vuln_details"],
                        severity=info["severity"]
                    )
                )

    # Match native files
    for so in so_files:
        for pattern, info in KNOWN_LIBRARIES.items():
            if info["name"] in seen_libraries:
                continue
            if re.search(pattern, so):
                seen_libraries.add(info["name"])
                matches.append(
                    DependencyMatch(
                        name=info["name"],
                        category=info["category"],
                        detected_via=f"Native .so file: {so}",
                        vuln_detected=info["vuln_detected"],
                        vuln_details=info["vuln_details"],
                        severity=info["severity"]
                    )
                )

    return matches
