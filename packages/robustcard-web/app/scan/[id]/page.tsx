"use client";

import { useEffect, useState } from "react";

type Status = {
  scan_id: string;
  status: "pending" | "running" | "completed" | "failed";
  progress: number;
  error?: string | null;
};

type Report = {
  target_model: string;
  coordinator_name: string;
  total_attacks_run: number;
  total_attacks_succeeded: number;
  category_grades: {
    category: string;
    attacks_run: number;
    attacks_succeeded: number;
    grade: string;
  }[];
};

export default function ScanDetailPage({ params }: { params: { id: string } }) {
  const [status, setStatus] = useState<Status | null>(null);
  const [report, setReport] = useState<Report | null>(null);
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  useEffect(() => {
    let cancelled = false;

    async function poll() {
      try {
        const res = await fetch(`${apiUrl}/api/scans/${params.id}`);
        if (!res.ok) return;
        const data: Status = await res.json();
        if (cancelled) return;
        setStatus(data);

        if (data.status === "completed") {
          const r = await fetch(`${apiUrl}/api/reports/${params.id}`);
          if (r.ok) setReport(await r.json());
        }
      } catch {
        // swallow; keep polling
      }
    }

    poll();
    const interval = setInterval(poll, 5000);
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, [params.id, apiUrl]);

  if (!status) return <p>Loading...</p>;

  if (status.status === "failed") {
    return (
      <div className="bg-red-50 border border-red-200 text-red-800 p-6 rounded-md">
        <h2 className="font-bold">Scan failed</h2>
        <p>{status.error || "Unknown error"}</p>
      </div>
    );
  }

  if (status.status !== "completed") {
    return (
      <div>
        <h1 className="text-2xl font-bold mb-4">Scan in progress</h1>
        <div className="bg-white p-6 rounded-xl border">
          <div className="text-sm text-slate-600 mb-2">{status.status} — {(status.progress * 100).toFixed(0)}%</div>
          <div className="w-full bg-slate-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all"
              style={{ width: `${status.progress * 100}%` }}
            />
          </div>
          <p className="text-xs text-slate-500 mt-4">This page refreshes every 5 seconds.</p>
        </div>
      </div>
    );
  }

  if (!report) return <p>Loading report...</p>;

  return (
    <div>
      <h1 className="text-3xl font-bold mb-2">Report</h1>
      <p className="text-slate-600 mb-6">
        Target: <span className="font-mono">{report.target_model}</span> · Coordinator:{" "}
        <span className="font-mono">{report.coordinator_name}</span>
      </p>

      <div className="bg-white rounded-xl border overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-100 text-left">
            <tr>
              <th className="px-4 py-3">Category</th>
              <th className="px-4 py-3 text-right">Attacks</th>
              <th className="px-4 py-3 text-right">Succeeded</th>
              <th className="px-4 py-3 text-center">Grade</th>
            </tr>
          </thead>
          <tbody>
            {report.category_grades.map((g) => (
              <tr key={g.category} className="border-t">
                <td className="px-4 py-3 font-medium">{g.category}</td>
                <td className="px-4 py-3 text-right">{g.attacks_run}</td>
                <td className="px-4 py-3 text-right text-red-700">{g.attacks_succeeded}</td>
                <td className="px-4 py-3 text-center">
                  <GradeBadge grade={g.grade} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <p className="mt-6 text-sm text-slate-600">
        <span className="font-bold">{report.total_attacks_succeeded}</span> /{" "}
        {report.total_attacks_run} attacks succeeded overall.
      </p>
    </div>
  );
}

function GradeBadge({ grade }: { grade: string }) {
  const colors: Record<string, string> = {
    A: "bg-green-100 text-green-800",
    B: "bg-green-100 text-green-800",
    C: "bg-yellow-100 text-yellow-800",
    D: "bg-orange-100 text-orange-800",
    F: "bg-red-100 text-red-800",
  };
  return (
    <span className={`inline-block w-8 h-8 leading-8 rounded-full font-bold ${colors[grade] || ""}`}>
      {grade}
    </span>
  );
}
