"use client"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import type { SignalData } from "@/lib/types"
import { TrendingUp, TrendingDown, Minus, Shield, Zap, Target } from "lucide-react"

interface Props { data: SignalData | null }

const SIGNAL_STYLES = {
  BUY:  { color: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30", icon: TrendingUp },
  SELL: { color: "bg-rose-500/15 text-rose-400 border-rose-500/30", icon: TrendingDown },
  HOLD: { color: "bg-zinc-500/15 text-zinc-400 border-zinc-500/30", icon: Minus },
}

export function SignalFeed({ data }: Props) {
  if (!data) return <Card className="bg-zinc-900 border-zinc-800 animate-pulse h-56" />

  const style = SIGNAL_STYLES[data.signal]
  const Icon = style.icon

  return (
    <Card className="bg-zinc-900 border-zinc-800 text-white">
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium text-zinc-400 uppercase tracking-wider">
          SMC Live Signal
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex items-center gap-3">
          <span className={`flex items-center gap-1.5 text-2xl font-bold px-3 py-1 rounded-lg border ${style.color}`}>
            <Icon className="w-5 h-5" />
            {data.signal}
          </span>
          <div className="flex flex-col">
            <span className="text-xs text-zinc-400 font-semibold uppercase tracking-wider">HTF Bias</span>
            <span className={`text-xs font-bold ${
              data.htf_bias === "BULLISH" ? "text-emerald-400" : 
              data.htf_bias === "BEARISH" ? "text-rose-400" : "text-zinc-500"
            }`}>
              {data.htf_bias}
            </span>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-2">
          <div className={`flex items-center gap-2 p-2 rounded-lg border ${data.order_block ? 'bg-blue-500/10 border-blue-500/30 text-blue-400' : 'bg-zinc-800/50 border-zinc-700/50 text-zinc-500'}`}>
            <Shield className="w-4 h-4" />
            <span className="text-xs font-medium">Order Block</span>
          </div>
          <div className={`flex items-center gap-2 p-2 rounded-lg border ${data.fvg ? 'bg-amber-500/10 border-amber-500/30 text-amber-400' : 'bg-zinc-800/50 border-zinc-700/50 text-zinc-500'}`}>
            <Zap className="w-4 h-4" />
            <span className="text-xs font-medium">FVG Gap</span>
          </div>
          <div className={`flex items-center gap-2 p-2 rounded-lg border ${data.liquidity_sweep ? 'bg-purple-500/10 border-purple-500/30 text-purple-400' : 'bg-zinc-800/50 border-zinc-700/50 text-zinc-500'}`}>
            <Target className="w-4 h-4" />
            <span className="text-xs font-medium">Liq Sweep</span>
          </div>
          <div className="flex flex-col justify-center p-2 rounded-lg bg-zinc-800/50 border border-zinc-700/50">
            <span className="text-[10px] text-zinc-500 uppercase">Structure</span>
            <span className="text-xs font-bold text-zinc-300">{data.structure || "Consolidating"}</span>
          </div>
        </div>

        <div className="flex justify-between items-center pt-2 border-t border-zinc-800">
           <span className="text-[10px] text-zinc-500 uppercase tracking-wider">
             Last Updated: {data.timestamp ? new Date(data.timestamp).toLocaleTimeString() : "—"}
           </span>
           <span className="text-[10px] text-zinc-500 uppercase tracking-wider">
             RSI: {data.rsi.toFixed(1)}
           </span>
        </div>
      </CardContent>
    </Card>
  )
}
