
import { useState } from "react"
import {
  ArrowRight,
  BrainCircuit,
  ChartNoAxesColumnIncreasing,
  Database,
  Headset,
  Layers3,
  LockKeyhole,
  Mail,
  ShieldCheck,
  UserRound,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { api, logout, saveLogin } from "@/lib/api"

export function LoginPage({ onLogin }: { onLogin: () => void }) {
  const [username, setUsername] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError("")
    setLoading(true)
    saveLogin(username, password)

    try {
      await api("/login")
      onLogin()
    } catch {
      logout()
      setError("Invalid username or password. Please try again.")
    } finally {
      setLoading(false)
    }
  }

  const features = [
    { icon: Mail, label: "Automated triage" },
    { icon: Layers3, label: "Knowledge retrieval" },
    { icon: ChartNoAxesColumnIncreasing, label: "Operational insights" },
  ]

  return (
    <main className="relative flex min-h-svh items-center justify-center overflow-hidden bg-[#080F20] px-5 py-10 text-slate-100">

      {/* Ambient aurora lighting */}
      <div className="pointer-events-none absolute -left-40 -top-40 h-[500px] w-[500px] rounded-full bg-cyan-500/10 blur-[130px]" />
      <div className="pointer-events-none absolute -right-40 top-20 h-[500px] w-[500px] rounded-full bg-violet-600/15 blur-[140px]" />
      <div className="pointer-events-none absolute -bottom-60 left-1/3 h-[400px] w-[600px] rounded-full bg-blue-600/10 blur-[130px]" />

      <div className="relative z-10 grid w-full max-w-6xl items-center gap-12 lg:grid-cols-[1.1fr_0.9fr]">

        {/* Left branding section */}
        <section className="flex flex-col justify-center">

          <div className="mb-10 flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-cyan-400/30 bg-gradient-to-br from-cyan-400/20 to-violet-500/20 text-lg font-bold text-cyan-200 shadow-lg shadow-cyan-500/10">
              SF
            </div>
            <div>
              <h1 className="text-xl font-semibold tracking-tight">
                SupportFlow <span className="text-cyan-400">AI</span>
              </h1>
              <p className="text-[10px] uppercase tracking-[0.25em] text-slate-500">
                AI Customer Support Platform
              </p>
            </div>
          </div>

          <p className="mb-4 text-xs font-semibold uppercase tracking-[0.28em] text-cyan-400">
            Intelligent support operations
          </p>

          <h2 className="max-w-xl text-4xl font-semibold leading-tight tracking-tight sm:text-5xl">
            Intelligent Customer Support
            <span className="block bg-gradient-to-r from-cyan-300 via-blue-300 to-violet-400 bg-clip-text text-transparent">
              for Modern Businesses.
            </span>
          </h2>

          <p className="mt-5 max-w-lg text-base leading-7 text-slate-400">
            Automate, understand and resolve customer emails with
            retrieval-augmented AI agents.
          </p>

          {/* AI visual */}
          <div className="relative my-8 flex min-h-[270px] items-center justify-center overflow-hidden rounded-3xl border border-white/[0.07] bg-gradient-to-br from-[#101E39]/80 via-[#111A35]/50 to-[#18152F]/70">

            <div className="absolute h-64 w-64 rounded-full bg-cyan-400/10 blur-[70px]" />
            <div className="absolute h-48 w-48 rounded-full border border-cyan-300/10" />
            <div className="absolute h-64 w-64 rounded-full border border-violet-400/10" />

            <div className="absolute left-5 top-7 rounded-xl border border-cyan-300/15 bg-slate-900/70 p-3 text-cyan-300 shadow-lg shadow-cyan-500/10">
              <Mail className="h-5 w-5" />
            </div>

            <div className="absolute right-6 top-7 rounded-xl border border-violet-300/15 bg-slate-900/70 p-3 text-violet-300">
              <Headset className="h-5 w-5" />
            </div>

            <div className="absolute bottom-7 left-8 rounded-xl border border-violet-300/15 bg-slate-900/70 p-3 text-violet-300">
              <Database className="h-5 w-5" />
            </div>

            <div className="absolute bottom-7 right-8 rounded-xl border border-cyan-300/15 bg-slate-900/70 p-3 text-cyan-300">
              <ChartNoAxesColumnIncreasing className="h-5 w-5" />
            </div>

            <div className="relative flex flex-col items-center">
              <div className="flex h-36 w-36 items-center justify-center rounded-full border border-cyan-300/30 bg-gradient-to-br from-cyan-400/15 to-violet-500/20 shadow-[0_0_65px_rgba(34,211,238,0.17)]">
                <BrainCircuit className="h-24 w-24 text-cyan-200" strokeWidth={1.1} />
              </div>
              <div className="mt-5 flex items-center gap-2 rounded-full border border-white/10 bg-slate-950/70 px-4 py-2 text-xs text-slate-300">
                <span className="h-2 w-2 animate-pulse rounded-full bg-cyan-400" />
                AI-powered support intelligence
              </div>
            </div>
          </div>

          <div className="flex flex-wrap gap-3">
            {features.map(({ icon: Icon, label }) => (
              <div
                key={label}
                className="flex items-center gap-2 rounded-full border border-white/[0.09] bg-white/[0.035] px-3 py-2 text-xs text-slate-300"
              >
                <Icon className="h-4 w-4 text-cyan-300" />
                {label}
              </div>
            ))}
          </div>
        </section>

        {/* Right login section */}
        <section className="w-full max-w-md justify-self-center lg:justify-self-end">
          <div className="rounded-3xl border border-white/10 bg-[#101A30]/75 p-7 shadow-2xl shadow-black/30 backdrop-blur-2xl sm:p-10">

            <div className="mb-8 text-center">
              <div className="mx-auto mb-5 flex h-14 w-14 items-center justify-center rounded-2xl border border-cyan-300/30 bg-gradient-to-br from-cyan-400/15 to-violet-500/20 text-xl font-bold text-cyan-200">
                SF
              </div>

              <h2 className="text-2xl font-semibold tracking-tight">
                Welcome back
              </h2>

              <p className="mt-2 text-sm text-slate-400">
                Sign in to access your support operations dashboard.
              </p>
            </div>

            <form onSubmit={submit} className="flex flex-col gap-5">

              <div className="flex flex-col gap-2">
                <Label htmlFor="username" className="text-slate-300">
                  Username
                </Label>
                <div className="relative">
                  <UserRound className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                  <Input
                    id="username"
                    autoComplete="username"
                    placeholder="Enter your username"
                    required
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    className="h-12 border-white/10 bg-[#0A1224] pl-10 text-white placeholder:text-slate-500 focus-visible:ring-cyan-400"
                  />
                </div>
              </div>

              <div className="flex flex-col gap-2">
                <Label htmlFor="password" className="text-slate-300">
                  Password
                </Label>
                <div className="relative">
                  <LockKeyhole className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                  <Input
                    id="password"
                    type="password"
                    autoComplete="current-password"
                    placeholder="Enter your password"
                    required
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="h-12 border-white/10 bg-[#0A1224] pl-10 text-white placeholder:text-slate-500 focus-visible:ring-cyan-400"
                  />
                </div>
              </div>

              {error && (
                <div
                  role="alert"
                  className="rounded-lg border border-rose-500/30 bg-rose-500/10 px-3 py-2.5 text-sm text-rose-300"
                >
                  {error}
                </div>
              )}

              <Button
                type="submit"
                disabled={loading || !username.trim() || !password}
                className="mt-2 h-12 w-full border-0 bg-gradient-to-r from-cyan-500 via-blue-500 to-violet-500 font-semibold text-white shadow-lg shadow-blue-500/20 transition-all duration-300 hover:brightness-110 disabled:opacity-50"
              >
                {loading ? "Signing in..." : "Sign in to dashboard"}
                {!loading && <ArrowRight className="ml-2 h-4 w-4" />}
              </Button>
            </form>

            <div className="mt-7 flex items-center justify-center gap-2 border-t border-white/10 pt-6 text-xs text-slate-500">
              <ShieldCheck className="h-4 w-4 text-cyan-400" />
              Authorized access only
            </div>

            <div className="mt-7 text-center">
              <p className="text-xs text-slate-500">
                Designed & engineered by
              </p>
              <p className="mt-1 text-sm font-medium tracking-wide text-cyan-300">
                Kuldeep Lohani
              </p>
            </div>
          </div>
        </section>
      </div>
    </main>
  )
}
