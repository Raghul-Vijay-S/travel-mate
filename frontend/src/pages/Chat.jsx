import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Calendar, IndianRupee, MapPin, BookmarkCheck, CloudSun } from 'lucide-react';
import Chatbot from '../components/Chatbot';
import { api } from '../services/api';

const WELCOME_MSG = {
  role: 'assistant',
  text: "Hi! I'm **TravelMate AI**, your personal travel planning assistant.\n\nTell me where you'd like to go, how many days, and your approximate budget — for example:\n- *\"Plan a 3-day trip to Ooty for 4 friends under ₹15,000\"*\n- *\"Suggest places to visit in Tamil Nadu under ₹5,000\"*\n\nYou can follow up anytime to reduce the budget, swap a day, or check the weather!",
};

export default function Chat({
  currentPlan,
  onPlanGenerated,
  chatContext,
  setChatContext,
  messages,
  setMessages,
  sessionId,
  onResetSession,
}) {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [savedNotice, setSavedNotice] = useState(false);

  const handleSend = async (text) => {
    setMessages((prev) => [...prev, { role: 'user', text }]);
    setLoading(true);
    try {
      const res = await api.sendChat({
        message: text,
        session_id: sessionId,
        context: chatContext,
      });
      setMessages((prev) => [...prev, { role: 'assistant', text: res.reply }]);
      if (res.context) setChatContext(res.context);
      if (res.plan) {
        onPlanGenerated({ ...res.plan, map: res.map || res.plan.map });
        setSavedNotice(false);
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', text: `Sorry, I couldn't reach the backend server: *${err.message}*. Make sure the FastAPI backend is running on port 8000.` },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleQuickSave = async () => {
    if (!currentPlan) return;
    await api.saveTrip(currentPlan);
    setSavedNotice(true);
    setTimeout(() => setSavedNotice(false), 3000);
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 pb-10">
      <div className="lg:col-span-8">
        <Chatbot
          messages={messages.length ? messages : [WELCOME_MSG]}
          onSend={handleSend}
          loading={loading}
          context={chatContext}
          onClear={onResetSession}
        />
      </div>

      {/* Live Trip Snapshot Sidebar */}
      <aside className="lg:col-span-4 space-y-4">
        <div className="rounded-2xl bg-white border border-[#E3E6E2] p-5 shadow-xs">
          <div className="text-xs uppercase tracking-wider font-semibold text-[#647877] mb-3">
            Live Trip Snapshot
          </div>

          {currentPlan ? (
            <div className="space-y-4">
              <div>
                <h3 className="font-display text-2xl font-bold text-[#0F3D3E]">
                  {currentPlan.destination}
                </h3>
                <p className="text-xs text-[#647877] flex items-center gap-1 mt-0.5">
                  <MapPin className="h-3.5 w-3.5 text-[#E06D44]" />
                  {currentPlan.state} · from {currentPlan.starting_location}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-2.5">
                <div className="rounded-xl bg-[#F5F7F5] p-3">
                  <div className="text-[11px] text-[#647877] flex items-center gap-1">
                    <Calendar className="h-3 w-3" /> Duration
                  </div>
                  <div className="font-display text-base font-bold text-[#0F3D3E] mt-0.5">
                    {currentPlan.duration} Days
                  </div>
                </div>
                <div className="rounded-xl bg-[#F5F7F5] p-3">
                  <div className="text-[11px] text-[#647877] flex items-center gap-1">
                    <IndianRupee className="h-3 w-3" /> Est. Total
                  </div>
                  <div className="font-display text-base font-bold text-[#0F3D3E] mt-0.5">
                    ₹{(currentPlan.budget?.estimated_total || 0).toLocaleString('en-IN')}
                  </div>
                </div>
              </div>

              {currentPlan.weather && (
                <div className="flex items-center justify-between rounded-xl bg-[#FFFDF9] border border-[#EFE2CE] px-3.5 py-2.5">
                  <div className="flex items-center gap-2 text-xs text-[#6B421E]">
                    <CloudSun className="h-4 w-4 text-[#E06D44]" />
                    <span>{currentPlan.weather.condition}</span>
                  </div>
                  <span className="font-bold text-sm text-[#0F3D3E]">
                    {currentPlan.weather.temp_c}°C
                  </span>
                </div>
              )}

              <div className="space-y-1.5">
                <div className="text-xs font-semibold text-[#395150]">Highlights</div>
                {currentPlan.days?.slice(0, 3).map((d) => (
                  <div key={d.day_number} className="text-xs text-[#5A6E6D] truncate">
                    <span className="font-semibold text-[#0F3D3E]">Day {d.day_number}:</span>{' '}
                    {d.activities?.map((a) => a.place).join(', ')}
                  </div>
                ))}
              </div>

              <div className="flex flex-col gap-2 pt-2">
                <button
                  onClick={() => navigate('/dashboard')}
                  className="w-full inline-flex items-center justify-center gap-1.5 rounded-xl bg-[#0F3D3E] py-2.5 text-sm font-semibold text-white hover:bg-[#175253] transition cursor-pointer"
                >
                  Open Full Itinerary & Map
                  <ArrowRight className="h-4 w-4" />
                </button>
                <button
                  onClick={handleQuickSave}
                  className="w-full inline-flex items-center justify-center gap-1.5 rounded-xl border border-[#D4DDD9] py-2 text-sm font-semibold text-[#0F3D3E] hover:bg-[#F3F5F2] transition cursor-pointer"
                >
                  <BookmarkCheck className="h-4 w-4 text-[#E06D44]" />
                  {savedNotice ? 'Saved to My Trips!' : 'Save This Plan'}
                </button>
              </div>
            </div>
          ) : (
            <div className="py-8 text-center text-sm text-[#647877]">
              Chat on the left to generate a live itinerary — your summary, budget, and weather will
              appear here automatically!
            </div>
          )}
        </div>
      </aside>
    </div>
  );
}
