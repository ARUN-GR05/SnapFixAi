import { FormEvent, useState } from "react";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

const HIGHLIGHTS = [
  {
    title: "Manual-cited answers",
    detail: "Reads indexed service manuals page by page so troubleshooting steps match your model.",
  },
  {
    title: "Photo and voice triage",
    detail: "Upload an appliance error display photo or describe symptoms to classify urgency automatically.",
  },
  {
    title: "Warranty and part checks",
    detail: "Verifies serial warranty coverage and replacement part pricing before you book a technician.",
  },
];

export default function AuthPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function submit(mode: "login" | "register", e?: FormEvent) {
    e?.preventDefault();
    setError(null);

    if (!email.trim()) {
      setError("Enter your email address.");
      return;
    }
    if (password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }

    setLoading(true);
    try {
      const res = await api<{ access_token: string }>(`/auth/${mode}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: email.trim(), password }),
      });
      login(res.access_token);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="animate-brex-fade-up">
      <section className="border-b border-[rgba(66,87,138,0.15)] bg-[#f8f8f8]">
        <div className="mx-auto grid max-w-[1280px] gap-12 px-6 py-14 lg:grid-cols-12 lg:items-center lg:px-12 lg:py-20">
          <div className="lg:col-span-7">
            <span className="inline-flex items-center gap-2 rounded-full border border-[rgba(66,87,138,0.15)] bg-white px-3 py-1 text-[12px] font-medium tracking-[-0.24px] text-[#60646c]">
              <span className="h-1.5 w-1.5 rounded-full bg-[#ff3d00]" />
              Grounded appliance service diagnostics
            </span>
            <h1 className="font-brex-display mt-5 text-[42px] leading-[46px] tracking-[-1.0px] text-[#15191e] sm:text-[56px] sm:leading-[60px] sm:tracking-[-1.12px]">
              Diagnose appliance faults with precision.
            </h1>
            <p className="mt-4 max-w-xl text-[18px] leading-[26px] tracking-[-0.36px] text-[#60646c]">
              Turn error codes, panel photos, and symptom notes into manual-cited repair steps,
              warranty status, and service tickets in seconds.
            </p>
          </div>

          <div className="lg:col-span-5">
            <form
              onSubmit={(e) => submit("login", e)}
              className="brex-card p-6 sm:p-8"
              style={{ boxShadow: "0 10px 30px rgba(21, 25, 30, 0.06)" }}
            >
              <h2 className="font-brex-display text-[22px] leading-[28px] tracking-[-0.44px] text-[#15191e]">
                Sign in to SnapFix
              </h2>
              <p className="mt-1 text-[14px] leading-5 tracking-[-0.28px] text-[#60646c]">
                Access diagnostics and track your service tickets.
              </p>

              <div className="mt-6 space-y-4">
                <div>
                  <label
                    htmlFor="auth-email"
                    className="mb-1.5 block text-[13px] font-medium tracking-[-0.26px] text-[#15191e]"
                  >
                    Email address
                  </label>
                  <input
                    id="auth-email"
                    className="brex-input"
                    type="email"
                    placeholder="you@example.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                  />
                </div>

                <div>
                  <label
                    htmlFor="auth-password"
                    className="mb-1.5 block text-[13px] font-medium tracking-[-0.26px] text-[#15191e]"
                  >
                    Password
                  </label>
                  <input
                    id="auth-password"
                    className="brex-input"
                    type="password"
                    placeholder="At least 8 characters"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    minLength={8}
                    required
                  />
                </div>
              </div>

              {error && (
                <p
                  role="alert"
                  className="mt-4 rounded-lg border border-[#fecaca] bg-[#fef2f2] px-3 py-2 text-[13px] leading-5 text-[#bd0800]"
                >
                  {error}
                </p>
              )}

              <div className="mt-6 flex flex-col gap-2.5 sm:flex-row">
                <button
                  className="brex-btn-primary flex-1 !py-2.5"
                  type="submit"
                  disabled={loading}
                >
                  {loading ? "Signing in..." : "Log in"}
                </button>
                <button
                  className="brex-btn-secondary flex-1 !py-2.5"
                  type="button"
                  disabled={loading}
                  onClick={() => submit("register")}
                >
                  Create account
                </button>
              </div>
            </form>
          </div>
        </div>
      </section>

      <section className="bg-white">
        <div className="mx-auto max-w-[1280px] px-6 py-12 lg:px-12 lg:py-16">
          <div className="grid gap-4 md:grid-cols-3">
            {HIGHLIGHTS.map((item) => (
              <div key={item.title} className="brex-card brex-card-hover p-6">
                <div className="mb-3 h-1.5 w-6 rounded-full bg-[#ff3d00]" />
                <h3 className="font-brex-display text-[18px] leading-[24px] tracking-[-0.36px] text-[#15191e]">
                  {item.title}
                </h3>
                <p className="mt-2 text-[14px] leading-[21px] tracking-[-0.28px] text-[#60646c]">
                  {item.detail}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
