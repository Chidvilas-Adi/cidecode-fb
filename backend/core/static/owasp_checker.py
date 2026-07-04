"""
Garudatva v3 — OWASP Mobile Top 10 Compliance Checker
Maps static triage findings to OWASP Mobile Top 10 categories.
"""

from __future__ import annotations

from typing import Dict, List, Optional

class OWASPFinding:
    def __init__(self, category_id: str, category_name: str, status: str, severity: str, details: str):
        self.category_id = category_id
        self.category_name = category_name
        self.status = status  # "COMPLIANT" | "NON_COMPLIANT"
        self.severity = severity  # "NONE" | "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
        self.details = details

    def to_dict(self) -> dict:
        return {
            "category_id": self.category_id,
            "category_name": self.category_name,
            "status": self.status,
            "severity": self.severity,
            "details": self.details
        }

def run_owasp_check(static_result) -> List[OWASPFinding]:
    """
    Run OWASP Mobile Top 10 compliance audits using existing static findings.
    """
    findings: List[OWASPFinding] = []
    
    # ── M1: Improper Platform Usage ──────────────────────────────────────────
    m1_status = "COMPLIANT"
    m1_severity = "NONE"
    m1_details = "Exported components and platform features follow secure defaults."
    
    m1_issues = []
    if static_result.manifest:
        m = static_result.manifest
        if m.exported_components:
            m1_issues.append(f"{len(m.exported_components)} exported components (activities/services/receivers)")
        if m.dangerous_components:
            m1_issues.append(f"Dangerous components detected: {', '.join(m.dangerous_components[:2])}")
            
    if m1_issues:
        m1_status = "NON_COMPLIANT"
        m1_severity = "HIGH"
        m1_details = "; ".join(m1_issues)
        
    findings.append(OWASPFinding("M1", "Improper Platform Usage", m1_status, m1_severity, m1_details))

    # ── M2: Inadequate Data Protection ──────────────────────────────────────
    m2_status = "COMPLIANT"
    m2_severity = "NONE"
    m2_details = "Secure configuration flags for local storage and back-ups."
    
    m2_issues = []
    if static_result.manifest and static_result.manifest.allow_backup:
        m2_issues.append("allowBackup is set to true in AndroidManifest.xml (exposes app data via adb backup)")
    if static_result.permission_reasons:
        toxic_combos = [r for r in static_result.permission_reasons if "Dangerous combo:" in r]
        if toxic_combos:
            m2_issues.append(f"Toxic permission combinations detected affecting sensitive data")
            
    if m2_issues:
        m2_status = "NON_COMPLIANT"
        m2_severity = "MEDIUM"
        m2_details = "; ".join(m2_issues)
        
    findings.append(OWASPFinding("M2", "Inadequate Data Protection", m2_status, m2_severity, m2_details))

    # ── M3: Insecure Communication ──────────────────────────────────────────
    m3_status = "COMPLIANT"
    m3_severity = "NONE"
    m3_details = "TLS/SSL enforced globally. Cleartext traffic disabled."
    
    m3_issues = []
    if static_result.manifest and static_result.manifest.uses_cleartext_traffic:
        m3_issues.append("usesCleartextTraffic is set to true (allows unencrypted HTTP traffic)")
    if static_result.dex and static_result.dex.urls:
        http_urls = [u for u in static_result.dex.urls if u.startswith("http://")]
        if http_urls:
            m3_issues.append(f"Hardcoded unencrypted HTTP URLs found in DEX: {', '.join(http_urls[:2])}")
            
    if m3_issues:
        m3_status = "NON_COMPLIANT"
        m3_severity = "HIGH"
        m3_details = "; ".join(m3_issues)
        
    findings.append(OWASPFinding("M3", "Insecure Communication", m3_status, m3_severity, m3_details))

    # ── M5: Insufficient Cryptography ─────────────────────────────────────────
    m5_status = "COMPLIANT"
    m5_severity = "NONE"
    m5_details = "No obsolete or weak cryptographic APIs detected statically."
    
    m5_issues = []
    if static_result.dex:
        # Check if DEX analyzer found generic encryption/crypto classes
        if static_result.dex.crypto_classes:
            m5_issues.append(f"Custom cryptography modules referenced: {', '.join(static_result.dex.crypto_classes[:3])}")
        
        # Check for suspicious crypto APIs
        suspicious_ciphers = [api for api in static_result.dex.suspicious_apis if "Cipher" in api]
        if suspicious_ciphers:
            m5_issues.append("Referencing standard Java/Android cipher initializations")
            
    if m5_issues:
        m5_status = "NON_COMPLIANT"
        m5_severity = "LOW"
        m5_details = "; ".join(m5_issues)
        
    findings.append(OWASPFinding("M5", "Insufficient Cryptography", m5_status, m5_severity, m5_details))

    # ── M7: Client Code Quality ──────────────────────────────────────────────
    m7_status = "COMPLIANT"
    m7_severity = "NONE"
    m7_details = "Application build flags configured securely for production release."
    
    m7_issues = []
    if static_result.manifest and static_result.manifest.debuggable:
        m7_issues.append("android:debuggable=true is enabled (allows runtime attachment and debugging)")
    if static_result.cert and static_result.cert.is_debug_cert:
        m7_issues.append("Signed with a debug certificate")
        
    if m7_issues:
        m7_status = "NON_COMPLIANT"
        m7_severity = "CRITICAL"
        m7_details = "; ".join(m7_issues)
        
    findings.append(OWASPFinding("M7", "Client Code Quality", m7_status, m7_severity, m7_details))

    # ── M9: Reverse Engineering ──────────────────────────────────────────────
    m9_status = "COMPLIANT"
    m9_severity = "NONE"
    m9_details = "Application displays obfuscation, anti-debug, or emulator evasion signals."
    
    m9_issues = []
    if static_result.dex and static_result.dex.obfuscation_level < 2:
        m9_issues.append(f"Low obfuscation level ({static_result.dex.obfuscation_level}/3). Classes can be easily decompiled.")
    if static_result.native and (static_result.native.frida_detection or static_result.native.root_detection or static_result.native.emulator_detection):
        m9_issues.append("Anti-tamper features (Frida, Root, Emulator) implemented in native libraries")
        
    if m9_issues:
        m9_status = "NON_COMPLIANT"
        m9_severity = "MEDIUM"
        m9_details = "; ".join(m9_issues)
        
    findings.append(OWASPFinding("M9", "Reverse Engineering Protection", m9_status, m9_severity, m9_details))

    return findings
