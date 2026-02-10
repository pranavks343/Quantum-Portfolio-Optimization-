export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          🌌 Quantum Optimization Portfolio
        </h1>
        <p className="text-lg text-gray-700 mb-8">
          Phase 1: Problem Specification & Validation ✅
        </p>
        
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <h2 className="text-2xl font-semibold mb-4">System Status</h2>
          <div className="space-y-3">
            <StatusItem label="Frontend" status="✅ Running" />
            <StatusItem label="Backend" status="✅ Running" />
            <StatusItem label="Problem Schemas" status="✅ Implemented" />
            <StatusItem label="Validation Logic" status="✅ Implemented" />
            <StatusItem label="Example Specs" status="✅ Created" />
            <StatusItem label="LangGraph" status="⏳ Pending" />
            <StatusItem label="MCP Server" status="⏳ Pending" />
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-semibold mb-4">Phase 1 Features</h2>
          <ul className="list-disc list-inside space-y-2 text-gray-700">
            <li>✅ JSON/YAML problem specification</li>
            <li>✅ Pydantic validation models</li>
            <li>✅ Constraint sanity checks</li>
            <li>✅ Portfolio selection example</li>
            <li>✅ Scheduling example</li>
            <li>✅ API endpoints for validation</li>
          </ul>
        </div>
      </div>
    </main>
  );
}

function StatusItem({ label, status }: { label: string; status: string }) {
  return (
    <div className="flex justify-between items-center p-3 bg-gray-50 rounded">
      <span className="font-medium text-gray-700">{label}</span>
      <span className="text-sm text-gray-600">{status}</span>
    </div>
  );
}