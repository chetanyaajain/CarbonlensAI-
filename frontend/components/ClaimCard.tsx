"use client";

import { AlertTriangle, CheckCircle2, ChevronRight, HelpCircle, MinusCircle } from "lucide-react";
import type { Claim, Verdict } from "@/lib/sample-data";

const verdictCopy: Record<Verdict, string> = {
  contradicted: "Contradicted",
  supported: "Supported",
  unverified: "Unverified",
  vague: "Vague"
};

const verdictIcons = {
  contradicted: AlertTriangle,
  supported: CheckCircle2,
  unverified: HelpCircle,
  vague: MinusCircle
};

type ClaimCardProps = {
  claim: Claim;
  selected: boolean;
  onSelect: () => void;
};

export function ClaimCard({ claim, selected, onSelect }: ClaimCardProps) {
  const Icon = verdictIcons[claim.verdict];

  return (
    <button className={`claim-card ${selected ? "is-selected" : ""}`} onClick={onSelect} type="button">
      <span className={`verdict-pill ${claim.verdict}`}>
        <Icon size={16} aria-hidden="true" />
        {verdictCopy[claim.verdict]}
      </span>
      <p>{claim.text}</p>
      <div className="claim-meta">
        <span>{claim.claimType.replaceAll("_", " ")}</span>
        <strong>{claim.credibilityScore}/100</strong>
      </div>
      <ChevronRight className="claim-chevron" size={18} aria-hidden="true" />
    </button>
  );
}

