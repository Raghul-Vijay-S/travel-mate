import React, { useEffect, useState } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import AuthModal from './components/AuthModal';
import Home from './pages/Home';
import Chat from './pages/Chat';
import Dashboard from './pages/Dashboard';
import MyTrips from './pages/MyTrips';
import { api, getStoredUser, setAuthSession } from './services/api';

export default function App() {
  const [user, setUser] = useState(getStoredUser());
  const [authOpen, setAuthOpen] = useState(false);
  const [health, setHealth] = useState(null);
  const [currentPlan, setCurrentPlan] = useState(null);
  const [chatContext, setChatContext] = useState({});
  const [messages, setMessages] = useState([]);
  const [sessionId, setSessionId] = useState(() => {
    const existing = localStorage.getItem('tm_session_id');
    if (existing) return existing;
    const id = `sess_${Date.now()}`;
    localStorage.setItem('tm_session_id', id);
    return id;
  });

  useEffect(() => {
    api.health().then(setHealth).catch(() => {});
  }, []);

  const handleSelectDestination = async (dest) => {
    try {
      const res = await api.generatePlan({
        destination: dest.name,
        duration: dest.ideal_days || 3,
        travellers: 2,
        budget: Math.max(5000, (dest.min_budget_per_person || 3000) * 2),
        starting_location: 'Chennai',
        accommodation_preference: 'Budget Hotel',
        transportation_preference: 'Bus',
      });
      setCurrentPlan(res.plan);
      setChatContext({
        destination: dest.name,
        duration: dest.ideal_days || 3,
        travellers: 2,
        target_budget: Math.max(5000, (dest.min_budget_per_person || 3000) * 2),
      });
    } catch (err) {
      console.error(err);
    }
  };

  const handleLogout = () => {
    setAuthSession('', null);
    setUser(null);
  };

  const handleResetSession = () => {
    const id = `sess_${Date.now()}`;
    localStorage.setItem('tm_session_id', id);
    setSessionId(id);
    setMessages([]);
    setChatContext({});
  };

  return (
    <BrowserRouter>
      <div className="min-h-screen flex flex-col bg-[#F7F6F2]">
        <Navbar
          user={user}
          onOpenAuth={() => setAuthOpen(true)}
          onLogout={handleLogout}
          health={health}
        />

        <main className="mx-auto w-full max-w-7xl flex-1 px-4 pt-6 sm:px-6">
          <Routes>
            <Route path="/" element={<Home onSelectDestination={handleSelectDestination} />} />
            <Route
              path="/chat"
              element={
                <Chat
                  currentPlan={currentPlan}
                  onPlanGenerated={setCurrentPlan}
                  chatContext={chatContext}
                  setChatContext={setChatContext}
                  messages={messages}
                  setMessages={setMessages}
                  sessionId={sessionId}
                  onResetSession={handleResetSession}
                />
              }
            />
            <Route
              path="/dashboard"
              element={
                <Dashboard
                  currentPlan={currentPlan}
                  onPlanGenerated={setCurrentPlan}
                />
              }
            />
            <Route
              path="/my-trips"
              element={<MyTrips onLoadTrip={setCurrentPlan} />}
            />
          </Routes>
        </main>

        <footer className="no-print border-t border-[#E3E6E2] bg-white py-5 text-center text-xs text-[#647877]">
          <strong>TravelMate AI</strong> — Intelligent Travel Planner Chatbot using Generative AI ·
          Budget & availability figures shown are estimates for planning purposes.
        </footer>

        <AuthModal
          open={authOpen}
          onClose={() => setAuthOpen(false)}
          onAuthSuccess={setUser}
        />
      </div>
    </BrowserRouter>
  );
}
