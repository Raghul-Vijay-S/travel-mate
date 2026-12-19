import React, { useState } from 'react';
import { X, Compass, Loader2 } from 'lucide-react';
import { api, setAuthSession } from '../services/api';

export default function AuthModal({ open, onClose, onAuthSuccess }) {
  const [mode, setMode] = useState('login');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  if (!open) return null;

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res =
        mode === 'register'
          ? await api.register({ name, email, password })
          : await api.login({ email, password });
      setAuthSession(res.token, res.user);
      onAuthSuccess(res.user);
      onClose();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/45 backdrop-blur-xs p-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl border border-[#E3E6E2] relative">
        <button
          onClick={onClose}
          className="absolute right-4 top-4 rounded-full p-1.5 text-[#647877] hover:bg-[#F3F5F2] cursor-pointer"
        >
          <X className="h-5 w-5" />
        </button>

        <div className="flex items-center gap-2.5 mb-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#0F3D3E] text-white">
            <Compass className="h-5 w-5" />
          </div>
          <div>
            <h2 className="font-display text-xl font-bold text-[#0F3D3E]">
              {mode === 'login' ? 'Welcome back' : 'Create your account'}
            </h2>
            <p className="text-xs text-[#647877]">Save trips & sync conversations securely</p>
          </div>
        </div>

        <div className="mb-4 flex rounded-xl bg-[#F3F5F2] p-1">
          {['login', 'register'].map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => {
                setMode(m);
                setError('');
              }}
              className={`flex-1 rounded-lg py-1.5 text-sm font-semibold transition cursor-pointer ${
                mode === m ? 'bg-white text-[#0F3D3E] shadow-xs' : 'text-[#647877]'
              }`}
            >
              {m === 'login' ? 'Sign In' : 'Register'}
            </button>
          ))}
        </div>

        {error && (
          <div className="mb-4 rounded-xl bg-[#FDF1EC] border border-[#F4C4B2] px-3.5 py-2.5 text-xs font-medium text-[#9A3412]">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3.5">
          {mode === 'register' && (
            <div>
              <label className="block text-xs font-semibold text-[#3B5251] mb-1">Full Name</label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Arun Kumar"
                className="w-full rounded-xl border border-[#D4DDD9] px-3.5 py-2.5 text-sm outline-none focus:border-[#0F3D3E]"
              />
            </div>
          )}
          <div>
            <label className="block text-xs font-semibold text-[#3B5251] mb-1">Email Address</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              className="w-full rounded-xl border border-[#D4DDD9] px-3.5 py-2.5 text-sm outline-none focus:border-[#0F3D3E]"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-[#3B5251] mb-1">Password</label>
            <input
              type="password"
              required
              minLength={6}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Minimum 6 characters"
              className="w-full rounded-xl border border-[#D4DDD9] px-3.5 py-2.5 text-sm outline-none focus:border-[#0F3D3E]"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full mt-2 flex items-center justify-center gap-2 rounded-xl bg-[#0F3D3E] py-2.5 text-sm font-semibold text-white hover:bg-[#175253] disabled:opacity-60 transition cursor-pointer"
          >
            {loading && <Loader2 className="h-4 w-4 animate-spin" />}
            {mode === 'login' ? 'Sign In' : 'Create Account'}
          </button>
        </form>
      </div>
    </div>
  );
}
