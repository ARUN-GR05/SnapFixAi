import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import TicketCard, { type Ticket } from "../components/TicketCard";

type Props = {
  onNewDiagnosis?: () => void;
};

export default function TicketsPage({ onNewDiagnosis }: Props) {
  const [tickets, setTickets] = useState<Ticket[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const loadTickets = useCallback(() => {
    setLoading(true);
    setError(null);
    api<Ticket[]>("/tickets")
      .then(setTickets)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load tickets"))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    loadTickets();
  }, [loadTickets]);

  return (
    <div className="animate-brex-fade-up">
      <section className="border-b border-[rgba(66,87,138,0.15)] bg-[#f8f8f8]">
        <div className="mx-auto flex max-w-[1280px] flex-col gap-4 px-6 py-10 sm:flex-row sm:items-end sm:justify-between lg:px-12">
          <div>
            <p className="text-[12px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
              Service history
            </p>
            <h1 className="font-brex-display mt-2 text-[34px] leading-[38px] tracking-[-0.72px] text-[#15191e]">
              My service tickets
            </h1>
            <p className="mt-1.5 text-[15px] leading-[22px] tracking-[-0.3px] text-[#60646c]">
              Every ticket created from your diagnostics, ordered newest first.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2.5 self-start sm:self-auto">
            <button
              type="button"
              onClick={loadTickets}
              disabled={loading}
              className="brex-btn-secondary"
            >
              {loading ? "Refreshing..." : "Refresh"}
            </button>
            {onNewDiagnosis && (
              <button
                type="button"
                onClick={onNewDiagnosis}
                className="brex-btn-primary"
              >
                Run new diagnosis
              </button>
            )}
          </div>
        </div>
      </section>

      <section className="bg-white">
        <div className="mx-auto max-w-[1280px] px-6 py-10 lg:px-12">
          {error && (
            <p
              role="alert"
              className="mb-4 rounded-lg border border-[#fecaca] bg-[#fef2f2] px-4 py-3 text-[14px] text-[#bd0800]"
            >
              {error}
            </p>
          )}

          {tickets === null && !error && (
            <div className="brex-card p-8 text-center text-[14px] text-[#60646c]">
              Loading your tickets...
            </div>
          )}

          {tickets && tickets.length === 0 && (
            <div className="brex-card bg-[#f8f8f8] p-10 text-center">
              <h2 className="font-brex-display text-[20px] tracking-[-0.4px] text-[#15191e]">
                No service tickets yet
              </h2>
              <p className="mx-auto mt-2 max-w-md text-[14px] leading-[21px] tracking-[-0.28px] text-[#60646c]">
                Run a diagnosis first, review the manual troubleshooting steps, and click Create service ticket when you need technician support.
              </p>
              {onNewDiagnosis && (
                <button
                  type="button"
                  onClick={onNewDiagnosis}
                  className="brex-btn-primary mt-5"
                >
                  Diagnose an appliance
                </button>
              )}
            </div>
          )}

          {tickets && tickets.length > 0 && (
            <div className="space-y-3">
              {tickets.map((t) => (
                <TicketCard key={t.id} ticket={t} />
              ))}
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
