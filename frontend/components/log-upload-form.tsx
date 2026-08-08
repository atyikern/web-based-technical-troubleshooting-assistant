"use client";

import { ChangeEvent, DragEvent, useRef, useState } from "react";
import { analyzeLog } from "@/lib/api";
import type { AnalysisResponse } from "@/lib/types";

const MAX_BYTES = 5 * 1024 * 1024;

export function LogUploadForm({
  onResult,
  onReset,
}: {
  onResult: (result: AnalysisResponse) => void;
  onReset: () => void;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function selectFile(candidate?: File) {
    setError(null);
    onReset();
    if (!candidate) return;
    const suffix = candidate.name.toLowerCase();
    if (!suffix.endsWith(".log") && !suffix.endsWith(".txt")) {
      setFile(null);
      setError("Choose a plain-text .log or .txt file.");
      return;
    }
    if (candidate.size === 0 || candidate.size > MAX_BYTES) {
      setFile(null);
      setError(candidate.size === 0 ? "The selected file is empty." : "The file exceeds the 5 MB limit.");
      return;
    }
    setFile(candidate);
  }

  function handleChange(event: ChangeEvent<HTMLInputElement>) {
    selectFile(event.target.files?.[0]);
  }

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setDragging(false);
    selectFile(event.dataTransfer.files?.[0]);
  }

  async function submit() {
    if (!file || loading) return;
    setLoading(true);
    setError(null);
    try {
      onResult(await analyzeLog(file));
      setTimeout(() => document.getElementById("analysis")?.scrollIntoView({ behavior: "smooth" }), 50);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "The log could not be analyzed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="uploader-wrap">
      <div
        className={`dropzone ${dragging ? "is-dragging" : ""} ${file ? "has-file" : ""}`}
        onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
      >
        <input ref={inputRef} type="file" accept=".log,.txt,text/plain" onChange={handleChange} hidden />
        <div className="file-icon" aria-hidden="true"><span>LOG</span></div>
        {file ? (
          <>
            <h3>{file.name}</h3>
            <p>{(file.size / 1024).toFixed(1)} KB · Ready for analysis</p>
            <button className="text-button" type="button" onClick={() => inputRef.current?.click()}>Choose another file</button>
          </>
        ) : (
          <>
            <h3>Drop your SIP log here</h3>
            <p>Plain-text .log or .txt · Maximum file size 5 MB</p>
            <button className="browse-button" type="button" onClick={() => inputRef.current?.click()}>Browse files <span>↗</span></button>
          </>
        )}
      </div>
      {error && <div className="error" role="alert"><strong>Upload error</strong><span>{error}</span></div>}
      <button className="analyze-button" type="button" disabled={!file || loading} onClick={submit}>
        {loading ? <><span className="spinner" /> Analyzing call flow…</> : <>Analyze log <span>→</span></>}
      </button>
      <p className="retention-note"><span>◇</span> Your file is analyzed in memory and is never stored by the application.</p>
    </div>
  );
}
