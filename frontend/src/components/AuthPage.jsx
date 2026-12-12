import { useState } from "react";
import * as api from "../api.js";
import { ErrorText, Field, inputClass, primaryButton } from "./ui.jsx";

export default function AuthPage({ onLoggedIn }) {
  const [mode, setMode] = useState("login"); // "login" or "register"
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "register") await api.register(email, password);
      await api.login(email, password); // registering also logs you in
      onLoggedIn(await api.me());
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const isLogin = mode === "login";

  return (
    <div className="flex min-h-screen items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="mb-8 text-center">
          <h1 className="bg-gradient-to-r from-indigo-600 to-violet-600 bg-clip-text text-5xl font-extrabold tracking-tight text-transparent">
            🎟️ Evently
          </h1>
          <p className="mt-3 text-slate-500">Concerts, conferences, sports and more.</p>
        </div>

        <form
          onSubmit={submit}
          className="space-y-4 rounded-3xl border border-slate-100 bg-white p-7 shadow-xl shadow-indigo-100"
        >
          <h2 className="text-xl font-bold">{isLogin ? "Welcome back" : "Create your account"}</h2>

          <Field label="Email">
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className={inputClass}
              placeholder="you@example.com"
            />
          </Field>

          <Field label="Password">
            <input
              type="password"
              required
              minLength={isLogin ? undefined : 8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className={inputClass}
              placeholder={isLogin ? "Your password" : "At least 8 characters"}
            />
          </Field>

          <ErrorText>{error}</ErrorText>

          <button disabled={busy} className={`${primaryButton} w-full`}>
            {busy ? "Please wait…" : isLogin ? "Log in" : "Sign up"}
          </button>

          <p className="text-center text-sm text-slate-500">
            {isLogin ? "New here? " : "Already have an account? "}
            <button
              type="button"
              onClick={() => {
                setMode(isLogin ? "register" : "login");
                setError("");
              }}
              className="font-semibold text-indigo-600 hover:underline"
            >
              {isLogin ? "Create an account" : "Log in"}
            </button>
          </p>
        </form>
      </div>
    </div>
  );
}
