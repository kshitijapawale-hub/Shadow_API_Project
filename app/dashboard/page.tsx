"use client"

import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"
import Link from "next/link"
import { ArrowLeft, RefreshCw, LogOut } from "lucide-react"
import { isAuthenticated, clearAuthToken } from "@/lib/auth"

interface ApiLog {
  id: string
  timestamp: string
  endpoint: string
  user: string
  result: "Safe" | "Shadow"
  confidence: number
}

const mockLogs: ApiLog[] = [
  {
    id: "1",
    timestamp: "2025-10-20 14:12",
    endpoint: "/api/purchase/aloe_vera",
    user: "user1",
    result: "Safe",
    confidence: 0.97,
  },
  {
    id: "2",
    timestamp: "2025-10-20 14:15",
    endpoint: "/api/purchase/delete_item",
    user: "system",
    result: "Shadow",
    confidence: 0.62,
  },
  {
    id: "3",
    timestamp: "2025-10-20 14:18",
    endpoint: "/api/purchase/snake_plant",
    user: "user2",
    result: "Safe",
    confidence: 0.95,
  },
  {
    id: "4",
    timestamp: "2025-10-20 14:22",
    endpoint: "/api/purchase/money_plant",
    user: "user3",
    result: "Safe",
    confidence: 0.98,
  },
]

export default function Dashboard() {
  const router = useRouter()
  const [logs, setLogs] = useState<ApiLog[]>(mockLogs)
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/dashboard/login")
    } else {
      setIsLoading(false)
    }
  }, [router])

  const handleRefresh = () => {
    setIsRefreshing(true)
    setTimeout(() => setIsRefreshing(false), 1000)
  }

  const handleLogout = () => {
    clearAuthToken()
    router.push("/dashboard/login")
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <p className="text-muted-foreground">Loading...</p>
      </div>
    )
  }

  const safeCount = logs.filter((l) => l.result === "Safe").length
  const shadowCount = logs.filter((l) => l.result === "Shadow").length

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="bg-white border-b border-border sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2 text-primary hover:text-accent transition">
            <ArrowLeft size={20} />
            <span>Back to Store</span>
          </Link>
          <h1 className="text-2xl font-bold text-primary">Admin Dashboard</h1>
          <div className="flex items-center gap-4">
            <button
              onClick={handleRefresh}
              className={`p-2 rounded-lg hover:bg-muted transition ${isRefreshing ? "animate-spin" : ""}`}
            >
              <RefreshCw size={20} />
            </button>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-accent/10 text-accent hover:bg-accent/20 transition"
            >
              <LogOut size={18} />
              <span className="text-sm font-medium">Logout</span>
            </button>
          </div>
        </div>
      </header>

      {/* Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          <div className="bg-card p-6 rounded-lg border border-border">
            <p className="text-muted-foreground text-sm mb-2">Total Requests</p>
            <p className="text-3xl font-bold text-foreground">{logs.length}</p>
          </div>
          <div className="bg-card p-6 rounded-lg border border-border">
            <p className="text-muted-foreground text-sm mb-2">✅ Safe APIs</p>
            <p className="text-3xl font-bold text-primary">{safeCount}</p>
          </div>
          <div className="bg-card p-6 rounded-lg border border-border">
            <p className="text-muted-foreground text-sm mb-2">⚠️ Shadow APIs</p>
            <p className="text-3xl font-bold text-accent">{shadowCount}</p>
          </div>
        </div>

        {/* Table */}
        <div className="bg-card rounded-lg border border-border overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-muted border-b border-border">
                <tr>
                  <th className="px-6 py-4 text-left text-sm font-semibold text-foreground">Timestamp</th>
                  <th className="px-6 py-4 text-left text-sm font-semibold text-foreground">API Endpoint</th>
                  <th className="px-6 py-4 text-left text-sm font-semibold text-foreground">User</th>
                  <th className="px-6 py-4 text-left text-sm font-semibold text-foreground">Detection Result</th>
                  <th className="px-6 py-4 text-left text-sm font-semibold text-foreground">Confidence</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id} className="border-b border-border hover:bg-muted/50 transition">
                    <td className="px-6 py-4 text-sm text-foreground">{log.timestamp}</td>
                    <td className="px-6 py-4 text-sm text-foreground font-mono">{log.endpoint}</td>
                    <td className="px-6 py-4 text-sm text-foreground">{log.user}</td>
                    <td className="px-6 py-4 text-sm">
                      <span
                        className={`px-3 py-1 rounded-full text-xs font-semibold ${
                          log.result === "Safe" ? "bg-primary/20 text-primary" : "bg-accent/20 text-accent"
                        }`}
                      >
                        {log.result === "Safe" ? "✅ Safe" : "⚠️ Shadow"}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-sm text-foreground">{(log.confidence * 100).toFixed(0)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  )
}
