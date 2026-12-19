import React from 'react';
import { AlertCircle, CheckCircle2, Info, Lightbulb, IndianRupee } from 'lucide-react';

export default function BudgetCard({ budget }) {
  if (!budget) return null;

  const categories = budget.categories || [];
  const total = budget.estimated_total || 1;
  const isOver = budget.status === 'over_budget';

  // Compute SVG donut chart segments
  const radius = 58;
  const circumference = 2 * Math.PI * radius;
  let cumulative = 0;

  return (
    <div className="space-y-6 print-card">
      {/* Top summary row */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="rounded-2xl bg-[#0F3D3E] p-5 text-white">
          <div className="text-xs uppercase tracking-wider text-white/70 font-medium">
            Estimated Total
          </div>
          <div className="mt-1 font-display text-3xl font-bold flex items-center">
            <IndianRupee className="h-6 w-6 mr-0.5" />
            {budget.estimated_total?.toLocaleString('en-IN')}
          </div>
          <div className="mt-1 text-xs text-white/80">
            ₹{budget.per_person_estimate?.toLocaleString('en-IN')} per person · {budget.nights} night(s)
          </div>
        </div>

        <div className="rounded-2xl bg-white border border-[#E3E6E2] p-5">
          <div className="text-xs uppercase tracking-wider text-[#647877] font-medium">
            Your Target Budget
          </div>
          <div className="mt-1 font-display text-3xl font-bold text-[#0F3D3E] flex items-center">
            <IndianRupee className="h-6 w-6 mr-0.5" />
            {budget.target_budget?.toLocaleString('en-IN')}
          </div>
          <div className="mt-1 text-xs text-[#647877]">Stay basis: {budget.stay_type_used}</div>
        </div>

        <div
          className={`rounded-2xl border p-5 ${
            isOver
              ? 'bg-[#FDF1EC] border-[#F4C4B2] text-[#9A3412]'
              : 'bg-[#EDF7F3] border-[#B6E0CE] text-[#14532D]'
          }`}
        >
          <div className="flex items-center gap-1.5 text-xs uppercase tracking-wider font-semibold">
            {isOver ? <AlertCircle className="h-4 w-4" /> : <CheckCircle2 className="h-4 w-4" />}
            {isOver ? 'Over Target Budget' : 'Within Target Budget'}
          </div>
          <div className="mt-1 font-display text-3xl font-bold flex items-center">
            <IndianRupee className="h-6 w-6 mr-0.5" />
            {Math.abs(budget.difference || 0).toLocaleString('en-IN')}
          </div>
          <div className="mt-1 text-xs opacity-85">
            {isOver ? 'Estimated amount above target' : 'Estimated buffer remaining'}
          </div>
        </div>
      </div>

      {/* Chart + Category Bars */}
      <div className="rounded-2xl bg-white border border-[#E3E6E2] p-6">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-5">
          <h3 className="font-display text-lg font-bold text-[#0F3D3E]">Expense Breakdown</h3>
          <span className="inline-flex items-center gap-1 rounded-full bg-[#FEF6EE] border border-[#F8D8B8] px-3 py-1 text-xs font-medium text-[#9A4E16]">
            <Info className="h-3.5 w-3.5" />
            Estimated costs — not confirmed prices
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-12 gap-6 items-center">
          <div className="md:col-span-5 flex justify-center">
            <div className="relative h-44 w-44">
              <svg viewBox="0 0 150 150" className="h-full w-full -rotate-90">
                {categories.map((cat) => {
                  const pct = cat.amount / total;
                  const dash = pct * circumference;
                  const offset = -cumulative * circumference;
                  cumulative += pct;
                  return (
                    <circle
                      key={cat.name}
                      cx="75"
                      cy="75"
                      r={radius}
                      fill="transparent"
                      stroke={cat.color}
                      strokeWidth="22"
                      strokeDasharray={`${dash} ${circumference}`}
                      strokeDashoffset={offset}
                    />
                  );
                })}
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
                <span className="text-[11px] font-medium text-[#6B7E7D]">Total Est.</span>
                <span className="font-display text-lg font-bold text-[#0F3D3E]">
                  ₹{Math.round(budget.estimated_total / 1000 * 10) / 10}k
                </span>
              </div>
            </div>
          </div>

          <div className="md:col-span-7 space-y-3">
            {categories.map((cat) => {
              const pct = Math.round((cat.amount / total) * 100);
              return (
                <div key={cat.name}>
                  <div className="flex items-center justify-between text-sm mb-1">
                    <span className="flex items-center gap-2 font-medium text-[#2A4241]">
                      <span
                        className="h-2.5 w-2.5 rounded-full inline-block"
                        style={{ backgroundColor: cat.color }}
                      />
                      {cat.name}
                    </span>
                    <span className="font-semibold text-[#0F3D3E]">
                      ₹{cat.amount.toLocaleString('en-IN')}{' '}
                      <span className="text-xs font-normal text-[#6B7E7D]">({pct}%)</span>
                    </span>
                  </div>
                  <div className="h-2 w-full rounded-full bg-[#EEF1EE] overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{ width: `${pct}%`, backgroundColor: cat.color }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Cost-saving recommendations */}
      {budget.recommendations?.length > 0 && (
        <div className="rounded-2xl bg-[#FFFDF9] border border-[#EFE2CE] p-5">
          <div className="flex items-center gap-2 font-display text-sm font-bold text-[#7A4B16] mb-2">
            <Lightbulb className="h-4 w-4 text-[#E06D44]" />
            Budget Advice & Optimization Tips
          </div>
          <ul className="space-y-1.5 text-sm text-[#4A5E5D] list-disc pl-5">
            {budget.recommendations.map((rec, i) => (
              <li key={i}>{rec}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Transport comparison */}
      {budget.transport_comparison?.length > 0 && (
        <div className="rounded-2xl bg-white border border-[#E3E6E2] p-5 overflow-x-auto">
          <h4 className="font-display text-base font-bold text-[#0F3D3E] mb-3">
            Transportation Comparison *(Round-Trip Estimates)*
          </h4>
          <table className="w-full text-sm text-left">
            <thead>
              <tr className="border-b border-[#ECEFEA] text-xs uppercase tracking-wider text-[#647877]">
                <th className="py-2 pr-4">Mode</th>
                <th className="py-2 pr-4">Est. Total Cost</th>
                <th className="py-2 pr-4">Approx. Time</th>
                <th className="py-2">Convenience</th>
              </tr>
            </thead>
            <tbody>
              {budget.transport_comparison.map((row) => (
                <tr key={row.mode} className="border-b border-[#F3F5F2] last:border-0">
                  <td className="py-2.5 pr-4 font-semibold text-[#0F3D3E]">{row.mode}</td>
                  <td className="py-2.5 pr-4 text-[#2A4241]">
                    ₹{row.estimated_cost.toLocaleString('en-IN')}
                  </td>
                  <td className="py-2.5 pr-4 text-[#5A6E6D]">{row.approx_time}</td>
                  <td className="py-2.5 text-[#5A6E6D]">{row.convenience}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
