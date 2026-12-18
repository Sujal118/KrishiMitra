function App() {
  return (
    <main className="min-h-screen bg-background text-text flex items-center justify-center p-6">
      <div className="w-full max-w-[1200px] flex flex-col items-center gap-6">
        <header className="text-center space-y-2">
          <h1 className="text-[32px] font-bold">KrishiMitra</h1>
          <p className="text-[16px]">
            Agricultural marketplace for farmers and buyers.
          </p>
        </header>

        <section
          aria-label="Theme token preview"
          className="w-full max-w-md bg-surface border border-border rounded-card shadow-card p-6 space-y-4"
        >
          <div className="flex items-start justify-between gap-3">
            <div>
              <h2 className="text-[20px] font-semibold">Onion — 500 kg</h2>
              <p className="text-[14px]">Nashik · ₹25.00 / kg</p>
            </div>
            <span className="inline-flex items-center px-3 py-1 rounded-pill border border-success text-success text-[12px] font-semibold">
              Available
            </span>
          </div>

          <div className="flex flex-wrap gap-2">
            <span className="inline-flex items-center px-3 py-1 rounded-pill border border-secondary text-secondary text-[12px] font-semibold">
              Pending
            </span>
            <span className="inline-flex items-center px-3 py-1 rounded-pill border border-warning text-warning text-[12px] font-semibold">
              Disputed
            </span>
            <span className="inline-flex items-center px-3 py-1 rounded-pill border border-error text-error text-[12px] font-semibold">
              Cancelled
            </span>
          </div>

          <button
            type="button"
            className="w-full min-h-[44px] px-4 rounded-input bg-primary text-on-primary text-[16px] font-semibold cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            Sell produce
          </button>
        </section>
      </div>
    </main>
  )
}

export default App
