import { FormEvent, Fragment, useEffect, useState } from "react";
import { api } from "../api/client";
import AgentTrace from "../components/AgentTrace";
import ImageDropzone from "../components/ImageDropzone";
import ToolDetails, { type DiagnosisTools } from "../components/ToolDetails";
import VoiceRecorder from "../components/VoiceRecorder";

type Diagnosis = {
  answer: string;
  urgency: string;
  tools: DiagnosisTools;
  trace: string[];
};

type Props = {
  onOpenTickets?: () => void;
  onBusyChange?: (busy: boolean) => void;
};

const URGENCY_BADGE: Record<string, string> = {
  Critical: "border-[#fecaca] bg-[#fef2f2] text-[#bd0800]",
  Medium: "border-[#fed7aa] bg-[#fff4ed] text-[#c2410c]",
  Low: "border-[#a7f3d0] bg-[#ecfdf5] text-[#047857]",
};

const QUICK_EXAMPLES = [
  "Error E21, serial WM-1001, washer will not drain",
  "Error E11, serial WM-2002, water is not filling",
];

function renderInlineFormatting(line: string) {
  const tokens = line.split(/(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\s+p\.\d+\])/g);
  return tokens.map((part, idx) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      return (
        <strong key={idx} className="font-brex-display font-medium text-[#15191e]">
          {part.slice(2, -2)}
        </strong>
      );
    }
    if (part.startsWith("`") && part.endsWith("`") && part.length > 2) {
      return (
        <code
          key={idx}
          className="rounded bg-[#f3f3f7] px-1.5 py-0.5 text-[13px] text-[#15191e]"
        >
          {part.slice(1, -1)}
        </code>
      );
    }
    if (/^\[[^\]]+\s+p\.\d+\]$/.test(part)) {
      return (
        <span
          key={idx}
          className="mx-0.5 inline-block rounded bg-[#f3f3f7] px-1.5 py-0.5 text-[12px] font-medium text-[#60646c]"
        >
          {part.slice(1, -1)}
        </span>
      );
    }
    return <Fragment key={idx}>{part}</Fragment>;
  });
}

