import React, { useEffect, useState } from 'react';
import {
  BookmarkCheck,
  Printer,
  RefreshCw,
  Calendar,
  Wallet,
  Map as MapIcon,
  Hotel,
  CloudSun,
  Star,
  Loader2,
} from 'lucide-react';
import { api } from '../services/api';
import Itinerary from '../components/Itinerary';
import BudgetCard from '../components/BudgetCard';
import MapView from '../components/MapView';

const DEST_OPTIONS = ['Ooty', 'Kodaikanal', 'Yercaud', 'Mahabalipuram', 'Pondicherry', 'Munnar', 'Goa', 'Jaipur', 'Madurai'];

export default function Dashboard({ currentPlan, onPlanGenerated }) {
  const [tab, setTab] = useState('itinerary');
  const [loading, setLoading] = useState(false);
  const [savedMsg, setSavedMsg] = useState('');

  const [form, setForm] = useState({
    starting_location: currentPlan?.starting_location || 'Chennai',
    destination: currentPlan?.destination || 'Ooty',
    duration: currentPlan?.duration || 3,
    travellers: currentPlan?.travellers || 2,
    budget: currentPlan?.target_budget || 15000,
    accommodation_preference: currentPlan?.accommodation_preference || 'Budget Hotel',
    transportation_preference: currentPlan?.transportation_preference || 'Bus',
  });

  useEffect(() => {
    if (currentPlan?.destination) {
      setForm((prev) => ({
        ...prev,
        destination: currentPlan.destination,
        duration: currentPlan.duration || prev.duration,
        travellers: currentPlan.travellers || prev.travellers,
        budget: currentPlan.target_budget || prev.budget,
        starting_location: currentPlan.starting_location || prev.starting_location,
        accommodation_preference: currentPlan.accommodation_preference || prev.accommodation_preference,
        transportation_preference: currentPlan.transportation_preference || prev.transportation_preference,
      }));
    } else {
      handleGenerate();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function handleGenerate(e) {
    if (e) e.preventDefault();
    setLoading(true);
    setSavedMsg('');
    try {
      const res = await api.generatePlan({
        ...form,
        duration: Number(form.duration),
        travellers: Number(form.travellers),
        budget: Number(form.budget),
      });
      onPlanGenerated(res.plan);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  async function handleSave() {
    if (!currentPlan) return;
    await api.saveTrip(currentPlan);
    setSavedMsg('Saved to My Trips!');
    setTimeout(() => setSavedMsg(''), 3000);
  }

  const tabs = [
    { id: 'itinerary', label: 'Itinerary', icon: Calendar },
    { id: 'budget', label: 'Budget', icon: Wallet },
    { id: 'map', label: 'Map & Weather', icon: MapIcon },
    { id: 'stays', label: 'Stays & Hotels', icon: Hotel },
  ];

  return (
    <div className="space-y-6 pb-16">
      {/* Planner Control Bar */}
      <form
        onSubmit={handleGenerate}
        className="no-print rounded-2xl bg-white border border-[#E3E6E2] p-5 shadow-xs"
      >
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3 items-end">
          <div>
            <label className="block text-[11px] font-semibold text-[#5A6E6D] mb-1">From</label>
            <input
              type="text"
              value={form.starting_location}
              onChange={(e) => setForm({ ...form, starting_location: e.target.value })}
              className="w-full rounded-xl border border-[#D4DDD9] px-3 py-2 text-sm outline-none focus:border-[#0F3D3E]"
            />
          </div>
          <div>
            <label className="block text-[11px] font-semibold text-[#5A6E6D] mb-1">Destination</label>
            <select
              value={form.destination}
              onChange={(e) => setForm({ ...form, destination: e.target.value })}
              className="w-full rounded-xl border border-[#D4DDD9] px-3 py-2 text-sm bg-white outline-none focus:border-[#0F3D3E]"
            >
              {DEST_OPTIONS.map((d) => (
                <option key={d} value={d}>{d}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-[11px] font-semibold text-[#5A6E6D] mb-1">Days</label>
            <input
              type="number"
              min={1}
              max={10}
              value={form.duration}
              onChange={(e) => setForm({ ...form, duration: e.target.value })}
              className="w-full rounded-xl border border-[#D4DDD9] px-3 py-2 text-sm outline-none focus:border-[#0F3D3E]"
            />
          </div>
          <div>
            <label className="block text-[11px] font-semibold text-[#5A6E6D] mb-1">Travellers</label>
            <input
              type="number"
              min={1}
              max={25}
              value={form.travellers}
              onChange={(e) => setForm({ ...form, travellers: e.target.value })}
              className="w-full rounded-xl border border-[#D4DDD9] px-3 py-2 text-sm outline-none focus:border-[#0F3D3E]"
            />
          </div>
          <div>
            <label className="block text-[11px] font-semibold text-[#5A6E6D] mb-1">Budget (₹)</label>
            <input
              type="number"
              min={500}
              step={500}
              value={form.budget}
              onChange={(e) => setForm({ ...form, budget: e.target.value })}
              className="w-full rounded-xl border border-[#D4DDD9] px-3 py-2 text-sm outline-none focus:border-[#0F3D3E]"
            />
          </div>
          <div>
            <label className="block text-[11px] font-semibold text-[#5A6E6D] mb-1">Stay / Mode</label>
            <select
              value={form.accommodation_preference}
              onChange={(e) => setForm({ ...form, accommodation_preference: e.target.value })}
              className="w-full rounded-xl border border-[#D4DDD9] px-3 py-2 text-sm bg-white outline-none focus:border-[#0F3D3E]"
            >
              <option value="Hostel">Hostel</option>
              <option value="Budget Hotel">Budget Hotel</option>
              <option value="Homestay">Homestay</option>
              <option value="Resort">Resort</option>
            </select>
          </div>
          <button
            type="submit"
            disabled={loading}
            className="col-span-2 sm:col-span-4 lg:col-span-1 flex items-center justify-center gap-1.5 rounded-xl bg-[#E06D44] px-4 py-2 text-sm font-bold text-white hover:bg-[#C95C36] disabled:opacity-60 transition cursor-pointer h-[38px]"
          >
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />}
            Generate
          </button>
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-[#5A6E6D]">
          <span className="font-semibold">Transport:</span>
          {['Bus', 'Train', 'Car', 'Flight'].map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setForm({ ...form, transportation_preference: m })}
              className={`rounded-full px-3 py-1 font-medium cursor-pointer transition ${
                form.transportation_preference === m
                  ? 'bg-[#0F3D3E] text-white'
                  : 'bg-[#F3F5F2] text-[#395150] hover:bg-[#E4EAE7]'
              }`}
            >
              {m}
            </button>
          ))}
        </div>
      </form>

      {/* Active Plan Header */}
      {currentPlan && (
        <>
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h1 className="font-display text-3xl font-extrabold text-[#0F3D3E]">
                {currentPlan.duration}-Day {currentPlan.destination} Plan
              </h1>
              <p className="text-sm text-[#5A6E6D] mt-0.5">
                {currentPlan.state} · {currentPlan.travellers} traveller(s) from{' '}
                {currentPlan.starting_location} · Best season: {currentPlan.best_season}
              </p>
            </div>
            <div className="no-print flex items-center gap-2">
              <button
                onClick={handleSave}
                className="inline-flex items-center gap-1.5 rounded-full bg-[#0F3D3E] px-4 py-2 text-sm font-semibold text-white hover:bg-[#175253] transition cursor-pointer"
              >
                <BookmarkCheck className="h-4 w-4" />
                {savedMsg || 'Save Trip'}
              </button>
              <button
                onClick={() => window.print()}
                className="inline-flex items-center gap-1.5 rounded-full border border-[#D4DDD9] bg-white px-4 py-2 text-sm font-semibold text-[#0F3D3E] hover:bg-[#F3F5F2] transition cursor-pointer"
              >
                <Printer className="h-4 w-4" />
                Export PDF
              </button>
            </div>
          </div>

          {/* Sub-tabs */}
          <div className="no-print flex flex-wrap gap-2 border-b border-[#E3E6E2] pb-3">
            {tabs.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                onClick={() => setTab(id)}
                className={`inline-flex items-center gap-1.5 rounded-full px-4 py-2 text-sm font-semibold transition cursor-pointer ${
                  tab === id
                    ? 'bg-[#0F3D3E] text-white'
                    : 'bg-white border border-[#E3E6E2] text-[#395150] hover:border-[#0F3D3E]'
                }`}
              >
                <Icon className="h-4 w-4" />
                {label}
              </button>
            ))}
          </div>

          {tab === 'itinerary' && (
            <Itinerary plan={currentPlan} onUpdatePlan={onPlanGenerated} />
          )}

          {tab === 'budget' && <BudgetCard budget={currentPlan.budget} />}

          {tab === 'map' && (
            <div className="space-y-5">
              {currentPlan.weather && (
                <div className="rounded-2xl bg-gradient-to-r from-[#0F3D3E] to-[#1E6F72] p-5 text-white flex flex-wrap items-center justify-between gap-4">
                  <div className="flex items-center gap-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-white/15">
                      <CloudSun className="h-7 w-7 text-[#F4B183]" />
                    </div>
                    <div>
                      <div className="text-xs uppercase tracking-wider text-white/70">
                        {currentPlan.weather.source === 'openweather_live'
                          ? 'Live OpenWeather'
                          : 'Seasonal Weather Estimate'}
                      </div>
                      <div className="font-display text-2xl font-bold">
                        {currentPlan.weather.city}: {currentPlan.weather.temp_c}°C ·{' '}
                        {currentPlan.weather.condition}
                      </div>
                      <div className="text-xs text-white/80 mt-0.5">
                        Humidity {currentPlan.weather.humidity}% · Wind{' '}
                        {currentPlan.weather.wind_kmh} km/h
                      </div>
                    </div>
                  </div>
                  <div className="max-w-md text-xs bg-white/10 rounded-xl px-4 py-2.5 text-white/90">
                    <strong>Packing tip:</strong> {currentPlan.weather.packing_tip}
                  </div>
                </div>
              )}
              <MapView mapData={currentPlan.map} />
            </div>
          )}

          {tab === 'stays' && (
            <div className="space-y-4">
              <div className="rounded-xl bg-[#FEF6EE] border border-[#F8D8B8] px-4 py-2.5 text-xs text-[#9A4E16]">
                Note: The properties below are <strong>sample reference recommendations</strong>{' '}
                for planning purposes — verify live room availability and current prices before
                booking.
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {(currentPlan.accommodations || []).map((h) => (
                  <div
                    key={h.name}
                    className="rounded-2xl bg-white border border-[#E3E6E2] p-5 flex flex-col justify-between shadow-xs"
                  >
                    <div>
                      <div className="flex items-start justify-between gap-2">
                        <span className="rounded-full bg-[#F0F3F2] px-2.5 py-0.5 text-xs font-semibold text-[#0F3D3E]">
                          {h.type}
                        </span>
                        <span className="inline-flex items-center gap-1 text-xs font-bold text-[#B45309]">
                          <Star className="h-3.5 w-3.5 fill-[#F59E0B] text-[#F59E0B]" />
                          {h.rating}
                        </span>
                      </div>
                      <h3 className="mt-3 font-display text-lg font-bold text-[#0F3D3E]">
                        {h.name}
                      </h3>
                      <p className="text-xs text-[#647877] mt-0.5">{h.area}</p>
                    </div>
                    <div className="mt-4 pt-3 border-t border-[#ECEFEA] flex items-center justify-between">
                      <span className="font-semibold text-sm text-[#0F3D3E]">{h.price_range}</span>
                      <a
                        href={`https://www.google.com/search?q=${encodeURIComponent(
                          `${h.name} ${currentPlan.destination} hotel`
                        )}`}
                        target="_blank"
                        rel="noreferrer"
                        className="text-xs font-semibold text-[#E06D44] hover:underline"
                      >
                        Check availability →
                      </a>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
