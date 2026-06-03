"use client"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import type { HTFBiasData } from "@/lib/types"
import { ArrowUp, ArrowDown, Minus, Network } from "lucide-react"

interface Props { data: HTFBiasData | null }

const BIAS_CONFIG = {
  BULLISH: { color: "text-emerald-400", bg: "bg-emerald-500/10 border-emerald-500/20", icon: ArrowUp, label: "Bullish Structure" },
  BEARISH: { color: "text-rose-400",    bg: "bg-rose-500/10 border-rose-500/20",       icon: ArrowDown, label: "Bearish Structure" },
  NEUTRAL: { color: "text-zinc-400",   bg: "bg-zinc-800 border-zinc-700",             icon: Minus, label: "Neutral Structure" },
}

export function HTFBiasPanel({ data }: Props) {
  if (!data) return <Card className="bg-zinc-900 border-zinc-800 animate-pulse h-44" />

  const cfg = BIAS_CONFIG[data.bias]
  const Icon = cfg.icon

  return (
    <Card className="bg-zinc-900 border-zinc-800 text-white">
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
          <Network className="w-4 h-4" />
          H4 Market Structure
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className={`flex items-center gap-2 px-3 py-3 rounded-lg border ${cfg.bg}`}>
          <Icon className={`w-5 h-5 ${cfg.color}`} />
          <span className={`text-lg font-bold ${cfg.color}`}>{cfg.label}</span>
        </div>

        <div className="p-3 rounded-lg bg-zinc-800/40 border border-zinc-700/30">
          <p className="text-[10px] text-zinc-500 uppercase tracking-widest mb-1">Bias Logic</p>
          <p className="text-xs text-zinc-300 leading-relaxed">
            HTF bias is determined by H4 Swing Highs/Lows. Only trades aligning with this structure are executed.
          </p>
        </div>

        {data.last_updated && (
          <p className="text-[10px] text-zinc-600 text-right">
            Synced: {new Date(data.last_updated).toLocaleTimeString()}
          </p>
        )}
      </CardContent>
    </Card>
  )
}
