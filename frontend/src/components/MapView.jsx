import React from 'react';
import { MapPin, Navigation, ExternalLink, Route } from 'lucide-react';

export default function MapView({ mapData }) {
  if (!mapData) return null;

  return (
    <div className="rounded-2xl bg-white border border-[#E3E6E2] overflow-hidden shadow-xs">
      <div className="flex flex-wrap items-center justify-between gap-2 p-4 border-b border-[#ECEFEA]">
        <div>
          <h3 className="font-display text-base font-bold text-[#0F3D3E] flex items-center gap-1.5">
            <MapPin className="h-4 w-4 text-[#E06D44]" />
            {mapData.destination} Interactive Map & Route
          </h3>
          <p className="text-xs text-[#647877] mt-0.5">
            {mapData.markers?.length || 0} planned stop(s) · approx. straight-line span{' '}
            {mapData.total_route_km || 0} km
          </p>
        </div>
        <div className="flex items-center gap-2 no-print">
          <a
            href={mapData.google_maps_directions_url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 rounded-full bg-[#0F3D3E] px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-[#1A5859] transition"
          >
            <Navigation className="h-3.5 w-3.5" />
            Google Directions
          </a>
          <a
            href={mapData.google_maps_search_url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1 rounded-full border border-[#D4DDD9] px-3 py-1.5 text-xs font-medium text-[#0F3D3E] hover:bg-[#F3F5F2] transition"
          >
            Explore
            <ExternalLink className="h-3 w-3" />
          </a>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12">
        <div className="lg:col-span-7 h-72 lg:h-80 bg-[#EAF0EE] relative">
          <iframe
            title={`Map of ${mapData.destination}`}
            src={mapData.osm_embed_url}
            className="h-full w-full border-0"
            loading="lazy"
          />
        </div>

        <div className="lg:col-span-5 p-4 border-t lg:border-t-0 lg:border-l border-[#ECEFEA] max-h-80 overflow-y-auto">
          <div className="text-xs uppercase tracking-wider font-semibold text-[#647877] mb-3 flex items-center gap-1.5">
            <Route className="h-3.5 w-3.5 text-[#E06D44]" />
            Stops & Direct Map Links
          </div>
          <div className="space-y-2.5">
            {(mapData.markers || []).map((m) => (
              <a
                key={`${m.order}-${m.name}`}
                href={m.maps_url}
                target="_blank"
                rel="noreferrer"
                className="flex items-start gap-3 rounded-xl border border-[#ECEFEA] p-2.5 hover:border-[#0F3D3E] hover:bg-[#F7F9F8] transition group"
              >
                <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-[#0F3D3E] text-white text-xs font-bold">
                  {m.order}
                </span>
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-semibold text-[#0F3D3E] truncate group-hover:text-[#E06D44]">
                    {m.name}
                  </div>
                  <div className="text-xs text-[#647877]">
                    {m.area} · {m.type}
                  </div>
                </div>
                <ExternalLink className="h-3.5 w-3.5 text-[#8EA19F] shrink-0 mt-1" />
              </a>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
