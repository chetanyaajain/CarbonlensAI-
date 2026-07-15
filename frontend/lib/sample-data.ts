export type Verdict = "supported" | "unverified" | "contradicted" | "vague";

export type Evidence = {
  sourceType: "cdp" | "news" | "science" | "filing" | "registry" | "report";
  sourceName: string;
  excerpt: string;
  url?: string | null;
  nliLabel: "entailment" | "neutral" | "contradiction";
  confidence: number;
  explanation: string;
};

export type Claim = {
  id: string;
  text: string;
  claimType: string;
  verdict: Verdict;
  credibilityScore: number;
  scoreBreakdown: {
    specificity: number;
    evidenceAlignment: number;
    trendConsistency: number;
    scienceAlignment: number;
  };
  evidence: Evidence[];
};

export type Audit = {
  company: string;
  sector: string;
  reportYear: number;
  aggregateScore: number;
  summary: {
    claimCount: number;
    contradicted: number;
    unverified: number;
    supported: number;
    vague: number;
  };
  timeline: Array<{ year: string; score: number; contradicted: number }>;
  claims: Claim[];
};

export type ApiAnalysisResponse = {
  company: string;
  report_year: number | null;
  aggregate_score: number;
  summary: {
    claim_count: number;
    contradicted: number;
    unverified: number;
    supported: number;
    vague: number;
  };
  claims: Array<{
    id: string;
    text: string;
    claim_type: string;
    extraction_confidence: number;
    specificity_score: number;
    credibility_score: number;
    verdict: Verdict;
    score_breakdown: {
      specificity: number;
      evidence_alignment: number;
      trend_consistency: number;
      science_alignment: number;
    };
    evidence: Array<{
      source_type: "cdp" | "news" | "science" | "filing" | "registry" | "report";
      source_name: string;
      excerpt: string;
      url?: string | null;
      nli_label: "entailment" | "neutral" | "contradiction";
      nli_confidence: number;
      explanation: string;
    }>;
  }>;
};

export const acmeAudit = {
  company: "Acme Energy",
  sector: "Energy",
  reportYear: 2024,
  aggregateScore: 42,
  summary: {
    claimCount: 5,
    contradicted: 3,
    unverified: 1,
    supported: 0,
    vague: 1
  },
  timeline: [
    { year: "2021", score: 61, contradicted: 1 },
    { year: "2022", score: 55, contradicted: 2 },
    { year: "2023", score: 47, contradicted: 3 },
    { year: "2024", score: 42, contradicted: 3 }
  ],
  claims: [
    {
      id: "407ff37f094bf791",
      text: "Acme Energy reduced Scope 1 and Scope 2 greenhouse gas emissions by 30% between 2021 and 2023.",
      claimType: "quantitative_historical",
      verdict: "contradicted",
      credibilityScore: 36,
      scoreBreakdown: {
        specificity: 0.8,
        evidenceAlignment: 0.05,
        trendConsistency: 0.2,
        scienceAlignment: 0.5
      },
      evidence: [
        {
          sourceType: "cdp",
          sourceName: "CDP emissions disclosure 2021-2023",
          excerpt:
            "Acme Energy reported Scope 1+Scope 2 emissions changing from 1,500 tCO2e in 2021 to 1,780 tCO2e in 2023 (+18.7%).",
          url: "https://data.cdp.net/",
          nliLabel: "contradiction",
          confidence: 0.88,
          explanation:
            "The claim says operational emissions decreased, but the matched disclosure series increased."
        },
        {
          sourceType: "news",
          sourceName: "Analysts question Acme Energy emissions reduction claim",
          excerpt:
            "Public disclosure data reviewed by analysts showed Acme Energy's combined operational and value-chain emissions rose between 2021 and 2023.",
          url: "https://api.gdeltproject.org/api/v2/doc/doc?query=%22Acme%20Energy%22%20climate%20emissions&mode=artlist&format=html",
          nliLabel: "neutral",
          confidence: 0.55,
          explanation: "The article is directionally relevant but less precise than the CDP row."
        }
      ]
    },
    {
      id: "dd597d57d4afd316",
      text: "We will achieve net-zero emissions by 2040 across operations and our value chain.",
      claimType: "quantitative_target",
      verdict: "contradicted",
      credibilityScore: 31,
      scoreBreakdown: {
        specificity: 0.25,
        evidenceAlignment: 0.12,
        trendConsistency: 0.2,
        scienceAlignment: 0.2
      },
      evidence: [
        {
          sourceType: "science",
          sourceName: "SBTi target registry",
          excerpt: "Acme Energy SBTi status in the sample registry is 'not_approved'.",
          url: "https://sciencebasedtargets.org/companies-taking-action",
          nliLabel: "contradiction",
          confidence: 0.73,
          explanation:
            "The company states a net-zero target, but the registry does not show an approved science-based target."
        }
      ]
    },
    {
      id: "71a0d1eb21d5b25e",
      text: "Our Scope 3 emissions decreased 18% in 2023 because suppliers adopted cleaner logistics.",
      claimType: "quantitative_historical",
      verdict: "contradicted",
      credibilityScore: 34,
      scoreBreakdown: {
        specificity: 0.8,
        evidenceAlignment: 0.05,
        trendConsistency: 0.2,
        scienceAlignment: 0.5
      },
      evidence: [
        {
          sourceType: "cdp",
          sourceName: "CDP emissions disclosure 2022-2023",
          excerpt:
            "Acme Energy reported Scope 3 emissions changing from 8,100 tCO2e in 2022 to 9,200 tCO2e in 2023 (+13.6%).",
          url: "https://data.cdp.net/",
          nliLabel: "contradiction",
          confidence: 0.88,
          explanation:
            "The claim says Scope 3 emissions decreased, but the matched disclosure row increased."
        }
      ]
    },
    {
      id: "9c2f4a0e6ba3ac6d",
      text: "We are deeply committed to a greener future and responsible energy transition.",
      claimType: "qualitative_vague",
      verdict: "vague",
      credibilityScore: 28,
      scoreBreakdown: {
        specificity: 0.1,
        evidenceAlignment: 0.45,
        trendConsistency: 0.2,
        scienceAlignment: 0.5
      },
      evidence: [
        {
          sourceType: "science",
          sourceName: "Claim specificity rules",
          excerpt:
            "Aspirational language without a metric, baseline, timeframe, or methodology is not directly verifiable.",
          url: "https://www.ipcc.ch/report/ar6/wg3/",
          nliLabel: "neutral",
          confidence: 0.68,
          explanation: "The claim is too broad to validate against structured emissions data."
        }
      ]
    },
    {
      id: "b9e8711c872ac102",
      text: "In 2023, we installed methane monitoring systems across 80% of operated assets.",
      claimType: "process_claim",
      verdict: "unverified",
      credibilityScore: 57,
      scoreBreakdown: {
        specificity: 0.5,
        evidenceAlignment: 0.45,
        trendConsistency: 0.2,
        scienceAlignment: 0.5
      },
      evidence: [
        {
          sourceType: "news",
          sourceName: "Acme Energy expands LNG capital plan despite net-zero language",
          excerpt:
            "Acme Energy increased planned gas infrastructure spending by 12% while maintaining a 2040 net-zero commitment.",
          url: "https://api.gdeltproject.org/api/v2/doc/doc?query=%22Acme%20Energy%22%20net%20zero%20emissions&mode=artlist&format=html",
          nliLabel: "neutral",
          confidence: 0.55,
          explanation: "The external source does not independently verify the monitoring deployment claim."
        }
      ]
    }
  ] satisfies Claim[]
} satisfies Audit;

