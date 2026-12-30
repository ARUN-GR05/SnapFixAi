import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

type Auth = { authed: boolean; login: (token: string) => void; logout: () => void };
const Ctx = createContext<Auth | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [authed, setAuthed] = useState(!!sessionStorage.getItem("token"));
  const login = (token: string) => {
    sessionStorage.setItem("token", token);
    setAuthed(true);
  };
  const logout = () => {
    sessionStorage.removeItem("token");
    setAuthed(false);
  };

  useEffect(() => {
    window.addEventListener("snapfix:unauthorized", logout);
    return () => window.removeEventListener("snapfix:unauthorized", logout);
  }, []);

  return <Ctx.Provider value={{ authed, login, logout }}>{children}</Ctx.Provider>;
}

export const useAuth = () => useContext(Ctx)!;
