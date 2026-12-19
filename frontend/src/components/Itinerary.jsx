import React, { useState } from 'react';
import { Clock, MapPin, Plus, Trash2, IndianRupee, CheckCircle2, Luggage } from 'lucide-react';

export default function Itinerary({ plan, onUpdatePlan }) {
  const [addingDay, setAddingDay] = useState(null);
  const [newPlace, setNewPlace] = useState('');
  const [newTime, setNewTime] = useState('Evening (6:00 PM)');

  if (!plan || !plan.days) return null;

  const handleRemoveActivity = (dayIdx, actIdx) => {
    const updatedDays = plan.days.map((d, i) => {
      if (i !== dayIdx) return d;
      return {
        ...d,
        activities: d.activities.filter((_, j) => j !== actIdx),
      };
    });
    onUpdatePlan?.({ ...plan, days: updatedDays });
  };

  const handleAddActivity = (dayIdx) => {
    if (!newPlace.trim()) return;
    const updatedDays = plan.days.map((d, i) => {
      if (i !== dayIdx) return d;
      return {
        ...d,
        activities: [
          ...d.activities,
          {
            time: newTime,
            place: newPlace.trim(),
            area: plan.destination,
            duration: '1.5 hrs',
            description: 'Custom activity added to your trip plan.',
            estimated_cost: 0,
            hours: 'Flexible',
            type: 'Custom',
          },
        ],
      };
    });
    onUpdatePlan?.({ ...plan, days: updatedDays });
    setNewPlace('');
    setAddingDay(null);
  };

  return (
    <div className="space-y-6">
      {/* Day-wise Cards */}
      <div className="space-y-5">
        {plan.days.map((day, dayIdx) => (
          <div
            key={day.day_number}
            className="rounded-2xl bg-white border border-[#E3E6E2] overflow-hidden shadow-xs print-card"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 bg-[#0F3D3E] px-5 py-3.5 text-white">
              <div>
                <div className="text-[11px] uppercase tracking-wider text-white/70 font-semibold">
                  Day {day.day_number}
                </div>
                <h3 className="font-display text-lg font-bold">{day.theme}</h3>
              </div>
              <div className="flex items-center gap-3">
                <span className="inline-flex items-center rounded-full bg-white/15 px-3 py-1 text-xs font-medium">
                  Est. <IndianRupee className="h-3 w-3 ml-1" />
                  {(day.estimated_expense || 0).toLocaleString('en-IN')}
                </span>
                {onUpdatePlan && (
                  <button
                    onClick={() => setAddingDay(addingDay === dayIdx ? null : dayIdx)}
                    className="no-print inline-flex items-center gap-1 rounded-full bg-[#E06D44] px-3 py-1 text-xs font-semibold hover:bg-[#C95C36] transition cursor-pointer"
                  >
                    <Plus className="h-3.5 w-3.5" />
                    Add Stop
                  </button>
                )}
              </div>
            </div>

            <div className="p-5 divide-y divide-[#EEF1EE]">
              {day.activities.map((act, actIdx) => (
                <div key={`${act.place}-${actIdx}`} className="flex gap-4 py-3.5 first:pt-0 last:pb-0">
                  <div className="w-28 shrink-0">
                    <span className="inline-block rounded-lg bg-[#F0F3F2] px-2.5 py-1 text-[11px] font-semibold text-[#0F3D3E]">
                      {act.time}
                    </span>
                    <div className="mt-1.5 flex items-center gap-1 text-[11px] text-[#647877]">
                      <Clock className="h-3 w-3" />
                      {act.duration}
                    </div>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <h4 className="font-display text-base font-bold text-[#0F3D3E]">
                          {act.place}
                        </h4>
                        <div className="flex flex-wrap items-center gap-2 text-xs text-[#647877] mt-0.5">
                          <span className="inline-flex items-center gap-1">
                            <MapPin className="h-3 w-3 text-[#E06D44]" />
                            {act.area}
                          </span>
                          {act.hours && <span>· {act.hours}</span>}
                          <span className="rounded-full bg-[#F7F6F2] border border-[#E3E6E2] px-2 py-0.5 text-[10px] font-medium">
                            {act.type}
                          </span>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        {act.estimated_cost > 0 ? (
                          <span className="text-xs font-semibold text-[#0F3D3E] whitespace-nowrap">
                            ~₹{act.estimated_cost}
                          </span>
                        ) : (
                          <span className="text-xs font-medium text-emerald-700">Free</span>
                        )}
                        {onUpdatePlan && (
                          <button
                            onClick={() => handleRemoveActivity(dayIdx, actIdx)}
                            title="Remove stop"
                            className="no-print rounded-lg p-1 text-[#9AA8A7] hover:bg-[#FCECE6] hover:text-[#B94A29] transition cursor-pointer"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        )}
                      </div>
                    </div>
                    <p className="mt-1.5 text-sm text-[#4A5E5D] leading-relaxed">
                      {act.description}
                    </p>
                  </div>
                </div>
              ))}

              {addingDay === dayIdx && (
                <div className="no-print pt-4 mt-3 flex flex-wrap gap-2">
                  <input
                    type="text"
                    value={newTime}
                    onChange={(e) => setNewTime(e.target.value)}
                    placeholder="Time slot"
                    className="w-40 rounded-xl border border-[#D4DDD9] px-3 py-2 text-xs outline-none focus:border-[#0F3D3E]"
                  />
                  <input
                    type="text"
                    value={newPlace}
                    onChange={(e) => setNewPlace(e.target.value)}
                    placeholder="Add attraction or cafe name..."
                    className="flex-1 min-w-[200px] rounded-xl border border-[#D4DDD9] px-3 py-2 text-xs outline-none focus:border-[#0F3D3E]"
                  />
                  <button
                    onClick={() => handleAddActivity(dayIdx)}
                    className="rounded-xl bg-[#0F3D3E] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1A5859] cursor-pointer"
                  >
                    Save Stop
                  </button>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Tips & Packing */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {plan.tips?.length > 0 && (
          <div className="rounded-2xl bg-white border border-[#E3E6E2] p-5">
            <h4 className="font-display text-sm font-bold text-[#0F3D3E] mb-3 flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-600" />
              Destination Travel Tips
            </h4>
            <ul className="space-y-2 text-sm text-[#4A5E5D]">
              {plan.tips.map((t, i) => (
                <li key={i} className="flex gap-2">
                  <span className="text-[#E06D44]">•</span>
                  <span>{t}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {plan.packing?.length > 0 && (
          <div className="rounded-2xl bg-white border border-[#E3E6E2] p-5">
            <h4 className="font-display text-sm font-bold text-[#0F3D3E] mb-3 flex items-center gap-1.5">
              <Luggage className="h-4 w-4 text-[#E06D44]" />
              Packing Checklist
            </h4>
            <div className="flex flex-wrap gap-2">
              {plan.packing.map((item, i) => (
                <span
                  key={i}
                  className="rounded-full bg-[#F3F5F2] border border-[#E3E6E2] px-3 py-1 text-xs font-medium text-[#2A4241]"
                >
                  {item}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