export const sectorComparison = [
  { company: "Acme Energy", score: 42, contradicted: 3, vague: 1 },
  { company: "NorthStar Cement", score: 58, contradicted: 1, vague: 2 },
  { company: "Verdant Retail", score: 74, contradicted: 0, vague: 1 }
];

export const sampleReportText =
  "Acme Energy reduced Scope 1 and Scope 2 greenhouse gas emissions by 30% between 2021 and 2023. We will achieve net-zero emissions by 2040 across operations and our value chain. Our Scope 3 emissions decreased 18% in 2023 because suppliers adopted cleaner logistics. We are deeply committed to a greener future and responsible energy transition. In 2023, we installed methane monitoring systems across 80% of operated assets.";

export function mapApiAnalysisToAudit(response: ApiAnalysisResponse): Audit {
  return {
    company: response.company,
    sector: "Live analysis",
    reportYear: response.report_year ?? new Date().getFullYear(),
    aggregateScore: response.aggregate_score,
    summary: {
      claimCount: response.summary.claim_count,
      contradicted: response.summary.contradicted,
      unverified: response.summary.unverified,
      supported: response.summary.supported,
      vague: response.summary.vague
    },
    timeline: [
      {
        year: String(response.report_year ?? new Date().getFullYear()),
        score: response.aggregate_score,
        contradicted: response.summary.contradicted
      }
    ],
    claims: response.claims.map((claim) => ({
      id: claim.id,
      text: claim.text,
      claimType: claim.claim_type,
      verdict: claim.verdict,
      credibilityScore: claim.credibility_score,
      scoreBreakdown: {
        specificity: claim.score_breakdown.specificity,
        evidenceAlignment: claim.score_breakdown.evidence_alignment,
        trendConsistency: claim.score_breakdown.trend_consistency,
        scienceAlignment: claim.score_breakdown.science_alignment
      },
      evidence: claim.evidence.map((item) => ({
        sourceType: item.source_type,
        sourceName: item.source_name,
        excerpt: item.excerpt,
        url: item.url,
        nliLabel: item.nli_label,
        confidence: item.nli_confidence,
        explanation: item.explanation
      }))
    }))
  };
}
