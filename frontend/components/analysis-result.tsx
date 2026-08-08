import type { AnalysisResponse } from "@/lib/types";

export function AnalysisResult({ result }: { result: AnalysisResponse }) {
  const { analysis, metadata } = result;
  const noMatch = result.status === "no_supported_issue";
  return (
    <section id="analysis" className={`results ${noMatch ? "no-match" : ""}`}>
      <div className="result-topline">
        <div><span className="step">STEP 02</span><h2>Analysis result</h2></div>
        <div className="metrics">
          <span><b>{metadata.sip_messages_detected}</b> SIP messages</span>
          <span><b>{metadata.call_flows_detected}</b> call flows</span>
          <span><b>{metadata.lines_processed}</b> lines</span>
        </div>
      </div>

      <article className="summary-card">
        <div className="status-icon">{noMatch ? "?" : "!"}</div>
        <div>
          <div className="result-label">ISSUE SUMMARY</div>
          <h3>{analysis.issue_summary}</h3>
          <div className="badges">
            {analysis.rule_id && <span>{analysis.rule_id}</span>}
            {analysis.confidence && <span>CONFIDENCE · {analysis.confidence.toUpperCase()}</span>}
          </div>
        </div>
      </article>

      <div className="result-grid">
        <article className="evidence-card">
          <div className="card-kicker">01 / EVIDENCE</div>
          {analysis.evidence.length ? analysis.evidence.map((item, index) => (
            <div className="evidence" key={`${item.line_start}-${index}`}>
              <span className="line-number">L{item.line_start}</span>
              <div><code>{item.excerpt}</code><p>{item.description}</p></div>
            </div>
          )) : <p className="empty-evidence">No evidence matched the five rules currently supported by V0.1.</p>}
        </article>
        <article className="detail-card root-cause">
          <div className="card-kicker">02 / ROOT CAUSE</div><p>{analysis.root_cause}</p>
        </article>
        <article className="detail-card explanation">
          <div className="card-kicker">03 / TECHNICAL EXPLANATION</div><p>{analysis.technical_explanation}</p>
        </article>
        <article className="detail-card recommendation">
          <div className="card-kicker">04 / RECOMMENDATION</div><p>{analysis.recommendation}</p>
        </article>
      </div>
      <div className="source-file"><span>ANALYZED FILE</span><code>{metadata.filename}</code></div>
    </section>
  );
}
