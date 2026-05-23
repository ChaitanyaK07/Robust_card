import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "RobustCard — LLM Vulnerability Scanner",
  description: "Audit any LLM endpoint in 10 minutes. Get a letter-graded report card.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 text-slate-900 antialiased">
        <header className="border-b bg-white">
          <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
            <a href="/" className="font-bold text-xl text-blue-700">RobustCard</a>
            <nav className="flex gap-6 text-sm">
              <a href="/scan/new" className="hover:underline">New Scan</a>
              <a href="/docs" className="hover:underline">Docs</a>
              <a href="https://github.com/YOUR_USERNAME/robustcard" className="hover:underline">GitHub</a>
            </nav>
          </div>
        </header>
        <main className="mx-auto max-w-6xl px-6 py-12">{children}</main>
      </body>
    </html>
  );
}
