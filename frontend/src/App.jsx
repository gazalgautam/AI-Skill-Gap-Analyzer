import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import AuthModal from './components/AuthModal';

// Temporary lazy-load stubs for compiles
import Home from './pages/Home';
import Features from './pages/Features';

export default function App() {
  const [user, setUser] = useState(null);
  const [authOpen, setAuthOpen] = useState(false);
  
  // Shared analysis state: if user uploads a resume on Home, it loads here 
  // and they automatically see it when navigating/transitioning to the Dashboard.
  const [activeAnalysis, setActiveAnalysis] = useState(null);

  // Load user session on startup
  useEffect(() => {
    const savedUser = localStorage.getItem('sb_user');
    if (savedUser) {
      try {
        setUser(JSON.parse(savedUser));
      } catch (e) {
        localStorage.removeItem('sb_user');
      }
    }
  }, []);

  const handleAuthSuccess = (userData, token) => {
    setUser(userData);
    localStorage.setItem('sb_user', JSON.stringify(userData));
    localStorage.setItem('sb_token', token);
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.setItem('sb_user', '');
    localStorage.setItem('sb_token', '');
    setActiveAnalysis(null);
  };

  return (
    <BrowserRouter>
      <div className="app-root flex flex-col min-h-screen selection:bg-violet-100/80">

        {/* ── Global Floating Orbs (persistent across all pages) ── */}
        <div className="orb-container" aria-hidden="true">
          <div className="orb orb-pink" />
          <div className="orb orb-lavender" />
          <div className="orb orb-blue" />
          <div className="orb orb-violet" />
        </div>

        {/* ── Content Layer ── */}
        <div className="content-layer flex flex-col min-h-screen">

          {/* Floating Header Navbar */}
          <Navbar 
            user={user} 
            onLogout={handleLogout} 
            onOpenAuth={() => setAuthOpen(true)} 
          />

          {/* Dynamic Pages */}
          <main className="flex-grow pt-24">
            <Routes>
              <Route 
                path="/" 
                element={
                  <Home 
                    user={user} 
                    setActiveAnalysis={setActiveAnalysis} 
                    onOpenAuth={() => setAuthOpen(true)} 
                  />
                } 
              />
              <Route 
                path="/features" 
                element={
                  <Features 
                    user={user} 
                    activeAnalysis={activeAnalysis} 
                    setActiveAnalysis={setActiveAnalysis} 
                    onOpenAuth={() => setAuthOpen(true)}
                  />
                } 
              />
            </Routes>
          </main>

          {/* Global Footer */}
          <Footer />

          {/* Global Modal Trigger */}
          <AuthModal 
            isOpen={authOpen} 
            onClose={() => setAuthOpen(false)} 
            onAuthSuccess={handleAuthSuccess} 
          />
        </div>
      </div>
    </BrowserRouter>
  );
}
