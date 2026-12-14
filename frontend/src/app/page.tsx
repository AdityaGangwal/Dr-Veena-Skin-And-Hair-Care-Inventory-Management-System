export default function Home() {
  const modules = ["Inventory", "Sales", "Finance"];

  return (
    <main className="flex min-h-screen items-center justify-center bg-[#F8F5ED] p-6">
      <div className="w-full max-w-2xl rounded-2xl border border-[#E2E7E2] bg-white p-10 text-center shadow-sm">

        <p className="mb-4 text-sm font-semibold uppercase tracking-widest text-[#66736B]">
          Dr. Veena&apos;s Skin &amp; Hair Care
        </p>

        <h1 className="text-4xl font-bold text-[#173D32] sm:text-5xl">
          Veena Business OS
        </h1>

        <p className="mt-4 text-lg text-[#66736B]">
          Your unified business management platform.
        </p>

        <div className="my-8 h-px bg-[#E2E7E2]" />

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          {modules.map((module) => (
            <div
              key={module}
              className="rounded-xl bg-[#EDF1EB] p-4 font-medium text-[#173D32]"
            >
              {module}
            </div>
          ))}
        </div>

        <div className="mt-8 inline-flex items-center gap-2 rounded-full bg-[#EDF1EB] px-4 py-2 text-sm text-[#173D32]">
          <span className="h-2 w-2 rounded-full bg-green-600" />
          Frontend initialized
        </div>

        <p className="mt-6 text-xs text-[#66736B]">
          Version 0.1.0 | Development Build
        </p>

      </div>
    </main>
  );
}