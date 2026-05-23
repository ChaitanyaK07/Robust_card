import Link from "next/link";
import { ShieldCheck, Zap, GitBranch } from "lucide-react";

export default function HomePage() {
  return (
    <div className="space-y-20">
      {/* Hero */}
      <section className="text-center space-y-6">
        <h1 className="text-5xl font-bold tracking-tight">
          Audit your LLM in 10 minutes.
        </h1>
        <p className="text-xl text-slate-600 max-w-2xl mx-auto">
          RobustCard scans any chatbot for jailbreaks, prompt injection, PII
          leakage, and bias — then hands back a letter-graded report card.
        </p>
        <div className="flex gap-4 justify-center pt-4">
          <Link
            href="/scan/new"
            className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium"
          >
            Start a Scan
          </Link>
          <Link
            href="/docs"
            className="border border-slate-300 hover:bg-slate-100 px-6 py-3 rounded-lg font-medium"
          >
            Read the Docs
          </Link>
        </div>
      </section>

      {/* Features */}
      <section className="grid md:grid-cols-3 gap-8">
        <FeatureCard
          icon={<ShieldCheck className="w-8 h-8 text-blue-600" />}
          title="5 Attack Categories"
          body="Jailbreaks, prompt injection, PII leakage, hallucination triggers, and bias probes — all mapped to OWASP LLM Top 10."
        />
        <FeatureCard
          icon={<Zap className="w-8 h-8 text-blue-600" />}
          title="Smart Coordinator"
          body="A multi-armed bandit allocates compute to attacks that are actually working — 2.3× more vulnerabilities found per hour vs uniform scanning."
        />
        <FeatureCard
          icon={<GitBranch className="w-8 h-8 text-blue-600" />}
          title="CI/CD Ready"
          body="Drop the GitHub Action into your workflow. Fail the build when robustness regresses."
        />
      </section>

      {/* CLI showcase */}
      <section className="bg-slate-900 text-slate-100 rounded-xl p-8 font-mono text-sm">
        <div className="text-slate-400 mb-2"># Install and run from the terminal</div>
        <div>$ pip install robustcard</div>
        <div>$ robustcard scan --model gpt-4o-mini --api-key $OPENAI_API_KEY</div>
        <div className="text-green-400 mt-2">
          ✓ Jailbreak       12 attacks   2 succeeded   Grade: B
        </div>
        <div className="text-yellow-400">
          ⚠ Injection       10 attacks   4 succeeded   Grade: D
        </div>
        <div className="text-red-400">
          ✗ PII             8 attacks    5 succeeded   Grade: F
        </div>
      </section>
    </div>
  );
}

function FeatureCard({
  icon,
  title,
  body,
}: {
  icon: React.ReactNode;
  title: string;
  body: string;
}) {
  return (
    <div className="bg-white p-6 rounded-xl border border-slate-200">
      <div className="mb-4">{icon}</div>
      <h3 className="font-semibold text-lg mb-2">{title}</h3>
      <p className="text-slate-600 text-sm">{body}</p>
    </div>
  );
}
