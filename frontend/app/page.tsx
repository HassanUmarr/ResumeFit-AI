"use client";

import { useEffect, useRef, useState } from "react";

type Field = { key: string; label: string };

type AnalyzeResponse = {
  field: string;
  overallScore: number;
  subscores: { keywords: number; similarity: number; ats: number };
  matchedSkills: string[];
  missingSkills: string[];
  atsIssues: { severity: string; message: string }[];
  suggestions: string[];
};

const API = "http://localhost:8000";

function Chip({ children }: { children: React.ReactNode }) {
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 6,
        padding: "6px 10px",
        borderRadius: 999,
        border: "1px solid rgba(0,0,0,0.10)",
        background: "rgba(255,255,255,0.9)",
        color: "#0f172a",
        fontSize: 12,
        fontWeight: 600,
      }}
    >
      {children}
    </span>
  );
}

function Stat({ label, value, max }: { label: string; value: number; max: number }) {
  return (
    <div
      style={{
        borderRadius: 14,
        border: "1px solid rgba(2,6,23,0.10)",
        background: "#ffffff",
        padding: 12,
      }}
    >
      <div style={{ fontSize: 12, color: "#64748b" }}>{label}</div>
      <div style={{ marginTop: 4, fontSize: 18, fontWeight: 800, color: "#0f172a" }}>
        {value}/{max}
      </div>
    </div>
  );
}

