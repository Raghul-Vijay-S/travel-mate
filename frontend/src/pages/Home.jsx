import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Sparkles, MessageSquare, MapPin, Wallet, CloudSun, ArrowRight } from 'lucide-react';
import { api } from '../services/api';
import DestinationCard from '../components/DestinationCard';

const CATEGORIES = ['All', 'Hill Station', 'Beach', 'History', 'Nature', 'Budget', 'Culture'];

export default function Home({ onSelectDestination }) {
  const navigate = useNavigate();
  const [destinations, setDestinations] = useState([]);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('All');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getDestinations()
      .then((res) => setDestinations(res.destinations || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const filtered = destinations.filter((d) => {
    const matchesSearch =
      !search.trim() ||
      d.name.toLowerCase().includes(search.toLowerCase()) ||
      d.state.toLowerCase().includes(search.toLowerCase()) ||
      d.tagline.toLowerCase().includes(search.toLowerCase());
    const matchesCat =
      category === 'All' || (d.category || []).some((c) => c.toLowerCase() === category.toLowerCase());
    return matchesSearch && matchesCat;
  });

  const handlePlan = (dest) => {
    onSelectDestination(dest);
    navigate('/dashboard');
  };

  return (
    <div className="space-y-12 pb-16">
      {/* Hero Section */}
      <section className="relative overflow-hidden rounded-3xl bg-[#0F3D3E] text-white px-6 py-14 sm:px-12 sm:py-18 shadow-lg">
        <div className="pointer-events-none absolute -right-24 -top-24 h-80 w-80 rounded-full bg-[#E06D44]/25 blur-3xl" />
        <div className="pointer-events-none absolute -left-20 -bottom-24 h-72 w-72 rounded-full bg-[#2DD4BF]/15 blur-3xl" />

        <div className="relative max-w-3xl">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-white/12 border border-white/20 px-3.5 py-1 text-xs font-semibold text-[#FFD5C2]">
            <Sparkles className="h-3.5 w-3.5" />
            Generative AI Travel Planner
          </span>

          <h1 className="mt-5 font-display text-4xl sm:text-5xl font-extrabold tracking-tight leading-[1.1]">
            Plan smarter trips in <span className="text-[#F08E6B]">one conversation.</span>
          </h1>

          <p className="mt-4 text-base sm:text-lg text-white/80 leading-relaxed max-w-2xl">
            TravelMate AI turns natural language into day-wise itineraries, transparent budget
            breakdowns, stay recommendations, weather tips, and interactive routes.
          </p>

          <div className="mt-8 flex flex-wrap gap-3">
            <button
              onClick={() => navigate('/chat')}
              className="inline-flex items-center gap-2 rounded-full bg-[#E06D44] px-6 py-3 text-sm font-bold text-white shadow-md hover:bg-[#C95C36] transition cursor-pointer"
            >
              <MessageSquare className="h-4 w-4" />
              Start Planning with AI
              <ArrowRight className="h-4 w-4" />
            </button>
            <button
              onClick={() => navigate('/dashboard')}
              className="inline-flex items-center gap-2 rounded-full bg-white/10 border border-white/25 px-6 py-3 text-sm font-semibold text-white hover:bg-white/20 transition cursor-pointer"
            >
              Build Custom Itinerary
            </button>
          </div>
        </div>

        {/* Highlight strip */}
        <div className="relative mt-12 grid grid-cols-1 sm:grid-cols-3 gap-4 border-t border-white/15 pt-7">
          {[
            { icon: MapPin, title: 'Grounded Itineraries', desc: 'Day-by-day attractions, hours & route links' },
            { icon: Wallet, title: 'Smart Budget Engine', desc: '6-category cost estimator & savings advice' },
            { icon: CloudSun, title: 'Weather & Packing', desc: 'Live API ready with seasonal fallback tips' },
          ].map(({ icon: Icon, title, desc }) => (
            <div key={title} className="flex items-start gap-3">
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-white/12">
                <Icon className="h-4 w-4 text-[#F08E6B]" />
              </div>
              <div>
                <div className="text-sm font-bold">{title}</div>
                <div className="text-xs text-white/70 mt-0.5">{desc}</div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Search & Popular Destinations */}
      <section className="space-y-6">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div>
            <h2 className="font-display text-2xl sm:text-3xl font-bold text-[#0F3D3E]">
              Popular Destinations
            </h2>
            <p className="text-sm text-[#5A6E6D] mt-1">
              Click any destination to instantly generate an editable itinerary and budget estimate.
            </p>
          </div>

          <div className="relative w-full md:w-80">
            <Search className="h-4 w-4 text-[#728483] absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search Ooty, Goa, beach, Tamil Nadu..."
              className="w-full rounded-full border border-[#D4DDD9] bg-white pl-10 pr-4 py-2.5 text-sm outline-none focus:border-[#0F3D3E] shadow-xs"
            />
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          {CATEGORIES.map((c) => (
            <button
              key={c}
              onClick={() => setCategory(c)}
              className={`rounded-full px-4 py-1.5 text-xs font-semibold transition cursor-pointer ${
                category === c
                  ? 'bg-[#0F3D3E] text-white'
                  : 'bg-white border border-[#E3E6E2] text-[#395150] hover:border-[#0F3D3E]'
              }`}
            >
              {c}
            </button>
          ))}
        </div>

        {loading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-72 rounded-2xl bg-[#E9ECE9] animate-pulse" />
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {filtered.map((dest) => (
              <DestinationCard key={dest.id} destination={dest} onPlan={handlePlan} />
            ))}
          </div>
        )}

        {!loading && filtered.length === 0 && (
          <div className="rounded-2xl bg-white border border-[#E3E6E2] p-10 text-center text-sm text-[#5A6E6D]">
            No destinations matched your filter. Try asking the AI chatbot directly!
          </div>
        )}
      </section>
    </div>
  );
}
