import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from "recharts";

const COLORS = ["#16a34a", "#e5e7eb"];

export default function ResultCard({ filename, data }) {
  const score = data.match_score ?? 0;
  const chartData = [
    { name: "Match", value: score },
    { name: "Gap", value: 100 - score },
  ];

  return (
    <div className="result-card">
      <div className="result-top">
        <div>
          <h3>{data.candidate_name || filename}</h3>
          <p className="filename">{filename}</p>
        </div>
        <div className="score-chart">
          <ResponsiveContainer width={100} height={100}>
            <PieChart>
              <Pie
                data={chartData}
                dataKey="value"
                innerRadius={30}
                outerRadius={45}
                startAngle={90}
                endAngle={-270}
              >
                {chartData.map((entry, i) => (
                  <Cell key={i} fill={COLORS[i]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
          <div className="score-label">{score}/100</div>
        </div>
      </div>

      <Section title="Matched Skills">
        <TagList items={data.matched_skills} tone="good" />
      </Section>

      <Section title="Strengths">
        <ul>{(data.strengths || []).map((s, i) => <li key={i}>{s}</li>)}</ul>
      </Section>

      <Section title="Missing Skills">
        <TagList items={data.missing_skills} tone="bad" />
      </Section>

      <Section title="Recommended Interview Questions">
        <ol>{(data.interview_questions || []).map((q, i) => <li key={i}>{q}</li>)}</ol>
      </Section>

      <Section title="Hiring Recommendation">
        <p>{data.hiring_recommendation}</p>
      </Section>

      <Section title="Role Recommendations">
        <TagList items={data.role_recommendations} tone="neutral" />
      </Section>

      <Section title="Training Recommendations">
        <ul>{(data.training_recommendations || []).map((t, i) => <li key={i}>{t}</li>)}</ul>
      </Section>
    </div>
  );
}

function Section({ title, children }) {
  return (
    <div className="section">
      <h4>{title}</h4>
      {children}
    </div>
  );
}

function TagList({ items = [], tone }) {
  if (!items.length) return <p className="muted">None listed</p>;
  return (
    <div className="tags">
      {items.map((item, i) => (
        <span key={i} className={`tag tag-${tone}`}>{item}</span>
      ))}
    </div>
  );
}
