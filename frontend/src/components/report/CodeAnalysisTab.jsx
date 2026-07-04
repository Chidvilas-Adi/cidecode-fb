import { useState } from "react";
import { Check, X, Search } from "lucide-react";

export default function CodeAnalysisTab({ staticResult }) {
  const dex = staticResult?.dex;
  const [query, setQuery] = useState("");
  const [sortDesc, setSortDesc] = useState(true);

  if (!dex) return <div className="font-mono text-xs text-muted">DEX analysis unavailable.</div>;

  const rows = [
    ...dex.urls.map((v) => ({ type: "URL", value: v })),
    ...dex.ips.map((v) => ({ type: "IP", value: v })),
  ].filter((r) => r.value.toLowerCase().includes(query.toLowerCase()));

  if (!sortDesc) rows.reverse();

  return (
    <div className="space-y-8">
      <div>
        <h3 className="mb-3 font-mono text-xs uppercase tracking-widest text-muted">
          Obfuscation Level
        </h3>
        <div className="flex gap-1">
          {[0, 1, 2, 3].map((i) => (
            <div
              key={i}
              className={`h-6 flex-1 ${i < dex.obfuscation_level ? "bg-crimson" : "bg-border"}`}
            />
          ))}
        </div>
        <div className="mt-2 space-y-1 font-mono text-[10px] text-muted">
          {dex.obfuscation_evidence.map((e, i) => (
            <div key={i}>• {e}</div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <BoolCard label="Reflection API Used" value={dex.reflection_used} />
        <BoolCard label="Dynamic DEX Loading" value={dex.dynamic_loading} />
      </div>

      <div className="grid grid-cols-4 gap-3 font-mono text-xs">
        <Stat label="Classes" value={dex.class_count} />
        <Stat label="Methods" value={dex.method_count} />
        <Stat label="Crypto Classes" value={dex.crypto_classes.length} />
        <Stat label="Network Classes" value={dex.network_classes.length} />
      </div>

      <div>
        <div className="mb-3 flex items-center justify-between">
          <h3 className="font-mono text-xs uppercase tracking-widest text-muted">
            Extracted URLs & IPs ({rows.length})
          </h3>
          <div className="flex items-center gap-2 border-b border-border px-2 py-1">
            <Search size={12} className="text-muted" />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="filter…"
              className="bg-transparent font-mono text-xs outline-none"
            />
          </div>
        </div>
        <table className="data-table w-full">
          <thead>
            <tr>
              <th>Type</th>
              <th className="cursor-pointer" onClick={() => setSortDesc((s) => !s)}>
                Value {sortDesc ? "▼" : "▲"}
              </th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={i}>
                <td>{r.type}</td>
                <td className="break-all">{r.value}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {staticResult.secrets && staticResult.secrets.length > 0 && (
        <div>
          <h3 className="mb-3 font-mono text-xs uppercase tracking-widest text-alarm">
            Hardcoded Secrets Identified ({staticResult.secrets.length})
          </h3>
          <table className="data-table w-full">
            <thead>
              <tr>
                <th>Secret Type</th>
                <th>Masked Value</th>
                <th>Source</th>
              </tr>
            </thead>
            <tbody>
              {staticResult.secrets.map((s, i) => (
                <tr key={i}>
                  <td className="font-semibold text-alarm">{s.secret_type}</td>
                  <td className="break-all font-mono text-xs">{s.value}</td>
                  <td className="text-muted">{s.source}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {staticResult.owasp_findings && staticResult.owasp_findings.length > 0 && (
        <div>
          <h3 className="mb-3 font-mono text-xs uppercase tracking-widest text-muted">
            OWASP Mobile Top 10 Compliance Status
          </h3>
          <div className="grid grid-cols-2 gap-4">
            {staticResult.owasp_findings.map((f, i) => (
              <div key={i} className="panel p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs font-bold text-ink">{f.category_id}: {f.category_name}</span>
                  <span className={`px-2 py-0.5 text-[9px] font-mono font-bold uppercase tracking-wider rounded ${
                    f.status === "COMPLIANT" ? "bg-tier-benign/20 text-tier-benign" : "bg-tier-critical/20 text-tier-critical"
                  }`}>
                    {f.status}
                  </span>
                </div>
                <div className="mt-2 text-xs text-muted leading-relaxed">
                  {f.details}
                </div>
                {f.status !== "COMPLIANT" && (
                  <div className="mt-3 font-mono text-[9px] text-alarm font-bold">
                    SEVERITY: {f.severity}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {staticResult.dependencies && staticResult.dependencies.length > 0 && (
        <div>
          <h3 className="mb-3 font-mono text-xs uppercase tracking-widest text-muted">
            Third-Party SDKs & Native Libraries ({staticResult.dependencies.length})
          </h3>
          <div className="grid grid-cols-2 gap-4">
            {staticResult.dependencies.map((d, i) => (
              <div key={i} className="panel p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs font-bold text-ink">{d.name}</span>
                  <span className={`px-2 py-0.5 text-[9px] font-mono font-bold uppercase tracking-wider rounded ${
                    d.vuln_detected ? "bg-tier-high/20 text-tier-high" : "bg-tier-benign/20 text-tier-benign"
                  }`}>
                    {d.vuln_detected ? "VULNERABLE" : "SECURE"}
                  </span>
                </div>
                <div className="mt-2 text-xs text-muted">
                  <span className="font-semibold">Category:</span> {d.category} <br/>
                  <span className="font-semibold">Detected via:</span> {d.detected_via}
                </div>
                {d.vuln_detected && (
                  <div className="mt-3 border-t border-border/40 pt-2 text-xs text-alarm">
                    <div className="font-bold font-mono text-[9px] mb-1">SECURITY NOTICE (SEVERITY: {d.severity}):</div>
                    {d.vuln_details}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {dex.encoded_payloads.length > 0 && (
        <div>
          <h3 className="mb-3 font-mono text-xs uppercase tracking-widest text-muted">
            Encoded Payload Blobs
          </h3>
          <div className="space-y-1">
            {dex.encoded_payloads.map((p, i) => (
              <div key={i} className="break-all border border-amber/40 bg-amber/5 p-2 font-mono text-[10px] text-amber">
                {p.slice(0, 120)}…
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function BoolCard({ label, value }) {
  return (
    <div className="panel flex items-center justify-between p-3">
      <span className="font-mono text-xs text-ink">{label}</span>
      {value ? (
        <Check size={16} className="text-alarm" />
      ) : (
        <X size={16} className="text-muted" />
      )}
    </div>
  );
}

function Stat({ label, value }) {
  return (
    <div className="panel p-3 text-center">
      <div className="text-lg font-bold tabular-nums text-cyan">{value}</div>
      <div className="text-[10px] text-muted">{label}</div>
    </div>
  );
}
