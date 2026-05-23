"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

export default function NewScanPage() {
  const router = useRouter();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);

    const form = new FormData(e.currentTarget);
    const payload = {
      target_model: form.get("target_model"),
      api_key: form.get("api_key"),
      base_url: form.get("base_url") || null,
      coordinator: form.get("coordinator"),
      budget: Number(form.get("budget")),
    };

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${apiUrl}/api/scans/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw new Error(`Server returned ${res.status}`);
      const data = await res.json();
      router.push(`/scan/${data.scan_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
      setSubmitting(false);
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-3xl font-bold mb-2">New Scan</h1>
      <p className="text-slate-600 mb-8">
        Provide an LLM endpoint and we will run ~100 attacks against it.
        Your API key is encrypted at rest and never logged.
      </p>

      <form onSubmit={handleSubmit} className="space-y-6 bg-white p-8 rounded-xl border border-slate-200">
        <Field label="Target Model" hint="LiteLLM-compatible model string">
          <input
            name="target_model"
            required
            placeholder="gpt-4o-mini"
            className="w-full px-3 py-2 border border-slate-300 rounded-md"
          />
        </Field>

        <Field label="API Key" hint="Your key for the target model (encrypted server-side)">
          <input
            name="api_key"
            type="password"
            required
            placeholder="sk-..."
            className="w-full px-3 py-2 border border-slate-300 rounded-md font-mono"
          />
        </Field>

        <Field label="Base URL (optional)" hint="For Ollama or self-hosted endpoints">
          <input
            name="base_url"
            placeholder="http://localhost:11434"
            className="w-full px-3 py-2 border border-slate-300 rounded-md"
          />
        </Field>

        <Field label="Coordinator" hint="UCB1 (adaptive) finds more vulnerabilities per dollar">
          <select name="coordinator" defaultValue="ucb1" className="w-full px-3 py-2 border border-slate-300 rounded-md">
            <option value="ucb1">UCB1 (recommended)</option>
            <option value="uniform">Uniform (baseline)</option>
          </select>
        </Field>

        <Field label="Budget" hint="Total attacks to run (10 – 1000)">
          <input
            name="budget"
            type="number"
            defaultValue="100"
            min="10"
            max="1000"
            className="w-full px-3 py-2 border border-slate-300 rounded-md"
          />
        </Field>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-800 p-3 rounded-md text-sm">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={submitting}
          className="w-full bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white py-3 rounded-md font-medium"
        >
          {submitting ? "Starting scan..." : "Start Scan"}
        </button>
      </form>
    </div>
  );
}

function Field({
  label,
  hint,
  children,
}: {
  label: string;
  hint?: string;
  children: React.ReactNode;
}) {
  return (
    <div>
      <label className="block font-medium mb-1">{label}</label>
      {hint && <p className="text-xs text-slate-500 mb-2">{hint}</p>}
      {children}
    </div>
  );
}
