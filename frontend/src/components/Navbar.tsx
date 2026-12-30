import { useAuth } from "../context/AuthContext";

export type Page = "diagnose" | "tickets";

type Props = {
  page: Page;
  onPage: (p: Page) => void;
  onNewDiagnosis?: () => void;
  diagnosing?: boolean;
};

export default function Navbar({ page, onPage, onNewDiagnosis, diagnosing }: Props) {
  const { authed, logout } = useAuth();

  return (
    <header
      className="sticky top-0 z-40 w-full bg-white"
      style={{ boxShadow: "0 1px 0 rgba(66, 87, 138, 0.15)" }}
    >
      <div className="mx-auto flex h-[60px] max-w-[1280px] items-center justify-between px-6 lg:px-12">
        <div className="flex items-center gap-8">
          <button
            type="button"
            onClick={() => onPage("diagnose")}
            className="flex cursor-pointer items-center gap-2.5 border-0 bg-transparent p-0 text-left"
          >
            <span className="flex h-7 w-7 items-center justify-center rounded-[7px] bg-[#15191e] text-white">
              <svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true">
                <path
                  d="M9.5 1.5L3.5 9H8L6.5 14.5L12.5 7H8L9.5 1.5Z"
                  fill="#ff3d00"
                />
              </svg>
            </span>
            <span className="font-brex-display text-[17px] tracking-[-0.34px] text-[#15191e]">
              SnapFix
            </span>
          </button>

          {authed && (
            <nav className="flex items-center gap-1" aria-label="Primary">
              <button
                type="button"
                onClick={() => onPage("diagnose")}
                className={`inline-flex cursor-pointer items-center gap-1.5 rounded-md px-3 py-1.5 text-[14px] leading-5 tracking-[-0.28px] transition-colors ${
                  page === "diagnose"
                    ? "bg-[#f3f3f7] font-medium text-[#15191e]"
                    : "text-[#60646c] hover:text-[#15191e]"
                }`}
              >
                <span>Diagnose</span>
                {diagnosing && (
                  <span
                    title="Diagnosis running"
                    className="h-2 w-2 animate-pulse rounded-full bg-[#ff3d00]"
                  />
                )}
              </button>
              <button
                type="button"
                onClick={() => onPage("tickets")}
                className={`cursor-pointer rounded-md px-3 py-1.5 text-[14px] leading-5 tracking-[-0.28px] transition-colors ${
                  page === "tickets"
                    ? "bg-[#f3f3f7] font-medium text-[#15191e]"
                    : "text-[#60646c] hover:text-[#15191e]"
                }`}
              >
                My tickets
              </button>
            </nav>
          )}
        </div>

        <div className="flex items-center gap-3">
          {authed ? (
            <>
              <button
                type="button"
                onClick={() => {
                  onNewDiagnosis?.();
                  onPage("diagnose");
                }}
                className="brex-btn-primary hidden sm:inline-flex !py-2 !px-3.5 !text-[13px]"
              >
                New diagnosis
              </button>
              <button
                type="button"
                onClick={logout}
                className="cursor-pointer rounded-md px-3 py-1.5 text-[14px] leading-5 tracking-[-0.28px] text-[#60646c] transition-colors hover:bg-[#f3f3f7] hover:text-[#15191e]"
              >
                Log out
              </button>
            </>
          ) : (
            <span className="text-[13px] tracking-[-0.26px] text-[#60646c]">
              Appliance Diagnostic Desk
            </span>
          )}
        </div>
      </div>
    </header>
  );
}