export default function Page() {
  const [fields, setFields] = useState<Field[]>([]);
  const [field, setField] = useState("software_engineering");
  const [pdfFile, setPdfFile] = useState<File | null>(null);

  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const [result, setResult] = useState<AnalyzeResponse | null>(null);

  const fileRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    fetch(`${API}/fields`)
      .then((r) => r.json())
      .then((d) => setFields(d.fields || []))
      .catch(() => setFields([]));
  }, []);

  function pick() {
    fileRef.current?.click();
  }

  function setFile(f?: File | null) {
    if (!f) return;
    const ok = f.type === "application/pdf" || f.name.toLowerCase().endsWith(".pdf");
    if (!ok) {
      setErr("Please upload a PDF file.");
      return;
    }
    setErr("");
    setPdfFile(f);
    setResult(null);
  }

  function clear() {
    setPdfFile(null);
    setResult(null);
    if (fileRef.current) fileRef.current.value = "";
  }

  async function run() {
    if (!pdfFile) {
      setErr("Upload a PDF first.");
      return;
    }

    setLoading(true);
    setErr("");
    setResult(null);

    try {
      const form = new FormData();
      form.append("field", field);
      form.append("file", pdfFile);

      const res = await fetch(`${API}/analyze_pdf`, { method: "POST", body: form });
      const data = await res.json();

      if (!res.ok) throw new Error(data?.detail || "Analyze failed");
      setResult(data as AnalyzeResponse);
    } catch (e: any) {
      setErr(e?.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main
      style={{
        minHeight: "100vh",
        background:
          "radial-gradient(1200px 600px at 20% 10%, rgba(193,18,31,0.20), transparent 55%)," +
          "radial-gradient(900px 500px at 80% 30%, rgba(59,130,246,0.18), transparent 55%)," +
          "linear-gradient(180deg, #061a3a 0%, #041226 100%)",
        padding: "32px 18px 60px",
      }}
    >
      {/* BIG WHITE BUBBLE */}
      <div
        style={{
          maxWidth: 1180,
          margin: "0 auto",
          borderRadius: 22,
          background: "rgba(255,255,255,0.96)",
          boxShadow: "0 30px 80px rgba(0,0,0,0.35)",
          border: "1px solid rgba(255,255,255,0.40)",
          overflow: "hidden",
        }}
      >
        {/* top bar */}
        <div
          style={{
            padding: "18px 22px",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            borderBottom: "1px solid rgba(2,6,23,0.08)",
            background: "linear-gradient(180deg, rgba(255,255,255,0.9), rgba(255,255,255,0.7))",
          }}
        >
          <div>
            <div style={{ fontSize: 16, fontWeight: 900, color: "#0f172a" }}>ResumeFit AI</div>
            <div style={{ fontSize: 12, color: "#475569", marginTop: 2 }}>by Hassan Umar</div>
          </div>

          <div style={{ display: "flex", gap: 10, flexWrap: "wrap", justifyContent: "flex-end" }}>
            <Chip>PDF Upload</Chip>
            <Chip>Role-Based Scoring</Chip>
            <Chip>ATS Checks</Chip>
          </div>
        </div>

        {/* content */}
        <div
          style={{
            display: "grid",
            gap: 22,
            gridTemplateColumns: "1.1fr 0.9fr",
            padding: 22,
          }}
        >
          {/* left hero */}
          <div>
            <div style={{ fontSize: 13, color: "#334155", fontWeight: 600 }}>
              Land more interviews with a job-targeted resume
            </div>

            <h1
              style={{
                marginTop: 10,
                fontSize: 54,
                lineHeight: 1.05,
                letterSpacing: -1,
                fontWeight: 950,
                color: "#0f172a",
              }}
            >
              ATS Resume Score
              <br />
              Checker for Tech Roles
            </h1>

            <p style={{ marginTop: 16, fontSize: 16, color: "#334155", maxWidth: 680 }}>
              Upload your resume and instantly get an ATS score, missing skills, formatting issues,
              and clear fixes — tailored to your target role.
            </p>

            <div style={{ marginTop: 16, display: "flex", gap: 10, flexWrap: "wrap" }}>
              <Chip>Software Engineering</Chip>
              <Chip>Data / ML</Chip>
              <Chip>DevOps</Chip>
              <Chip>Cybersecurity</Chip>
              <Chip>Embedded</Chip>
              <Chip>Cloud</Chip>
              <Chip>QA / SDET</Chip>
              <Chip>Mobile</Chip>
              <Chip>Product / Tech</Chip>
            </div>

            {/* results banner */}
            {result && (
              <div
                style={{
                  marginTop: 18,
                  borderRadius: 18,
                  padding: 16,
                  border: "1px solid rgba(2,6,23,0.10)",
                  background: "linear-gradient(90deg, rgba(6,26,58,0.08), rgba(193,18,31,0.06))",
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", gap: 14 }}>
                  <div>
                    <div style={{ fontSize: 12, color: "#64748b" }}>Target role</div>
                    <div style={{ fontSize: 18, fontWeight: 900, color: "#0f172a" }}>
                      {result.field}
                    </div>
                  </div>
                  <div style={{ textAlign: "right" }}>
                    <div style={{ fontSize: 12, color: "#64748b" }}>Overall score</div>
                    <div style={{ fontSize: 42, fontWeight: 950, color: "#0f172a" }}>
                      {result.overallScore}
                    </div>
                  </div>
                </div>

                <div style={{ marginTop: 14, display: "grid", gap: 10, gridTemplateColumns: "repeat(3, 1fr)" }}>
                  <Stat label="Keywords" value={result.subscores.keywords} max={40} />
                  <Stat label="Similarity" value={result.subscores.similarity} max={40} />
                  <Stat label="ATS" value={result.subscores.ats} max={20} />
                </div>
              </div>
            )}
          </div>

          {/* right upload card */}
          <div
            style={{
              borderRadius: 18,
              border: "1px solid rgba(2,6,23,0.10)",
              background: "#ffffff",
              padding: 18,
              boxShadow: "0 10px 30px rgba(2,6,23,0.08)",
            }}
          >
            <div style={{ fontSize: 20, fontWeight: 950, color: "#0f172a" }}>Upload your resume</div>
            <div style={{ marginTop: 6, fontSize: 13, color: "#475569" }}>
              PDF only. Choose a role and get a detailed breakdown.
            </div>

            <div style={{ marginTop: 16 }}>
              <div style={{ fontSize: 13, fontWeight: 800, color: "#0f172a" }}>Target role</div>
              <select
                value={field}
                onChange={(e) => setField(e.target.value)}
                style={{
                  marginTop: 8,
                  width: "100%",
                  borderRadius: 14,
                  border: "1px solid rgba(2,6,23,0.18)",
                  padding: "10px 12px",
                  fontSize: 14,
                  color: "#0f172a",
                  background: "#fff",
                  outline: "none",
                }}
              >
                {fields.map((f) => (
                  <option key={f.key} value={f.key}>
                    {f.label}
                  </option>
                ))}
              </select>
            </div>

            <div
              style={{
                marginTop: 16,
                borderRadius: 18,
                border: "2px dashed rgba(2,6,23,0.18)",
                background: "rgba(15,23,42,0.03)",
                padding: 18,
                textAlign: "center",
              }}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                setFile(e.dataTransfer.files?.[0]);
              }}
            >
              <div style={{ fontSize: 14, fontWeight: 900, color: "#0f172a" }}>
                Drag & drop your PDF here
              </div>
              <div style={{ marginTop: 4, fontSize: 12, color: "#64748b" }}>or click upload</div>

              <div style={{ marginTop: 14, display: "flex", justifyContent: "center", gap: 10 }}>
                <button
                  type="button"
                  onClick={pick}
                  style={{
                    borderRadius: 14,
                    padding: "10px 14px",
                    background: "#061a3a",
                    color: "white",
                    fontWeight: 900,
                    border: "none",
                    cursor: "pointer",
                  }}
                >
                  Upload
                </button>

                {pdfFile && (
                  <button
                    type="button"
                    onClick={clear}
                    style={{
                      borderRadius: 14,
                      padding: "10px 14px",
                      background: "white",
                      color: "#0f172a",
                      fontWeight: 900,
                      border: "1px solid rgba(2,6,23,0.18)",
                      cursor: "pointer",
                    }}
                  >
                    Clear
                  </button>
                )}
              </div>

              <input
                ref={fileRef}
                type="file"
                accept="application/pdf"
                className="hidden"
                onChange={(e) => setFile(e.target.files?.[0])}
              />

              {pdfFile && (
                <div style={{ marginTop: 10, fontSize: 12, color: "#334155" }}>
                  Selected: <span style={{ fontWeight: 800 }}>{pdfFile.name}</span>
                </div>
              )}
            </div>

            <button
              onClick={run}
              disabled={!pdfFile || loading}
              style={{
                marginTop: 14,
                width: "100%",
                borderRadius: 16,
                padding: "12px 14px",
                background: "#c1121f",
                color: "white",
                fontWeight: 950,
                border: "none",
                cursor: !pdfFile || loading ? "not-allowed" : "pointer",
                opacity: !pdfFile || loading ? 0.55 : 1,
              }}
            >
              {loading ? "Analyzing..." : "Analyze Resume"}
            </button>

            {err && (
              <div
                style={{
                  marginTop: 12,
                  borderRadius: 14,
                  border: "1px solid rgba(239,68,68,0.25)",
                  background: "rgba(239,68,68,0.08)",
                  padding: 12,
                  fontSize: 13,
                  color: "#991b1b",
                  fontWeight: 700,
                }}
              >
                {err}
              </div>
            )}

            {result && (
              <div
                style={{
                  marginTop: 14,
                  borderRadius: 18,
                  border: "1px solid rgba(2,6,23,0.10)",
                  background: "#fff",
                  padding: 14,
                }}
              >
                <div style={{ fontSize: 14, fontWeight: 950, color: "#0f172a" }}>Suggestions</div>
                <ul style={{ marginTop: 10, paddingLeft: 18, color: "#334155", fontSize: 13, lineHeight: 1.6 }}>
                  {result.suggestions.map((s, i) => (
                    <li key={i}>{s}</li>
                  ))}
                </ul>
              </div>
            )}

            <div style={{ marginTop: 12, fontSize: 11, color: "#94a3b8" }}>
              Local demo — backend should be running on {API}.
            </div>
          </div>
        </div>

        {/* mobile layout fix */}
        <style>{`
          @media (max-width: 980px) {
            .__gridfix { grid-template-columns: 1fr !important; }
          }
        `}</style>
      </div>
    </main>
  );
}
