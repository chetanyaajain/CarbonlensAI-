"use client";

type CredibilityRingProps = {
  score: number;
  size?: number;
};

export function CredibilityRing({ score, size = 164 }: CredibilityRingProps) {
  const radius = (size - 18) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="credibility-ring" style={{ width: size, height: size }}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} aria-label={`Credibility score ${score}`}>
        <circle className="ring-track" cx={size / 2} cy={size / 2} r={radius} />
        <circle
          className="ring-progress"
          cx={size / 2}
          cy={size / 2}
          r={radius}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
      </svg>
      <div className="ring-copy">
        <span>{score}</span>
        <small>credibility</small>
      </div>
    </div>
  );
}

