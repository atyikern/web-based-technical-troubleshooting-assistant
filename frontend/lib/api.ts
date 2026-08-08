import type { AnalysisResponse } from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function analyzeLog(file: File): Promise<AnalysisResponse> {
  const form = new FormData();
  form.append("file", file);
  const response = await fetch(`${API_URL}/api/analyze`, { method: "POST", body: form });
  if (!response.ok) {
    const payload = (await response.json().catch(() => null)) as
      | { detail?: { message?: string } | string }
      | null;
    const detail = payload?.detail;
    const message = typeof detail === "string" ? detail : detail?.message;
    throw new Error(message ?? "The log could not be analyzed. Please try again.");
  }
  return response.json() as Promise<AnalysisResponse>;
}
