import React from 'react';
import { MapPin, Calendar, IndianRupee, ThermometerSun, ArrowRight } from 'lucide-react';

const GRADIENTS = {
  ooty: 'from-[#0F3D3E] via-[#1E6F72] to-[#4F8A8B]',
  kodaikanal: 'from-[#1B4332] via-[#2D6A4F] to-[#52B788]',
  yercaud: 'from-[#283618] via-[#4A6741] to-[#7B9E6B]',
  mahabalipuram: 'from-[#7C3A21] via-[#C4633E] to-[#E9A178]',
  pondicherry: 'from-[#1D4E89] via-[#3A7CA5] to-[#81C3D7]',
  munnar: 'from-[#134E4A] via-[#0F766E] to-[#2DD4BF]',
  goa: 'from-[#9A3412] via-[#EA580C] to-[#FB923C]',
  jaipur: 'from-[#881337] via-[#BE123C] to-[#F43F5E]',
  madurai: 'from-[#713F12] via-[#B45309] to-[#F59E0B]',
};

export default function DestinationCard({ destination, onPlan }) {
  const grad = GRADIENTS[destination.id] || 'from-[#0F3D3E] to-[#1E6F72]';

  return (
    <div className="group flex flex-col overflow-hidden rounded-2xl bg-white border border-[#E3E6E2] shadow-xs hover:shadow-lg transition-all duration-200 hover:-translate-y-0.5">
      <div className={`relative h-40 bg-gradient-to-br ${grad} p-5 flex flex-col justify-between text-white`}>
        <div className="flex items-start justify-between">
          <span className="inline-flex items-center gap-1 rounded-full bg-white/20 backdrop-blur-sm px-2.5 py-1 text-xs font-medium">
            <MapPin className="h-3 w-3" />
            {destination.state}
          </span>
          {destination.typical_weather && (
            <span className="inline-flex items-center gap-1 rounded-full bg-black/20 backdrop-blur-sm px-2.5 py-1 text-xs font-medium">
              <ThermometerSun className="h-3 w-3" />
              {destination.typical_weather.temp_c}°C
            </span>
          )}
        </div>
        <div>
          <h3 className="font-display text-2xl font-bold tracking-tight">{destination.name}</h3>
          <p className="text-xs text-white/90 line-clamp-1 mt-0.5">{destination.tagline}</p>
        </div>
      </div>

      <div className="flex flex-1 flex-col p-5">
        <p className="text-sm text-[#4A5E5D] line-clamp-2 leading-relaxed">{destination.description}</p>

        <div className="mt-4 flex flex-wrap gap-1.5">
          {(destination.category || []).slice(0, 3).map((tag) => (
            <span
              key={tag}
              className="rounded-full bg-[#F0F3F2] px-2.5 py-0.5 text-xs font-medium text-[#2A4746]"
            >
              {tag}
            </span>
          ))}
        </div>

        <div className="mt-5 pt-4 border-t border-[#ECEFEA] flex items-center justify-between">
          <div className="flex flex-col">
            <span className="text-[11px] uppercase tracking-wider text-[#728483] font-semibold">
              Est. from
            </span>
            <span className="flex items-center font-display text-base font-bold text-[#0F3D3E]">
              <IndianRupee className="h-3.5 w-3.5" />
              {destination.min_budget_per_person?.toLocaleString('en-IN')}
              <span className="text-xs font-normal text-[#6B7E7D] ml-1">/person</span>
            </span>
          </div>
          <button
            onClick={() => onPlan(destination)}
            className="inline-flex items-center gap-1.5 rounded-full bg-[#0F3D3E] px-4 py-2 text-xs font-semibold text-white group-hover:bg-[#E06D44] transition cursor-pointer"
          >
            <Calendar className="h-3.5 w-3.5" />
            Plan {destination.ideal_days}d
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>
    </div>
  );
}
