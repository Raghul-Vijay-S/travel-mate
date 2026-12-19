import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Compass, MessageSquare, LayoutDashboard, Bookmark, LogOut, User, Sparkles } from 'lucide-react';

export default function Navbar({ user, onOpenAuth, onLogout, health }) {
  const location = useLocation();

  const links = [
    { to: '/', label: 'Home', icon: Compass },
    { to: '/chat', label: 'AI Chat', icon: MessageSquare },
    { to: '/dashboard', label: 'Itinerary & Budget', icon: LayoutDashboard },
    { to: '/my-trips', label: 'My Trips', icon: Bookmark },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-[#E3E6E2] bg-[#F7F6F2]/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
        <Link to="/" className="flex items-center gap-2.5 group">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#0F3D3E] text-white shadow-sm transition group-hover:scale-105">
            <Compass className="h-5 w-5" />
          </div>
          <div>
            <div className="font-display text-lg font-bold tracking-tight text-[#0F3D3E] leading-none">
              TravelMate <span className="text-[#E06D44]">AI</span>
            </div>
            <div className="text-[11px] font-medium text-[#5A6E6D] mt-0.5 flex items-center gap-1">
              <Sparkles className="h-3 w-3 text-[#E06D44]" />
              {health?.gemini_configured ? 'Gemini Live Mode' : 'RAG Smart Assistant'}
            </div>
          </div>
        </Link>

        <nav className="hidden md:flex items-center gap-1 rounded-full bg-white p-1 border border-[#E3E6E2] shadow-xs">
          {links.map(({ to, label, icon: Icon }) => {
            const active = location.pathname === to;
            return (
              <Link
                key={to}
                to={to}
                className={`flex items-center gap-1.5 rounded-full px-4 py-2 text-sm font-medium transition ${
                  active
                    ? 'bg-[#0F3D3E] text-white shadow-xs'
                    : 'text-[#395150] hover:bg-[#F0F2EF] hover:text-[#0F3D3E]'
                }`}
              >
                <Icon className="h-4 w-4" />
                {label}
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          {user ? (
            <div className="flex items-center gap-2">
              <div className="hidden sm:flex items-center gap-2 rounded-full bg-white border border-[#E3E6E2] px-3 py-1.5 text-sm font-medium text-[#0F3D3E]">
                <User className="h-4 w-4 text-[#E06D44]" />
                {user.name}
              </div>
              <button
                onClick={onLogout}
                title="Sign out"
                className="flex h-9 w-9 items-center justify-center rounded-full border border-[#E3E6E2] bg-white text-[#5A6E6D] hover:bg-[#FCECE6] hover:text-[#C84E27] transition cursor-pointer"
              >
                <LogOut className="h-4 w-4" />
              </button>
            </div>
          ) : (
            <button
              onClick={onOpenAuth}
              className="rounded-full bg-[#0F3D3E] px-4 py-2 text-sm font-semibold text-white hover:bg-[#175253] transition cursor-pointer"
            >
              Sign In
            </button>
          )}
        </div>
      </div>

      {/* Mobile bottom-friendly strip */}
      <nav className="flex md:hidden items-center justify-around border-t border-[#E3E6E2] bg-white px-2 py-1.5">
        {links.map(({ to, label, icon: Icon }) => {
          const active = location.pathname === to;
          return (
            <Link
              key={to}
              to={to}
              className={`flex flex-col items-center gap-0.5 rounded-lg px-2.5 py-1 text-[11px] font-medium ${
                active ? 'text-[#E06D44]' : 'text-[#5A6E6D]'
              }`}
            >
              <Icon className="h-4 w-4" />
              <span>{label.split(' ')[0]}</span>
            </Link>
          );
        })}
      </nav>
    </header>
  );
}
