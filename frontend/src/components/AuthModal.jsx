import React, { useState } from 'react';
import { X, Mail, Lock, User as UserIcon, ShieldAlert, CheckCircle2 } from 'lucide-react';

export default function AuthModal({ isOpen, onClose, onAuthSuccess }) {
  if (!isOpen) return null;

  const [isLogin, setIsLogin] = useState(true);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isAdmin, setIsAdmin] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setLoading(true);

    const endpoint = isLogin ? '/api/auth/login' : '/api/auth/register';
    const payload = isLogin 
      ? { email, password } 
      : { name, email, password, role: isAdmin ? 'admin' : 'user' };

    try {
      const response = await fetch(`http://localhost:5000${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Something went wrong');
      }

      if (isLogin) {
        setSuccess('Logged in successfully!');
        setTimeout(() => {
          onAuthSuccess(data.user, data.token);
          onClose();
        }, 1000);
      } else {
        setSuccess('Account created! Switching to Login...');
        setTimeout(() => {
          setIsLogin(true);
          setPassword('');
          setSuccess('');
          setLoading(false);
        }, 1500);
      }
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm p-4">
      <div 
        className="glass-panel w-full max-w-md p-8 border-white/80 shadow-premium relative animate-in fade-in zoom-in duration-300"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Close Button */}
        <button 
          onClick={onClose}
          className="absolute top-6 right-6 p-1 rounded-full text-slate-400 hover:bg-slate-100 hover:text-slate-700 transition-all duration-300"
        >
          <X size={20} />
        </button>

        {/* Header Tabs */}
        <div className="flex border-b border-slate-200/50 mb-6">
          <button
            onClick={() => { setIsLogin(true); setError(''); }}
            className={`w-1/2 pb-3 font-display font-semibold text-lg transition-all duration-300 ${
              isLogin 
                ? 'text-brand-600 border-b-2 border-brand-600' 
                : 'text-slate-400 hover:text-slate-600 border-b-2 border-transparent'
            }`}
          >
            Sign In
          </button>
          <button
            onClick={() => { setIsLogin(false); setError(''); }}
            className={`w-1/2 pb-3 font-display font-semibold text-lg transition-all duration-300 ${
              !isLogin 
                ? 'text-brand-600 border-b-2 border-brand-600' 
                : 'text-slate-400 hover:text-slate-600 border-b-2 border-transparent'
            }`}
          >
            Create Account
          </button>
        </div>

        {/* Message Alerts */}
        {error && (
          <div className="mb-4 flex items-center gap-2 p-3.5 bg-rose-50 border border-rose-200 text-rose-700 text-sm font-medium rounded-xl">
            <ShieldAlert size={16} className="shrink-0" />
            <p>{error}</p>
          </div>
        )}
        {success && (
          <div className="mb-4 flex items-center gap-2 p-3.5 bg-emerald-50 border border-emerald-200 text-emerald-700 text-sm font-medium rounded-xl">
            <CheckCircle2 size={16} className="shrink-0" />
            <p>{success}</p>
          </div>
        )}

        {/* Main form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          {!isLogin && (
            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Full Name</label>
              <div className="relative">
                <span className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"><UserIcon size={18} /></span>
                <input
                  type="text"
                  required
                  placeholder="John Doe"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="glass-input pl-11"
                />
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Email Address</label>
            <div className="relative">
              <span className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"><Mail size={18} /></span>
              <input
                type="email"
                required
                placeholder="you@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="glass-input pl-11"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Password</label>
            <div className="relative">
              <span className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"><Lock size={18} /></span>
              <input
                type="password"
                required
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="glass-input pl-11"
              />
            </div>
          </div>

          {!isLogin && (
            <div className="flex items-center gap-2 py-2">
              <input
                type="checkbox"
                id="admin-check"
                checked={isAdmin}
                onChange={(e) => setIsAdmin(e.target.checked)}
                className="w-4 h-4 rounded text-brand-600 focus:ring-brand-500/20"
              />
              <label htmlFor="admin-check" className="text-sm font-semibold text-slate-600 select-none">
                Register as Admin (For Admin Panel demonstration)
              </label>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="btn-primary w-full py-3.5 text-sm font-semibold mt-4"
          >
            {loading ? 'Processing...' : isLogin ? 'Sign In to SkillBridge' : 'Register Account'}
          </button>
        </form>
      </div>
    </div>
  );
}
