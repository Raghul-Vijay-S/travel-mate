import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Calendar, IndianRupee, Users, Trash2, ExternalLink, Printer, Bookmark } from 'lucide-react';
import { api } from '../services/api';

export default function MyTrips({ onLoadTrip }) {
  const navigate = useNavigate();
  const [trips, setTrips] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchTrips = async () => {
    setLoading(true);
    try {
      const res = await api.listTrips();
      setTrips(res.trips || []);
    } catch {
      setTrips([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTrips();
  }, []);

  const handleDelete = async (tripId) => {
    await api.deleteTrip(tripId);
    setTrips((prev) => prev.filter((t) => t.trip_id !== tripId));
  };

  const handleOpen = (trip) => {
    const plan = trip.summary && Object.keys(trip.summary).length > 0
      ? trip.summary
      : {
          destination: trip.destination,
          duration: trip.duration,
          travellers: trip.number_of_travellers,
          target_budget: trip.travel_budget,
          starting_location: trip.starting_location,
          days: (trip.itineraries || []).map((i) => i.data),
        };
    onLoadTrip(plan);
    navigate('/dashboard');
  };

  return (
    <div className="space-y-6 pb-16">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-3xl font-extrabold text-[#0F3D3E]">My Saved Trips</h1>
          <p className="text-sm text-[#5A6E6D] mt-1">
            Review, edit, delete, or export your saved itineraries as PDF.
          </p>
        </div>
        <button
          onClick={() => window.print()}
          className="no-print inline-flex items-center gap-1.5 rounded-full border border-[#D4DDD9] bg-white px-4 py-2 text-sm font-semibold text-[#0F3D3E] hover:bg-[#F3F5F2] cursor-pointer"
        >
          <Printer className="h-4 w-4" />
          Print All
        </button>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[1, 2].map((i) => (
            <div key={i} className="h-44 rounded-2xl bg-[#E9ECE9] animate-pulse" />
          ))}
        </div>
      ) : trips.length === 0 ? (
        <div className="rounded-2xl bg-white border border-[#E3E6E2] p-12 text-center">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-[#F3F5F2] text-[#0F3D3E] mb-3">
            <Bookmark className="h-6 w-6" />
          </div>
          <h3 className="font-display text-lg font-bold text-[#0F3D3E]">No saved trips yet</h3>
          <p className="text-sm text-[#647877] mt-1">
            Plan a trip in AI Chat or the Itinerary Dashboard and click <strong>Save Trip</strong>.
          </p>
          <button
            onClick={() => navigate('/chat')}
            className="mt-5 rounded-full bg-[#E06D44] px-5 py-2.5 text-sm font-bold text-white hover:bg-[#C95C36] cursor-pointer"
          >
            Start Planning Now
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {trips.map((trip) => (
            <div
              key={trip.trip_id}
              className="rounded-2xl bg-white border border-[#E3E6E2] p-5 shadow-xs flex flex-col justify-between print-card"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3 className="font-display text-xl font-bold text-[#0F3D3E]">
                      {trip.title || `${trip.duration}-Day ${trip.destination} Plan`}
                    </h3>
                    <p className="text-xs text-[#647877] mt-0.5">
                      From {trip.starting_location} → {trip.destination}
                    </p>
                  </div>
                  <button
                    onClick={() => handleDelete(trip.trip_id)}
                    title="Delete trip"
                    className="no-print rounded-lg p-1.5 text-[#8EA19F] hover:bg-[#FCECE6] hover:text-[#B94A29] transition cursor-pointer"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>

                <div className="mt-4 flex flex-wrap gap-2 text-xs">
                  <span className="inline-flex items-center gap-1 rounded-full bg-[#F3F5F2] px-3 py-1 font-medium text-[#0F3D3E]">
                    <Calendar className="h-3.5 w-3.5 text-[#E06D44]" />
                    {trip.duration} Days
                  </span>
                  <span className="inline-flex items-center gap-1 rounded-full bg-[#F3F5F2] px-3 py-1 font-medium text-[#0F3D3E]">
                    <Users className="h-3.5 w-3.5 text-[#E06D44]" />
                    {trip.number_of_travellers} Traveller(s)
                  </span>
                  <span className="inline-flex items-center gap-1 rounded-full bg-[#FDF1EC] px-3 py-1 font-semibold text-[#9A3412]">
                    <IndianRupee className="h-3.5 w-3.5" />
                    {Number(trip.travel_budget || 0).toLocaleString('en-IN')} Target
                  </span>
                </div>
              </div>

              <div className="no-print mt-5 pt-4 border-t border-[#ECEFEA] flex items-center justify-between">
                <span className="text-[11px] text-[#7A8E8D]">
                  Saved {String(trip.created_at || '').slice(0, 10)}
                </span>
                <button
                  onClick={() => handleOpen(trip)}
                  className="inline-flex items-center gap-1.5 rounded-full bg-[#0F3D3E] px-4 py-1.5 text-xs font-semibold text-white hover:bg-[#1A5859] cursor-pointer"
                >
                  Open & Edit
                  <ExternalLink className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
