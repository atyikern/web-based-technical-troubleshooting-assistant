"use client";

import { useState } from "react";
import { AnalysisResult } from "@/components/analysis-result";
import { LogUploadForm } from "@/components/log-upload-form";
import type { AnalysisResponse } from "@/lib/types";

export default function Home() {
  const [result, setResult] = useState<AnalysisResponse | null>(null);

  return (
    <main>
      <header className="topbar">
        <a className="brand" href="#top" aria-label="SignalTrace home">
          <span className="brand-mark"><i /><i /><i /></span>
          Signal<span>Trace</span>
        </a>
        <div className="scope"><span /> V0.1 · LOCAL MODE</div>
      </header>

      <div id="top" className="shell">
        <section className="hero">
          <div className="eyebrow"><span>01</span> Deterministic SIP diagnostics</div>
          <h1>Turn noisy call logs into <em>clear answers.</em></h1>
          <p>
            Upload a plain-text SIP log. SignalTrace correlates the call flow, identifies supported
            routing failures, and links every conclusion to exact source lines.
          </p>
          <div className="capabilities" aria-label="Supported detections">
            <span>AUTH FAILURE</span><span>ROUTE NOT FOUND</span><span>FORBIDDEN</span>
            <span>TIMEOUT</span><span>ROUTING LOOP</span>
          </div>
        </section>

        <section className="workspace" aria-label="Log analysis workspace">
          <div className="panel-heading">
            <div><span className="step">STEP 01</span><h2>Upload call log</h2></div>
            <span className="privacy">● PROCESSED IN MEMORY</span>
          </div>
          <LogUploadForm onResult={setResult} onReset={() => setResult(null)} />
        </section>

        {result && <AnalysisResult result={result} />}

        <footer>
          <span>SignalTrace / Technical Log Assistant</span>
          <span>Plain-text SIP logs only · No files retained</span>
        </footer>
      </div>
    </main>
  );
}
