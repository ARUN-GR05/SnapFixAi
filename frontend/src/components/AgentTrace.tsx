type Props = { steps: string[] };

export default function AgentTrace({ steps }: Props) {
  if (!steps.length) return null;

  return (
    <div className="border-t border-[rgba(66,87,138,0.15)] pt-4">
      <p className="mb-2 text-[11px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
        Diagnostic pipeline
      </p>
      <div className="flex flex-wrap items-center gap-1.5 text-[12px] tracking-[-0.2px] text-[#60646c]">
        {steps.map((step, i) => (
          <span key={i} className="inline-flex items-center gap-1.5">
            {i > 0 && <span className="text-[#b9bbc6]">→</span>}
            <span className="rounded-md bg-[#f3f3f7] px-2.5 py-1 text-[#15191e]">
              {step}
            </span>
          </span>
        ))}
      </div>
    </div>
  );
}
