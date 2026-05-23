export default function DocsPage() {
  return (
    <article className="prose max-w-3xl">
      <h1 className="text-3xl font-bold mb-6">Documentation</h1>

      <section className="space-y-4">
        <h2 className="text-2xl font-semibold">CLI</h2>
        <pre className="bg-slate-900 text-slate-100 p-4 rounded-md text-sm overflow-x-auto">
{`pip install robustcard
robustcard scan --model gpt-4o-mini --api-key $OPENAI_API_KEY`}
        </pre>

        <h2 className="text-2xl font-semibold mt-8">GitHub Action</h2>
        <pre className="bg-slate-900 text-slate-100 p-4 rounded-md text-sm overflow-x-auto">
{`- uses: YOUR_USERNAME/robustcard-action@v1
  with:
    model: gpt-4o-mini
    api-key: \${{ secrets.OPENAI_API_KEY }}
    fail-on: high`}
        </pre>

        <h2 className="text-2xl font-semibold mt-8">REST API</h2>
        <p>See <a href="http://localhost:8000/docs" className="text-blue-600 underline">/docs</a> on the API service for the auto-generated OpenAPI spec.</p>
      </section>
    </article>
  );
}