function FormattedAnswer({ text }: { text: string }) {
  const lines = text.split("\n");
  return (
    <div className="space-y-2 text-[15px] leading-[24px] tracking-[-0.28px] text-[#15191e]">
      {lines.map((raw, i) => {
        const trimmed = raw.trim();
        if (!trimmed) return <div key={i} className="h-1" />;
        const headingMatch = trimmed.match(/^#{1,3}\s+(.+)$/);
        if (headingMatch) {
          return (
            <h3 key={i} className="font-brex-display pt-2 text-[17px] leading-[24px] tracking-[-0.34px] text-[#15191e]">
              {renderInlineFormatting(headingMatch[1])}
            </h3>
          );
        }
        const isBullet = trimmed.startsWith("- ") || trimmed.startsWith("• ");
        const clean = isBullet ? trimmed.slice(2) : trimmed;
        return (
          <p key={i} className={isBullet ? "pl-4 before:mr-2 before:text-[#ff3d00] before:content-['•']" : ""}>
            {renderInlineFormatting(clean)}
          </p>
        );
      })}
    </div>
  );
}

export default function Dashboard({ onOpenTickets, onBusyChange }: Props) {
  const [text, setText] = useState("");
  const [image, setImage] = useState<File | null>(null);
  const [audio, setAudio] = useState<Blob | null>(null);
  const [result, setResult] = useState<Diagnosis | null>(null);
  const [createdTicketId, setCreatedTicketId] = useState<number | null>(null);
  const [ticketError, setTicketError] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [elapsedSec, setElapsedSec] = useState(0);
  const [creatingTicket, setCreatingTicket] = useState(false);

  useEffect(() => {
    onBusyChange?.(busy);
    return () => onBusyChange?.(false);
  }, [busy, onBusyChange]);

  useEffect(() => {
    if (!busy) {
      setElapsedSec(0);
      return;
    }
    const started = Date.now();
    const timer = window.setInterval(() => {
      setElapsedSec(Math.floor((Date.now() - started) / 1000));
    }, 250);
    return () => window.clearInterval(timer);
  }, [busy]);

  async function diagnose(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setTicketError(null);
    setCreatedTicketId(null);
    setResult(null);
    setBusy(true);

    try {
      const form = new FormData();
      if (text.trim()) form.append("text", text.trim());
      if (image) form.append("image", image);
      if (audio) form.append("audio", audio, "voice.webm");
      setResult(await api<Diagnosis>("/diagnose", { method: "POST", body: form }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Diagnosis failed");
    } finally {
      setBusy(false);
    }
  }

  async function createTicket() {
    if (!result) return;
    setTicketError(null);
    setCreatingTicket(true);

    const trimmedInput = text.trim();
    const firstLine = result.answer
      .split("\n")
      .map((line) => line.replace(/^[#*\-\s]+/, "").replace(/\*\*/g, "").trim())
      .find((line) => line.length >= 3);
    const summary =
      trimmedInput.length >= 3
        ? trimmedInput.slice(0, 500)
        : (firstLine ?? "Appliance service request").slice(0, 500);

    try {
      const created = await api<{ id: number }>("/tickets", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ summary, urgency: result.urgency }),
      });
      setCreatedTicketId(created.id);
    } catch (err) {
      setTicketError(err instanceof Error ? err.message : "Could not create service ticket");
    } finally {
      setCreatingTicket(false);
    }
  }

  const canDiagnose = !busy && (!!text.trim() || !!image || !!audio);
  const badgeStyle = result
    ? URGENCY_BADGE[result.urgency] ?? "border-[rgba(66,87,138,0.15)] bg-[#f3f3f7] text-[#60646c]"
    : "";

  return (
    <div className="animate-brex-fade-up">
      <section className="border-b border-[rgba(66,87,138,0.15)] bg-[#f8f8f8]">
        <div className="mx-auto max-w-[1280px] px-6 py-10 lg:px-12 lg:py-14">
          <div className="max-w-3xl">
            <p className="text-[12px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
              Diagnostic workspace
            </p>
            <h1 className="font-brex-display mt-2 text-[34px] leading-[38px] tracking-[-0.72px] text-[#15191e] sm:text-[44px] sm:leading-[48px] sm:tracking-[-0.88px]">
              Inspect a fault with your service manual.
            </h1>
            <p className="mt-2.5 text-[16px] leading-[24px] tracking-[-0.32px] text-[#60646c]">
              Enter an error code and serial number, upload a display photo, or record a quick voice note.
            </p>
          </div>

          <form
            onSubmit={diagnose}
            className="brex-card mt-8 p-5 sm:p-6"
            style={{ boxShadow: "0 10px 30px rgba(21, 25, 30, 0.05)" }}
          >
            <label htmlFor="diagnose-text" className="sr-only">
              Describe symptoms or error code
            </label>
            <textarea
              id="diagnose-text"
              className="brex-input min-h-[112px] resize-y !text-[15px] !leading-[22px]"
              rows={3}
              placeholder="Example: Error E21, serial WM-1001, washer pauses before draining..."
              value={text}
              onChange={(e) => setText(e.target.value)}
            />

            <div className="mt-3 flex flex-wrap items-center gap-2">
              <span className="text-[12px] tracking-[-0.2px] text-[#777e8b]">Try an example:</span>
              {QUICK_EXAMPLES.map((sample) => (
                <button
                  key={sample}
                  type="button"
                  onClick={() => setText(sample)}
                  className="cursor-pointer rounded-full border border-[rgba(66,87,138,0.15)] bg-[#f8f8f8] px-3 py-1 text-[12px] tracking-[-0.2px] text-[#60646c] transition-colors hover:border-[#15191e]/30 hover:bg-[#f3f3f7] hover:text-[#15191e]"
                >
                  {sample}
                </button>
              ))}
            </div>

            <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-[rgba(66,87,138,0.15)] pt-4">
              <div className="flex flex-wrap items-center gap-2.5">
                <ImageDropzone file={image} onFile={setImage} />
                <VoiceRecorder hasAudio={!!audio} onAudio={setAudio} />
              </div>

              <button className="brex-btn-primary !px-5 !py-2.5" type="submit" disabled={!canDiagnose}>
                {busy ? "Analyzing manual & tools..." : "Diagnose"}
              </button>
            </div>
          </form>

          {error && (
            <p
              role="alert"
              className="mt-4 rounded-lg border border-[#fecaca] bg-[#fef2f2] px-4 py-3 text-[14px] text-[#bd0800]"
            >
              {error}
            </p>
          )}
        </div>
      </section>

      <section className="bg-white">
        <div className="mx-auto max-w-[1280px] px-6 py-10 lg:px-12">
          {busy ? (
            <div className="brex-card animate-brex-appear p-6 sm:p-8">
              <div className="flex items-center justify-between gap-3 border-b border-[rgba(66,87,138,0.15)] pb-4">
                <div className="flex items-center gap-2.5">
                  <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-[#ff3d00]" />
                  <span className="font-brex-display text-[15px] tracking-[-0.3px] text-[#15191e]">
                    Running diagnosis...
                  </span>
                </div>
                <span className="text-[12px] tracking-[-0.2px] text-[#777e8b]">{elapsedSec}s</span>
              </div>
              <div className="mt-5 grid gap-3 sm:grid-cols-3">
                <div className="rounded-[10px] bg-[#f8f8f8] p-4">
                  <p className="text-[11px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
                    Step 1
                  </p>
                  <p className="mt-1 text-[13px] text-[#15191e]">Reading symptoms & triage</p>
                </div>
                <div className="rounded-[10px] bg-[#f8f8f8] p-4">
                  <p className="text-[11px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
                    Step 2
                  </p>
                  <p className="mt-1 text-[13px] text-[#15191e]">Searching service manual & tools</p>
                </div>
                <div className="rounded-[10px] bg-[#f8f8f8] p-4">
                  <p className="text-[11px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
                    Step 3
                  </p>
                  <p className="mt-1 text-[13px] text-[#15191e]">Preparing cited steps</p>
                </div>
              </div>
            </div>
          ) : result ? (
            <div className="brex-card animate-brex-appear p-6 sm:p-8">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[rgba(66,87,138,0.15)] pb-4">
                <div className="flex items-center gap-3">
                  <span className={`rounded-full border px-3 py-1 text-[12px] font-medium ${badgeStyle}`}>
                    {result.urgency} urgency
                  </span>
                  <span className="text-[13px] tracking-[-0.26px] text-[#60646c]">
                    Manual-grounded guidance
                  </span>
                </div>
              </div>

              <div className="mt-5">
                <FormattedAnswer text={result.answer} />
              </div>

              <div className="mt-6">
                <ToolDetails tools={result.tools} />
              </div>

              <div className="mt-6">
                <AgentTrace steps={result.trace} />
              </div>

              <div className="mt-6 flex flex-wrap items-center justify-between gap-4 rounded-[10px] bg-[#f3f3f7] p-4 sm:p-5">
                <div>
                  <p className="font-brex-display text-[15px] tracking-[-0.3px] text-[#15191e]">
                    {createdTicketId !== null
                      ? `Service ticket #${createdTicketId} created`
                      : "Need a technician or service record?"}
                  </p>
                  <p className="mt-0.5 text-[13px] tracking-[-0.26px] text-[#60646c]">
                    {createdTicketId !== null
                      ? "Saved to your service history with this diagnosis urgency."
                      : "Log this diagnosis as a tracked service ticket."}
                  </p>
                </div>

                {createdTicketId !== null ? (
                  onOpenTickets && (
                    <button
                      type="button"
                      onClick={onOpenTickets}
                      className="brex-link border-0 bg-transparent p-0"
                    >
                      View in My tickets
                      <span className="brex-arrow" aria-hidden="true">
                        →
                      </span>
                    </button>
                  )
                ) : (
                  <button
                    type="button"
                    onClick={createTicket}
                    disabled={creatingTicket}
                    className="brex-btn-primary"
                  >
                    {creatingTicket ? "Creating ticket..." : "Create service ticket"}
                  </button>
                )}
              </div>

              {ticketError && (
                <p
                  role="alert"
                  className="mt-3 rounded-lg border border-[#fecaca] bg-[#fef2f2] px-3 py-2 text-[13px] text-[#bd0800]"
                >
                  {ticketError}
                </p>
              )}
            </div>
          ) : (
            <div className="grid gap-4 md:grid-cols-3">
              <div className="brex-card p-6">
                <p className="text-[11px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
                  Step 01
                </p>
                <h2 className="font-brex-display mt-2 text-[18px] tracking-[-0.36px] text-[#15191e]">
                  Describe or snap the code
                </h2>
                <p className="mt-1.5 text-[14px] leading-[21px] tracking-[-0.28px] text-[#60646c]">
                  Include the error code and serial number if available, or drop a clear photo of the display.
                </p>
              </div>
              <div className="brex-card p-6">
                <p className="text-[11px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
                  Step 02
                </p>
                <h2 className="font-brex-display mt-2 text-[18px] tracking-[-0.36px] text-[#15191e]">
                  Review cited checks
                </h2>
                <p className="mt-1.5 text-[14px] leading-[21px] tracking-[-0.28px] text-[#60646c]">
                  Follow page-cited steps from your indexed service manual alongside warranty and part pricing.
                </p>
              </div>
              <div className="brex-card p-6">
                <p className="text-[11px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
                  Step 03
                </p>
                <h2 className="font-brex-display mt-2 text-[18px] tracking-[-0.36px] text-[#15191e]">
                  Create a ticket on demand
                </h2>
                <p className="mt-1.5 text-[14px] leading-[21px] tracking-[-0.28px] text-[#60646c]">
                  Tickets are only logged when you click Create service ticket after reviewing the result.
                </p>
              </div>
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
