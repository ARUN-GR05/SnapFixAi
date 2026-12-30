import { useState } from "react";
import Navbar, { type Page } from "./components/Navbar";
import { useAuth } from "./context/AuthContext";
import AuthPage from "./pages/AuthPage";
import Dashboard from "./pages/Dashboard";
import TicketsPage from "./pages/TicketsPage";

export default function App() {
  const { authed } = useAuth();
  const [page, setPage] = useState<Page>("diagnose");
  const [resetNonce, setResetNonce] = useState(0);
  const [diagnosing, setDiagnosing] = useState(false);

  const startFreshDiagnosis = () => {
    setResetNonce((n) => n + 1);
    setPage("diagnose");
  };

  return (
    <div className="flex min-h-screen flex-col bg-[#f8f8f8] text-[#15191e]">
      <Navbar
        page={page}
        onPage={setPage}
        onNewDiagnosis={startFreshDiagnosis}
        diagnosing={diagnosing}
      />

      <main className="flex-1">
        {!authed ? (
          <AuthPage />
        ) : (
          <>
            <div className={page === "diagnose" ? "" : "hidden"}>
              <Dashboard
                key={resetNonce}
                onOpenTickets={() => setPage("tickets")}
                onBusyChange={setDiagnosing}
              />
            </div>
            {page === "tickets" && <TicketsPage onNewDiagnosis={startFreshDiagnosis} />}
          </>
        )}
      </main>

      <footer className="bg-[#000710] text-[#fcfcfd]">
        <div className="mx-auto max-w-[1280px] px-6 py-10 lg:px-12">
          <div className="flex flex-col gap-6 border-b border-white/10 pb-8 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="font-brex-display text-[16px] tracking-[-0.32px] text-[#fcfcfd]">
                SnapFix AI
              </p>
              <p className="mt-1 text-[13px] tracking-[-0.26px] text-[#8b8d98]">
                Manual-grounded fault diagnostics, warranty verification, and service tickets.
              </p>
            </div>
            {authed && (
              <div className="flex items-center gap-4 text-[13px] tracking-[-0.26px]">
                <button
                  type="button"
                  onClick={() => setPage("diagnose")}
                  className="cursor-pointer border-0 bg-transparent p-0 text-[#8b8d98] transition-colors hover:text-[#ff6b18]"
                >
                  Diagnose
                </button>
                <button
                  type="button"
                  onClick={() => setPage("tickets")}
                  className="cursor-pointer border-0 bg-transparent p-0 text-[#8b8d98] transition-colors hover:text-[#ff6b18]"
                >
                  My tickets
                </button>
              </div>
            )}
          </div>
          <p className="mt-6 text-[12px] leading-[18px] tracking-[-0.2px] text-[#8b8d98]">
            Citations come directly from indexed service manuals. Always verify high-voltage safety procedures before servicing an appliance.
          </p>
        </div>
      </footer>
    </div>
  );
}
