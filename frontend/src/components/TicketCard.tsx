export type Ticket = {
  id: number;
  summary: string;
  urgency: string;
  created_at: string;
};

const URGENCY_STYLES: Record<string, string> = {
  Critical: "border-[#fecaca] bg-[#fef2f2] text-[#bd0800]",
  Medium: "border-[#fed7aa] bg-[#fff4ed] text-[#c2410c]",
  Low: "border-[#a7f3d0] bg-[#ecfdf5] text-[#047857]",
};

export default function TicketCard({ ticket }: { ticket: Ticket }) {
  const pillStyle =
    URGENCY_STYLES[ticket.urgency] ?? "border-[rgba(66,87,138,0.15)] bg-[#f3f3f7] text-[#60646c]";

  const created = Number.isNaN(Date.parse(ticket.created_at))
    ? ticket.created_at
    : new Date(ticket.created_at).toLocaleString();

  return (
    <article className="brex-card brex-card-hover p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <span className="font-brex-display text-[13px] tracking-[-0.26px] text-[#777e8b]">
            Ticket #{ticket.id}
          </span>
          <span className={`rounded-full border px-2.5 py-0.5 text-[12px] font-medium ${pillStyle}`}>
            {ticket.urgency}
          </span>
        </div>
        <time className="text-[12px] tracking-[-0.2px] text-[#777e8b]">{created}</time>
      </div>
      <p className="mt-3 text-[15px] leading-[22px] tracking-[-0.3px] text-[#15191e]">
        {ticket.summary}
      </p>
    </article>
  );
}
