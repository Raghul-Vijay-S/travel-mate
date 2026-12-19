import React, { useEffect, useRef, useState } from 'react';
import { Send, Sparkles, Bot, User, Loader2, Trash2 } from 'lucide-react';

const SUGGESTIONS = [
  'Plan a 3-day trip to Ooty with 4 friends under ₹15,000',
  'Suggest places to visit in Tamil Nadu under ₹5,000',
  'What is the weather in Kodaikanal?',
  'Suggest hotels in Ooty',
  'Reduce the budget to ₹7,000',
  'Change Day 2',
];

function SimpleMarkdown({ text }) {
  // Safe lightweight markdown renderer (bold, italic, headings, lists, blockquotes)
  const lines = (text || '').split('\n');
  const formatInline = (str) => {
    const parts = str.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/g);
    return parts.map((p, idx) => {
      if (p.startsWith('**') && p.endsWith('**')) {
        return (
          <strong key={idx} className="font-semibold text-[#0F3D3E]">
            {p.slice(2, -2)}
          </strong>
        );
      }
      if (p.startsWith('*') && p.endsWith('*')) {
        return (
          <em key={idx} className="italic text-[#4A5E5D]">
            {p.slice(1, -1)}
          </em>
        );
      }
      return p;
    });
  };

  return (
    <div className="space-y-1.5 text-sm leading-relaxed">
      {lines.map((line, i) => {
        const t = line.trim();
        if (!t) return <div key={i} className="h-1" />;
        if (t.startsWith('### ')) {
          return (
            <h4 key={i} className="font-display text-sm font-bold text-[#0F3D3E] pt-1.5">
              {t.slice(4)}
            </h4>
          );
        }
        if (t.startsWith('> ')) {
          return (
            <div
              key={i}
              className="rounded-lg bg-[#FEF6EE] border-l-3 border-[#E06D44] px-3 py-1.5 text-xs text-[#6B421E]"
            >
              {formatInline(t.slice(2))}
            </div>
          );
        }
        if (t.startsWith('- ')) {
          return (
            <div key={i} className="flex gap-2 pl-1">
              <span className="text-[#E06D44] font-bold">•</span>
              <span>{formatInline(t.slice(2))}</span>
            </div>
          );
        }
        return <p key={i}>{formatInline(t)}</p>;
      })}
    </div>
  );
}

