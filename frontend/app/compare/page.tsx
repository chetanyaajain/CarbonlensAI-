import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { sectorComparison } from "@/lib/sample-data";

export default function ComparePage() {
  return (
    <main className="workspace compact-page">
      <Link className="ghost-button compact-link" href="/">
        <ArrowLeft size={17} />
        Dashboard
      </Link>
      <section className="analytics-band">
        <div className="section-heading">
          <div>
            <span className="eyebrow">Sector comparison</span>
            <h1>Claim Credibility</h1>
          </div>
        </div>
        <div className="sector-bars large">
          {sectorComparison.map((item) => (
            <div className="sector-row" key={item.company}>
              <span>{item.company}</span>
              <div className="bar-track">
                <span style={{ width: `${item.score}%` }} />
              </div>
              <strong>{item.score}</strong>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}

