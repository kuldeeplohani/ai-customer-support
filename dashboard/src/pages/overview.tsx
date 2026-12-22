
import { useEffect, useState } from "react"
import {
  Activity,
  AlertCircle,
  CheckCircle2,
  Clock,
  Inbox,
  Ticket,
  RefreshCw,
  Server,
  Database,
  Mail,
} from "lucide-react"
import { api } from "@/lib/api"
import { formatDate, type SupportEvent, type Ticket as SupportTicket } from "@/lib/types"

type HealthItem = {
  status: string
  last_poll?: string | null
  age_seconds?: number | null
  error?: string | null
}

type SystemHealth = {
  backend: HealthItem
  database: HealthItem
  poller: HealthItem
}

function HealthRow({
  icon: Icon,
  label,
  status,
  detail,
}: {
  icon: typeof Server
  label: string
  status: string
  detail?: string
}) {
  const healthy = ["healthy", "connected", "running"].includes(status)
  const waiting = ["unknown", "stale"].includes(status)
  const color = healthy
    ? "bg-emerald-400"
    : waiting
      ? "bg-amber-400"
      : "bg-rose-400"

  return (
    <div className="flex items-center justify-between gap-3">
      <div className="flex min-w-0 items-center gap-3">
        <div className="rounded-lg bg-white/5 p-2 text-cyan-300">
          <Icon className="h-4 w-4" />
        </div>
        <div className="min-w-0">
          <p className="text-sm font-medium">{label}</p>
          {detail && <p className="truncate text-xs text-muted-foreground">{detail}</p>}
        </div>
      </div>
      <span className="inline-flex shrink-0 items-center gap-2 rounded-full border border-white/10 px-2.5 py-1 text-xs capitalize text-muted-foreground">
        <span className={`h-1.5 w-1.5 rounded-full ${color}`} />
        {status}
      </span>
    </div>
  )
}

