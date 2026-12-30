export type WarrantyTool = {
  found: boolean;
  active?: boolean;
  expires_on?: string;
};

export type PartTool = {
  found: boolean;
  part?: string;
  price_inr?: number;
};

export type DiagnosisTools = {
  warranty?: WarrantyTool;
  part?: PartTool;
};

export default function ToolDetails({ tools }: { tools: DiagnosisTools }) {
  const { warranty, part } = tools;
  if (!warranty && !part) return null;

  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {warranty && (
        <div className="rounded-[10px] border border-[rgba(66,87,138,0.15)] bg-[#f8f8f8] p-4">
          <p className="text-[11px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
            Warranty lookup
          </p>
          {warranty.found ? (
            <div className="mt-1.5 flex items-baseline justify-between gap-2">
              <span
                className={`text-[15px] font-medium tracking-[-0.3px] ${
                  warranty.active ? "text-[#047857]" : "text-[#bd0800]"
                }`}
              >
                {warranty.active ? "Active coverage" : "Expired coverage"}
              </span>
              {warranty.expires_on && (
                <span className="text-[12px] tracking-[-0.2px] text-[#60646c]">
                  {warranty.active ? "Ends " : "Ended "}
                  {warranty.expires_on}
                </span>
              )}
            </div>
          ) : (
            <p className="mt-1.5 text-[14px] tracking-[-0.28px] text-[#60646c]">
              No serial record matched
            </p>
          )}
        </div>
      )}

      {part && (
        <div className="rounded-[10px] border border-[rgba(66,87,138,0.15)] bg-[#f8f8f8] p-4">
          <p className="text-[11px] font-medium tracking-[0.04em] text-[#777e8b] uppercase">
            Part reference
          </p>
          {part.found ? (
            <div className="mt-1.5 flex items-baseline justify-between gap-2">
              <span className="text-[15px] font-medium capitalize tracking-[-0.3px] text-[#15191e]">
                {part.part ?? "Replacement part"}
              </span>
              {part.price_inr !== undefined && (
                <span className="font-brex-display text-[15px] tracking-[-0.3px] text-[#15191e]">
                  ₹{part.price_inr.toLocaleString("en-IN")}
                </span>
              )}
            </div>
          ) : (
            <p className="mt-1.5 text-[14px] tracking-[-0.28px] text-[#60646c]">
              No matching catalog part
            </p>
          )}
        </div>
      )}
    </div>
  );
}
