type TimelinePoint = {
  year: string;
  score: number;
  contradicted: number;
};

export function ClaimTimeline({ points }: { points: TimelinePoint[] }) {
  return (
    <div className="timeline">
      {points.map((point) => (
        <div className="timeline-point" key={point.year}>
          <div className="timeline-stem">
            <span style={{ height: `${Math.max(point.score, 8)}%` }} />
          </div>
          <strong>{point.score}</strong>
          <span>{point.year}</span>
          <small>{point.contradicted} flags</small>
        </div>
      ))}
    </div>
  );
}