export function OverviewPage() {
  const [events, setEvents] = useState<SupportEvent[]>([])
  const [tickets, setTickets] = useState<SupportTicket[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [systemHealth, setSystemHealth] = useState<SystemHealth | null>(null)

  async function loadDashboard() {
    setLoading(true)
    setError("")

    try {
      const [eventData, ticketData, healthData] = await Promise.all([
        api<SupportEvent[]>("/events"),
        api<SupportTicket[]>("/tickets"),
        api<SystemHealth>("/system-health"),
      ])

      setEvents(eventData)
      setTickets(ticketData)
      setSystemHealth(healthData)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load dashboard")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
    const interval = window.setInterval(loadDashboard, 30000)
    return () => window.clearInterval(interval)
  }, [])

  const completed = events.filter((event) =>
    ["processed", "completed", "success", "succeeded"].includes(
      event.status.toLowerCase()
    )
  ).length

  const failed = events.filter((event) =>
    ["failed", "error"].includes(event.status.toLowerCase())
  ).length

  const escalated = tickets.filter((ticket) =>
    `${ticket.status} ${ticket.proposed_action ?? ""}`
      .toLowerCase()
      .includes("escalat")
  ).length

  const metrics = [
    {
      label: "Total Events",
      value: events.length,
      description: "Emails received and tracked",
      icon: Inbox,
      color: "text-blue-500",
      background: "bg-blue-500/10",
    },
    {
      label: "Successfully Processed",
      value: completed,
      description: "Completed processing events",
      icon: CheckCircle2,
      color: "text-emerald-500",
      background: "bg-emerald-500/10",
    },
    {
      label: "Failed Events",
      value: failed,
      description: "Events requiring attention",
      icon: AlertCircle,
      color: "text-red-500",
      background: "bg-red-500/10",
    },
    {
      label: "Total Tickets",
      value: tickets.length,
      description: `${escalated} potentially escalated`,
      icon: Ticket,
      color: "text-violet-500",
      background: "bg-violet-500/10",
    },
  ]

  return (
    <div className="space-y-8">
      <div className="relative overflow-hidden rounded-2xl border border-blue-400/20 bg-gradient-to-br from-[#111b35] via-[#151b38] to-[#102b3b] p-6 shadow-lg shadow-blue-950/20 md:p-8">
        <div className="pointer-events-none absolute -right-10 -top-20 h-56 w-56 rounded-full bg-cyan-400/10 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-24 right-1/3 h-48 w-48 rounded-full bg-violet-500/10 blur-3xl" />
        <div className="relative">
          <p className="text-xs font-medium uppercase tracking-[0.22em] text-cyan-200/70">
            SupportFlow AI / Operations
          </p>
          <h2 className="mt-3 text-2xl font-semibold tracking-tight text-white md:text-3xl">
            Good to see you, <span className="bg-gradient-to-r from-cyan-300 to-violet-300 bg-clip-text text-transparent">Kuldeep.</span>
          </h2>
          <p className="mt-2 max-w-xl text-sm text-slate-300">
            Your support operations, agent activity and system health at a glance.
          </p>
          <div className="mt-5 flex items-center gap-2 text-xs text-slate-300">
            <span className="h-2 w-2 rounded-full bg-cyan-300 shadow-[0_0_12px_#67e8f9]" />
            A workspace designed and engineered by Kuldeep Lohani
          </div>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight">
            Overview
          </h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Monitor your customer support operations.
          </p>
        </div>

        <button
          onClick={loadDashboard}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-lg border px-4 py-2 text-sm font-medium transition-colors hover:bg-accent disabled:opacity-50"
        >
          <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-500">
          {error}
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map((metric) => {
          const Icon = metric.icon

          return (
            <div
              key={metric.label}
              className="rounded-xl border border-blue-400/10 bg-gradient-to-br from-card to-blue-950/10 p-5 shadow-sm transition-all hover:-translate-y-0.5 hover:border-cyan-400/25 hover:shadow-lg hover:shadow-blue-950/10"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-muted-foreground">
                  {metric.label}
                </p>
                <div className={`rounded-lg p-2 ${metric.background}`}>
                  <Icon className={`h-5 w-5 ${metric.color}`} />
                </div>
              </div>

              <div className="mt-4">
                <p className="text-3xl font-semibold tracking-tight">
                  {loading ? "—" : metric.value}
                </p>
                <p className="mt-1 text-xs text-muted-foreground">
                  {metric.description}
                </p>
              </div>
            </div>
          )
        })}
      </div>

      <div className="rounded-xl border border-cyan-400/15 bg-gradient-to-br from-card to-blue-950/10 p-5 shadow-sm">
        <div className="mb-5 flex items-center justify-between">
          <div>
            <h3 className="font-semibold">System Health</h3>
            <p className="mt-1 text-sm text-muted-foreground">
              Live checks · refreshed every 30 seconds
            </p>
          </div>
          <Activity className="h-5 w-5 text-cyan-400" />
        </div>
        <div className="grid gap-5 md:grid-cols-3">
          <HealthRow
            icon={Server}
            label="Backend · FastAPI"
            status={systemHealth?.backend.status ?? "unknown"}
            detail="API responding"
          />
          <HealthRow
            icon={Database}
            label="Database · Supabase"
            status={systemHealth?.database.status ?? "unknown"}
            detail="PostgreSQL connectivity"
          />
          <HealthRow
            icon={Mail}
            label="Gmail Poller"
            status={systemHealth?.poller.status ?? "unknown"}
            detail={
              systemHealth?.poller.last_poll
                ? `Last check ${formatDate(systemHealth.poller.last_poll)}`
                : "Waiting for first heartbeat"
            }
          />
        </div>
        {systemHealth?.poller.error && (
          <p className="mt-4 text-xs text-rose-400">
            Poller error: {systemHealth.poller.error}
          </p>
        )}
      </div>

      <div className="grid gap-6 xl:grid-cols-3">
        <div className="rounded-xl border bg-card p-5 xl:col-span-2">
          <div className="mb-5 flex items-center justify-between">
            <div>
              <h3 className="font-semibold">Recent Activity</h3>
              <p className="mt-1 text-sm text-muted-foreground">
                Latest email processing events
              </p>
            </div>
            <Activity className="h-5 w-5 text-muted-foreground" />
          </div>

          {loading ? (
            <p className="py-8 text-center text-sm text-muted-foreground">
              Loading activity...
            </p>
          ) : events.length === 0 ? (
            <p className="py-8 text-center text-sm text-muted-foreground">
              No events recorded yet.
            </p>
          ) : (
            <div className="space-y-4">
              {[...events]
                .sort(
                  (a, b) =>
                    new Date(b.created_at).getTime() -
                    new Date(a.created_at).getTime()
                )
                .slice(0, 6)
                .map((event) => (
                  <div
                    key={event.id}
                    className="flex items-start justify-between gap-3 border-b pb-4 last:border-0 last:pb-0"
                  >
                    <div className="flex min-w-0 items-start gap-3">
                      <div className="mt-1 rounded-full bg-muted p-2">
                        <Activity className="h-4 w-4 text-muted-foreground" />
                      </div>
                      <div className="min-w-0">
                        <p className="text-sm font-medium">
                          Event #{event.id}
                        </p>
                        <p className="mt-1 truncate text-xs text-muted-foreground">
                          {event.error || `Status: ${event.status}`}
                        </p>
                        <p className="mt-1 text-xs text-muted-foreground">
                          {formatDate(event.created_at)}
                        </p>
                      </div>
                    </div>

                    <span className="shrink-0 rounded-full bg-muted px-2.5 py-1 text-xs">
                      {event.status}
                    </span>
                  </div>
                ))}
            </div>
          )}
        </div>

        <div className="rounded-xl border bg-card p-5">
          <div className="mb-5">
            <h3 className="font-semibold">Support Summary</h3>
            <p className="mt-1 text-sm text-muted-foreground">
              Current support workload
            </p>
          </div>

          <div className="space-y-5">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="rounded-lg bg-blue-500/10 p-2">
                  <Ticket className="h-4 w-4 text-blue-500" />
                </div>
                <span className="text-sm">Total tickets</span>
              </div>
              <span className="font-semibold">
                {loading ? "—" : tickets.length}
              </span>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="rounded-lg bg-emerald-500/10 p-2">
                  <CheckCircle2 className="h-4 w-4 text-emerald-500" />
                </div>
                <span className="text-sm">Processed events</span>
              </div>
              <span className="font-semibold">
                {loading ? "—" : completed}
              </span>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="rounded-lg bg-violet-500/10 p-2">
                  <Clock className="h-4 w-4 text-violet-500" />
                </div>
                <span className="text-sm">Escalated tickets*</span>
              </div>
              <span className="font-semibold">
                {loading ? "—" : escalated}
              </span>
            </div>

            <div className="border-t pt-4 text-xs text-muted-foreground">
              *Estimated from ticket status and proposed action.
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
