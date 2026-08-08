import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AnalysisResult } from "./analysis-result";

describe("AnalysisResult", () => {
  it("shows every required result section and exact evidence line", () => {
    render(<AnalysisResult result={{
      status: "finding",
      analysis: {
        rule_id: "SIP-FORBIDDEN", severity: "high", confidence: "high",
        issue_summary: "The call was rejected.",
        evidence: [{ line_start: 5, line_end: 5, excerpt: "SIP/2.0 403 Forbidden", description: "Final rejection." }],
        root_cause: "The peer denied the request.",
        technical_explanation: "The request was understood and refused.",
        recommendation: "Review route permissions.",
      },
      metadata: { filename: "synthetic.log", lines_processed: 8, sip_messages_detected: 2, call_flows_detected: 1 },
    }} />);

    expect(screen.getByText("ISSUE SUMMARY")).toBeInTheDocument();
    expect(screen.getByText("01 / EVIDENCE")).toBeInTheDocument();
    expect(screen.getByText("02 / ROOT CAUSE")).toBeInTheDocument();
    expect(screen.getByText("03 / TECHNICAL EXPLANATION")).toBeInTheDocument();
    expect(screen.getByText("04 / RECOMMENDATION")).toBeInTheDocument();
    expect(screen.getByText("L5")).toBeInTheDocument();
  });
});
