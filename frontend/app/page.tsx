"use client";

import { useEffect, useMemo, useState } from "react";
import {
  BarChart3,
  Clipboard,
  Download,
  FileSearch,
  FileText,
  FileUp,
  Loader2,
  Search,
  ShieldCheck,
  X
} from "lucide-react";
import { ClaimCard } from "@/components/ClaimCard";
import { ClaimTimeline } from "@/components/ClaimTimeline";
import { CredibilityRing } from "@/components/CredibilityRing";
import { EvidencePanel } from "@/components/EvidencePanel";
import { MetricStrip } from "@/components/MetricStrip";
import {
  acmeAudit,
  mapApiAnalysisToAudit,
  sampleReportText,
  sectorComparison,
  type ApiAnalysisResponse,
  type Audit
} from "@/lib/sample-data";

const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function HomePage() {
  const [audit, setAudit] = useState<Audit>(acmeAudit);
  const [selectedClaimId, setSelectedClaimId] = useState(acmeAudit.claims[0]?.id ?? "");
  const [searchOpen, setSearchOpen] = useState(false);
  const [analyzerOpen, setAnalyzerOpen] = useState(false);
  const [jsonOpen, setJsonOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [company, setCompany] = useState("Acme Energy");
  const [reportYear, setReportYear] = useState("2024");
  const [reportText, setReportText] = useState(sampleReportText);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [status, setStatus] = useState("Demo audit loaded. Open Analyze report to run the live API.");
  const [error, setError] = useState("");

  const selectedClaim = useMemo(
    () => audit.claims.find((claim) => claim.id === selectedClaimId) ?? audit.claims[0],
    [audit.claims, selectedClaimId]
  );

  const filteredClaims = useMemo(() => {
    const normalized = query.trim().toLowerCase();
    if (!normalized) {
      return audit.claims;
    }
    return audit.claims.filter(
      (claim) =>
        claim.text.toLowerCase().includes(normalized) ||
        claim.verdict.includes(normalized) ||
        claim.claimType.replaceAll("_", " ").includes(normalized)
    );
  }, [audit.claims, query]);

  const filteredCompanies = useMemo(() => {
    const normalized = query.trim().toLowerCase();
    return sectorComparison.filter((companyItem) => companyItem.company.toLowerCase().includes(normalized));
  }, [query]);

  useEffect(() => {
    if (filteredClaims.length && !filteredClaims.some((claim) => claim.id === selectedClaimId)) {
      setSelectedClaimId(filteredClaims[0].id);
    }
  }, [filteredClaims, selectedClaimId]);

  async function runAnalysis() {
    setError("");
    setStatus(
      selectedFile
        ? `Uploading ${selectedFile.name} and running claim verification...`
        : "Running extraction, retrieval, contradiction scoring..."
    );
    setIsAnalyzing(true);
    try {
      let response: Response;
      if (selectedFile) {
        const formData = new FormData();
        formData.append("company", company);
        formData.append("report_year", reportYear);
        formData.append("file", selectedFile);
        response = await fetch(`${apiBaseUrl}/api/analyze/pdf`, {
          method: "POST",
          body: formData
        });
      } else {
        response = await fetch(`${apiBaseUrl}/api/analyze/text`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            company,
            report_year: Number(reportYear),
            text: reportText
          })
        });
      }

      if (!response.ok) {
        const message = await response.text();
        throw new Error(message || `API returned ${response.status}`);
      }

      const payload = (await response.json()) as ApiAnalysisResponse;
      const nextAudit = mapApiAnalysisToAudit(payload);
      setAudit(nextAudit);
      setSelectedClaimId(nextAudit.claims[0]?.id ?? "");
      setJsonOpen(true);
      setStatus(
        `Analyzed ${nextAudit.summary.claimCount} claims for ${nextAudit.company}. Source links are attached to each evidence row.`
      );
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Analysis failed.");
      setStatus("Live API call failed. Check that FastAPI is running on port 8000.");
    } finally {
      setIsAnalyzing(false);
    }
  }

  async function copyJson() {
    const payload = JSON.stringify(audit, null, 2);
    await navigator.clipboard.writeText(payload);
    setStatus("JSON audit copied to clipboard.");
  }

  function downloadJson() {
    const blob = new Blob([JSON.stringify(audit, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${audit.company.toLowerCase().replaceAll(" ", "-")}-audit.json`;
    link.click();
    URL.revokeObjectURL(url);
    setStatus("JSON audit downloaded.");
  }

  function loadCompany(companyName: string) {
    setQuery(companyName);
    if (companyName === "Acme Energy") {
      setAudit(acmeAudit);
      setSelectedClaimId(acmeAudit.claims[0]?.id ?? "");
      setStatus("Loaded bundled Acme Energy audit.");
    } else {
      setStatus(`${companyName} is queued as a Phase 2 dataset. Paste its report text to analyze it live.`);
      setCompany(companyName);
      setAnalyzerOpen(true);
    }
  }

  const canRunAnalysis = selectedFile !== null || reportText.trim().length >= 20;

  return (
    <main className="workspace">
      <nav className="topbar">
        <div className="brand">
          <ShieldCheck size={24} aria-hidden="true" />
          <span>Carbon Lens AI</span>
        </div>
        <div className="nav-actions">
          <button
            className={`icon-button ${searchOpen ? "is-active" : ""}`}
            type="button"
            aria-label="Search companies"
            title="Search companies"
            onClick={() => setSearchOpen((open) => !open)}
          >
            {searchOpen ? <X size={18} /> : <Search size={18} />}
          </button>
          <button className="primary-button" type="button" onClick={() => setAnalyzerOpen((open) => !open)}>
            <FileUp size={18} />
            Analyze report
          </button>
        </div>
      </nav>

      {searchOpen ? (
        <section className="utility-panel" data-testid="search-panel">
          <label className="search-shell">
            <Search size={18} aria-hidden="true" />
            <input
              autoFocus
              placeholder="Search claims, verdicts, or companies"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
          </label>
          <div className="company-results">
            {filteredCompanies.map((item) => (
              <button type="button" key={item.company} onClick={() => loadCompany(item.company)}>
                <span>{item.company}</span>
                <strong>{item.score}</strong>
              </button>
            ))}
          </div>
        </section>
      ) : null}

      {analyzerOpen ? (
        <section className="analyzer-panel" data-testid="analyzer-panel">
          <div className="section-heading">
            <div>
              <span className="eyebrow">Live pipeline</span>
              <h2>Analyze Report Text</h2>
            </div>
            <button
              className="ghost-button"
              type="button"
              onClick={() => {
                setSelectedFile(null);
                setReportText(sampleReportText);
              }}
            >
              <FileSearch size={17} />
              Load sample
            </button>
          </div>
          <div className="form-grid">
            <label className="field">
              <span>Company</span>
              <input value={company} onChange={(event) => setCompany(event.target.value)} />
            </label>
            <label className="field">
              <span>Report year</span>
              <input value={reportYear} onChange={(event) => setReportYear(event.target.value)} inputMode="numeric" />
            </label>
          </div>
          <div className="upload-grid">
            <label className={`upload-dropzone ${selectedFile ? "has-file" : ""}`}>
              <input
                type="file"
                accept=".pdf,.txt,application/pdf,text/plain"
                onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
              />
              <FileText size={24} aria-hidden="true" />
              <strong>{selectedFile ? selectedFile.name : "Upload report PDF or TXT"}</strong>
              <span>{selectedFile ? `${Math.ceil(selectedFile.size / 1024)} KB selected` : "Use full report upload for the strongest audit."}</span>
            </label>
            {selectedFile ? (
              <button className="ghost-button clear-file-button" type="button" onClick={() => setSelectedFile(null)}>
                <X size={17} />
                Clear file
              </button>
            ) : null}
          </div>
          <label className="field">
            <span>Report excerpt fallback</span>
            <textarea
              className="report-textarea"
              value={reportText}
              onChange={(event) => setReportText(event.target.value)}
              rows={7}
            />
          </label>
          <div className="status-row">
            <button className="primary-button" type="button" disabled={isAnalyzing || !canRunAnalysis} onClick={runAnalysis}>
              {isAnalyzing ? <Loader2 className="spin" size={18} /> : <FileSearch size={18} />}
              {isAnalyzing ? "Analyzing" : selectedFile ? "Analyze uploaded report" : "Run text analysis"}
            </button>
            <span>{status}</span>
          </div>
          {error ? <p className="error-banner">{error}</p> : null}
        </section>
      ) : null}

      <section className="audit-band">
        <div className="audit-copy">
          <span className="eyebrow">{audit.sector} audit · FY {audit.reportYear}</span>
          <h1>{audit.company}</h1>
          <p>
            Claim-level sustainability audit with structured emissions lookup, science-target grounding,
            contradiction detection, and evidence-backed scoring.
          </p>
        </div>
        <CredibilityRing score={audit.aggregateScore} />
        <MetricStrip summary={audit.summary} />
      </section>

      <section className="analysis-grid">
        <div className="claim-column">
          <div className="section-heading">
            <div>
              <span className="eyebrow">Extracted claims</span>
              <h2>Report Assertions</h2>
            </div>
            <button className="ghost-button" type="button" onClick={() => setJsonOpen((open) => !open)}>
              <BarChart3 size={17} />
              JSON
            </button>
          </div>
          {jsonOpen ? (
            <div className="json-panel" data-testid="json-panel">
              <div className="json-actions">
                <button className="ghost-button" type="button" onClick={copyJson}>
                  <Clipboard size={16} />
                  Copy
                </button>
                <button className="ghost-button" type="button" onClick={downloadJson}>
                  <Download size={16} />
                  Download
                </button>
              </div>
              <pre>{JSON.stringify(audit, null, 2)}</pre>
            </div>
          ) : null}
          <div className="claim-list">
            {filteredClaims.length ? (
              filteredClaims.map((claim) => (
                <ClaimCard
                  claim={claim}
                  key={claim.id}
                  selected={claim.id === selectedClaim?.id}
                  onSelect={() => setSelectedClaimId(claim.id)}
                />
              ))
            ) : (
              <div className="empty-state">No matching claims. Clear the search to show the full audit.</div>
            )}
          </div>
        </div>
        {selectedClaim ? <EvidencePanel claim={selectedClaim} /> : <div className="empty-state">No claims found.</div>}
      </section>

      <section className="analytics-band">
        <div className="section-heading">
          <div>
            <span className="eyebrow">Analytics</span>
            <h2>Credibility Trend</h2>
          </div>
        </div>
        <ClaimTimeline points={audit.timeline} />
        <div className="sector-bars">
          {sectorComparison.map((item) => (
            <button className="sector-row sector-button" type="button" key={item.company} onClick={() => loadCompany(item.company)}>
              <span>{item.company}</span>
              <div className="bar-track">
                <span style={{ width: `${item.score}%` }} />
              </div>
              <strong>{item.score}</strong>
            </button>
          ))}
        </div>
      </section>
    </main>
  );
}
