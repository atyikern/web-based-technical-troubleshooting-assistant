export interface Evidence {
  line_start: number;
  line_end: number;
  excerpt: string;
  description: string;
}

export interface Analysis {
  rule_id: string | null;
  severity: "high" | "medium" | "low" | null;
  confidence: "high" | "medium" | "low" | null;
  issue_summary: string;
  evidence: Evidence[];
  root_cause: string;
  technical_explanation: string;
  recommendation: string;
}

export interface AnalysisResponse {
  status: "finding" | "no_supported_issue";
  analysis: Analysis;
  metadata: {
    filename: string;
    lines_processed: number;
    sip_messages_detected: number;
    call_flows_detected: number;
  };
}
