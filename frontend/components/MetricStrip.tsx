import { AlertTriangle, CheckCircle2, FileSearch, Gauge } from "lucide-react";

type MetricStripProps = {
  summary: {
    claimCount: number;
    contradicted: number;
    unverified: number;
    supported: number;
    vague: number;
  };
};

export function MetricStrip({ summary }: MetricStripProps) {
  const items = [
    { label: "claims", value: summary.claimCount, icon: FileSearch },
    { label: "contradicted", value: summary.contradicted, icon: AlertTriangle },
    { label: "supported", value: summary.supported, icon: CheckCircle2 },
    { label: "needs review", value: summary.unverified + summary.vague, icon: Gauge }
  ];

  return (
    <div className="metric-strip">
      {items.map((item) => {
        const Icon = item.icon;
        return (
          <div className="metric" key={item.label}>
            <Icon size={18} aria-hidden="true" />
            <strong>{item.value}</strong>
            <span>{item.label}</span>
          </div>
        );
      })}
    </div>
  );
}

