import { Database, ExternalLink, FileText, Landmark, Newspaper, Scale } from "lucide-react";
import type { Claim, Evidence } from "@/lib/sample-data";

const sourceIcon = {
  cdp: Database,
  news: Newspaper,
  science: Scale,
  filing: Landmark,
  registry: FileText,
  report: FileText
};

type EvidencePanelProps = {
  claim: Claim;
};

export function EvidencePanel({ claim }: EvidencePanelProps) {
  return (
    <aside className="evidence-panel">
      <div className="panel-header">
        <span className={`verdict-dot ${claim.verdict}`} />
        <div>
          <h2>Evidence Trail</h2>
          <p>{claim.credibilityScore}/100 credibility score</p>
        </div>
      </div>
      <blockquote>{claim.text}</blockquote>
      <div className="score-grid">
        {Object.entries(claim.scoreBreakdown).map(([label, value]) => (
          <div key={label}>
            <span>{label.replace(/([A-Z])/g, " $1").toLowerCase()}</span>
            <strong>{Math.round(value * 100)}%</strong>
          </div>
        ))}
      </div>
      <div className="evidence-list">
        {claim.evidence.map((item) => (
          <EvidenceRow evidence={item} key={`${item.sourceName}-${item.excerpt}`} />
        ))}
      </div>
    </aside>
  );
}

function EvidenceRow({ evidence }: { evidence: Evidence }) {
  const Icon = sourceIcon[evidence.sourceType];
  return (
    <article className={`evidence-row ${evidence.nliLabel}`}>
      <div className="evidence-source">
        <Icon size={17} aria-hidden="true" />
        <span>{evidence.sourceName}</span>
        <strong>{Math.round(evidence.confidence * 100)}%</strong>
      </div>
      <p>{evidence.excerpt}</p>
      <small>{evidence.explanation}</small>
      {evidence.url ? (
        <a className="source-link" href={evidence.url} target="_blank" rel="noreferrer">
          <ExternalLink size={15} />
          Open verification source
        </a>
      ) : null}
    </article>
  );
}
