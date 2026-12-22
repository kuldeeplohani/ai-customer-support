
import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { isLoggedIn, logout } from "@/lib/api"
import { EventsPage } from "@/pages/events"
import { KnowledgeBasePage } from "@/pages/knowledge-base"
import { LoginPage } from "@/pages/login"
import { OverviewPage } from "@/pages/overview"
import { TicketsPage } from "@/pages/tickets"

function HologramLogo() {
  return (
    <div
      className="relative flex h-14 w-14 shrink-0 items-center justify-center"
      aria-label="SupportFlow AI holographic logo"
    >
      <div className="absolute inset-1 rounded-full bg-cyan-400/20 blur-xl animate-pulse" />

      <div className="absolute h-11 w-11 rounded-full border border-cyan-300/60 shadow-[0_0_15px_rgba(34,211,238,0.5)] animate-[spin_9s_linear_infinite]" />

      <div className="absolute h-9 w-9 rotate-45 rounded-[35%] border border-violet-400/70 shadow-[0_0_15px_rgba(167,139,250,0.6)] animate-[spin_7s_linear_infinite]" />

      <div className="relative h-8 w-8 rounded-full bg-gradient-to-br from-cyan-200 via-blue-500 to-violet-600 opacity-90 shadow-[0_0_22px_rgba(59,130,246,0.8)]">
        <div className="absolute left-1 top-1 h-3 w-3 rounded-full bg-white/80 blur-[2px]" />
        <div className="absolute inset-1 rounded-full border border-white/30" />
      </div>
    </div>
  )
}

export default function App() {
  const [loggedIn, setLoggedIn] = useState(isLoggedIn())

  if (!loggedIn) {
    return <LoginPage onLogin={() => setLoggedIn(true)} />
  }

  function logOut() {
    logout()
    setLoggedIn(false)
  }

  return (
    <div className="min-h-screen bg-[#080D1A] text-slate-100">
      <div className="mx-auto max-w-7xl px-5 py-6 md:px-8">
        <header className="mb-9 flex flex-wrap items-center justify-between gap-5 border-b border-white/10 pb-6">
          <div className="flex items-center gap-4">
            <HologramLogo />

            <div>
              <h1 className="text-xl font-bold tracking-tight">
                SupportFlow <span className="bg-gradient-to-r from-cyan-300 to-violet-400 bg-clip-text text-transparent">AI</span>
              </h1>
              <p className="mt-1 text-xs text-slate-400">
                Intelligent Customer Support
              </p>
              <p className="mt-2 text-[10px] tracking-wide text-slate-500">
                Designed & engineered by <span className="font-medium text-slate-300">Kuldeep Lohani</span>
              </p>
            </div>
          </div>

          <Button
            variant="outline"
            onClick={logOut}
            className="border-white/15 bg-white/5 text-slate-200 hover:bg-white/10 hover:text-white"
          >
            Log out
          </Button>
        </header>

        <Tabs defaultValue="overview">
          <TabsList className="mb-2 flex h-auto flex-wrap justify-start gap-1 border border-white/10 bg-[#111A2C] p-1">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="events">Events</TabsTrigger>
            <TabsTrigger value="tickets">Tickets</TabsTrigger>
            <TabsTrigger value="knowledge-base">
              Knowledge Base
            </TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="mt-6">
            <OverviewPage />
          </TabsContent>

          <TabsContent value="events" className="mt-6">
            <EventsPage />
          </TabsContent>

          <TabsContent value="tickets" className="mt-6">
            <TicketsPage />
          </TabsContent>

          <TabsContent value="knowledge-base" className="mt-6">
            <KnowledgeBasePage />
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