export default function Chatbot({ messages, onSend, loading, context, onClear }) {
  const [input, setInput] = useState('');
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSubmit = (e) => {
    e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || loading) return;
    onSend(trimmed);
    setInput('');
  };

  return (
    <div className="flex flex-col h-[calc(100vh-11rem)] min-h-[520px] rounded-2xl bg-white border border-[#E3E6E2] shadow-xs overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-[#ECEFEA] px-5 py-3.5 bg-[#FAFBF9]">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#0F3D3E] text-white">
            <Bot className="h-5 w-5" />
          </div>
          <div>
            <div className="font-display text-sm font-bold text-[#0F3D3E]">
              TravelMate AI Assistant
            </div>
            <div className="text-xs text-[#647877] flex items-center gap-1">
              <span className="h-2 w-2 rounded-full bg-emerald-500 inline-block" />
              Context-aware planning ready
            </div>
          </div>
        </div>
        {onClear && (
          <button
            onClick={onClear}
            title="Start new conversation"
            className="inline-flex items-center gap-1 rounded-full border border-[#D4DDD9] px-3 py-1.5 text-xs font-medium text-[#5A6E6D] hover:bg-[#FCECE6] hover:text-[#B94A29] hover:border-[#F4C4B2] transition cursor-pointer"
          >
            <Trash2 className="h-3.5 w-3.5" />
            New Chat
          </button>
        )}
      </div>

      {/* Extracted Context Pills */}
      {context && Object.keys(context).length > 0 && (
        <div className="flex flex-wrap items-center gap-1.5 border-b border-[#ECEFEA] bg-[#F7F9F8] px-5 py-2 text-[11px]">
          <span className="font-semibold text-[#647877] uppercase tracking-wider mr-1">
            Memory:
          </span>
          {context.destination && (
            <span className="rounded-full bg-[#0F3D3E] text-white px-2.5 py-0.5 font-medium">
              {context.destination}
            </span>
          )}
          {context.duration && (
            <span className="rounded-full bg-white border border-[#D4DDD9] text-[#0F3D3E] px-2.5 py-0.5">
              {context.duration} days
            </span>
          )}
          {context.travellers && (
            <span className="rounded-full bg-white border border-[#D4DDD9] text-[#0F3D3E] px-2.5 py-0.5">
              {context.travellers} traveller(s)
            </span>
          )}
          {context.target_budget && (
            <span className="rounded-full bg-[#FDF1EC] border border-[#F4C4B2] text-[#9A3412] px-2.5 py-0.5 font-medium">
              ₹{Number(context.target_budget).toLocaleString('en-IN')}
            </span>
          )}
          {context.accommodation_preference && (
            <span className="rounded-full bg-white border border-[#D4DDD9] text-[#395150] px-2.5 py-0.5">
              {context.accommodation_preference}
            </span>
          )}
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-5 py-4 space-y-4">
        {messages.map((msg, idx) => {
          const isUser = msg.role === 'user';
          return (
            <div key={idx} className={`flex gap-3 ${isUser ? 'justify-end' : 'justify-start'}`}>
              {!isUser && (
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[#0F3D3E] text-white mt-0.5">
                  <Sparkles className="h-4 w-4" />
                </div>
              )}
              <div
                className={`max-w-[85%] rounded-2xl px-4 py-3 ${
                  isUser
                    ? 'bg-[#0F3D3E] text-white rounded-br-sm'
                    : 'bg-[#F5F7F5] text-[#1E3332] border border-[#E6EBE7] rounded-bl-sm'
                }`}
              >
                {isUser ? (
                  <p className="text-sm leading-relaxed">{msg.text}</p>
                ) : (
                  <SimpleMarkdown text={msg.text} />
                )}
              </div>
              {isUser && (
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[#E06D44] text-white mt-0.5">
                  <User className="h-4 w-4" />
                </div>
              )}
            </div>
          );
        })}

        {loading && (
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-[#0F3D3E] text-white">
              <Loader2 className="h-4 w-4 animate-spin" />
            </div>
            <div className="rounded-2xl bg-[#F5F7F5] border border-[#E6EBE7] px-4 py-2.5 text-sm text-[#5A6E6D]">
              Crafting your personalized travel plan...
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      {/* Quick suggestions */}
      <div className="border-t border-[#ECEFEA] bg-[#FAFBF9] px-4 pt-2.5 pb-1.5 overflow-x-auto flex gap-1.5">
        {SUGGESTIONS.map((s) => (
          <button
            key={s}
            type="button"
            disabled={loading}
            onClick={() => onSend(s)}
            className="shrink-0 rounded-full border border-[#D7DFDC] bg-white px-3 py-1 text-xs font-medium text-[#2A4746] hover:border-[#E06D44] hover:text-[#E06D44] transition cursor-pointer disabled:opacity-50"
          >
            {s}
          </button>
        ))}
      </div>

      {/* Input */}
      <form onSubmit={handleSubmit} className="flex items-center gap-2 p-3 bg-white">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask anything — e.g. 'Plan a 3-day trip to Kodaikanal under ₹12,000'..."
          className="flex-1 rounded-full border border-[#D4DDD9] bg-[#FAFBF9] px-4 py-2.5 text-sm outline-none focus:border-[#0F3D3E] focus:bg-white transition"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-[#E06D44] text-white hover:bg-[#C95C36] disabled:opacity-45 transition cursor-pointer"
        >
          <Send className="h-4 w-4" />
        </button>
      </form>
    </div>
  );
}
