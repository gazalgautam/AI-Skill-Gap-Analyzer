import React, { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Sparkles, LogIn, LogOut, LayoutDashboard, Home, User as UserIcon, Menu, X } from 'lucide-react';

export default function Navbar({ user, onLogout, onOpenAuth }) {
  const location = useLocation();
  const isFeatures = location.pathname === '/features';
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      if (window.scrollY > 15) {
        setScrolled(true);
      } else {
        setScrolled(false);
      }
    };

    window.addEventListener('scroll', handleScroll);
    handleScroll(); // Trigger once on mount/load

    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <nav className={`fixed left-1/2 -translate-x-1/2 z-50 w-[92%] max-w-6xl transition-all duration-500 ease-in-out ${
      scrolled ? 'top-3 w-[94%]' : 'top-6 w-[92%]'
    }`}>
      <div className={`transition-all duration-500 ease-in-out flex flex-col gap-4 rounded-3xl ${
        scrolled || mobileMenuOpen
          ? 'glass-panel px-6 py-3.5 shadow-premium border-white/60 bg-white/70 backdrop-blur-md'
          : 'px-6 py-5 border border-transparent bg-transparent shadow-none'
      }`}>
        
        {/* Main Bar */}
        <div className="flex items-center justify-between">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2 group">
            <div className="p-2 bg-gradient-to-tr from-brand-600 to-violet-500 rounded-xl text-white shadow-[0_4px_12px_rgba(99,102,241,0.25)] group-hover:scale-105 duration-300">
              <Sparkles size={20} className="animate-pulse" />
            </div>
            <span className="font-display font-bold text-xl text-slate-800 tracking-tight">
              SkillBridge<span className="text-brand-600">.AI</span>
            </span>
          </Link>

          {/* Desktop Links */}
          <div className="hidden md:flex items-center gap-1 font-medium text-slate-600">
            <Link
              to="/"
              className={`px-4 py-2 rounded-full transition-all duration-300 flex items-center gap-1.5 ${
                location.pathname === '/' 
                  ? 'text-brand-600 bg-brand-50/50' 
                  : 'hover:text-slate-900 hover:bg-slate-100/50'
              }`}
            >
              <Home size={16} />
              Home
            </Link>
            <Link
              to="/features"
              className={`px-4 py-2 rounded-full transition-all duration-300 flex items-center gap-1.5 ${
                isFeatures 
                  ? 'text-brand-600 bg-brand-50/50' 
                  : 'hover:text-slate-900 hover:bg-slate-100/50'
              }`}
            >
              <LayoutDashboard size={16} />
              Features Dashboard
            </Link>
          </div>

          {/* Right Action buttons */}
          <div className="flex items-center gap-2">
            <div className="hidden sm:flex items-center gap-3">
              {user ? (
                <div className="flex items-center gap-3">
                  <div className="flex items-center gap-2 text-slate-700 bg-slate-100/80 px-4 py-2 rounded-full border border-slate-200/50">
                    <UserIcon size={15} className="text-slate-500" />
                    <span className="text-sm font-medium">{user.name}</span>
                    {user.role === 'admin' && (
                      <span className="text-[10px] bg-brand-600 text-white font-bold px-2 py-0.5 rounded-full uppercase">Admin</span>
                    )}
                  </div>
                  <button
                    onClick={onLogout}
                    className="px-4 py-2 text-slate-600 hover:text-slate-950 font-medium transition-all duration-300 flex items-center gap-1.5"
                  >
                    <LogOut size={16} />
                    <span>Logout</span>
                  </button>
                </div>
              ) : (
                <button
                  onClick={onOpenAuth}
                  className="btn-primary py-2 px-5 text-sm"
                >
                  <LogIn size={16} />
                  Get Started
                </button>
              )}
            </div>

            {/* Mobile hamburger toggle button */}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 text-slate-600 hover:text-slate-950 bg-slate-100/60 rounded-xl md:hidden transition-all duration-200"
            >
              {mobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>

        {/* Mobile Dropdown Panel */}
        {mobileMenuOpen && (
          <div className="md:hidden border-t border-slate-200/50 pt-4 flex flex-col gap-3 font-medium text-slate-600 animate-in fade-in slide-in-from-top-2 duration-300">
            <Link
              to="/"
              onClick={() => setMobileMenuOpen(false)}
              className={`px-4 py-2.5 rounded-xl flex items-center gap-2 transition-all ${
                location.pathname === '/' ? 'text-brand-600 bg-brand-50/50' : 'hover:bg-slate-100/50'
              }`}
            >
              <Home size={16} />
              Home
            </Link>
            <Link
              to="/features"
              onClick={() => setMobileMenuOpen(false)}
              className={`px-4 py-2.5 rounded-xl flex items-center gap-2 transition-all ${
                isFeatures ? 'text-brand-600 bg-brand-50/50' : 'hover:bg-slate-100/50'
              }`}
            >
              <LayoutDashboard size={16} />
              Features Dashboard
            </Link>

            {/* Mobile Auth button list */}
            <div className="sm:hidden border-t border-slate-100 pt-3">
              {user ? (
                <div className="space-y-3">
                  <div className="flex items-center gap-2 text-slate-700 bg-slate-100/80 px-4 py-2.5 rounded-xl">
                    <UserIcon size={15} className="text-slate-500" />
                    <span className="text-sm font-medium">{user.name}</span>
                  </div>
                  <button
                    onClick={() => { setMobileMenuOpen(false); onLogout(); }}
                    className="w-full px-4 py-2.5 text-rose-600 hover:bg-rose-50 rounded-xl text-left font-semibold flex items-center gap-2"
                  >
                    <LogOut size={16} />
                    Logout
                  </button>
                </div>
              ) : (
                <button
                  onClick={() => { setMobileMenuOpen(false); onOpenAuth(); }}
                  className="btn-primary w-full py-2.5 text-sm"
                >
                  <LogIn size={16} />
                  Get Started
                </button>
              )}
            </div>
          </div>
        )}

      </div>
    </nav>
  );
}
