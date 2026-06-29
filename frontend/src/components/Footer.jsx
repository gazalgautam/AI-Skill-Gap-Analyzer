import React from 'react';
import { Link } from 'react-router-dom';
import { Sparkles, Code2, Link2, Mail, Shield, FileText } from 'lucide-react';

export default function Footer() {
  return (
    <footer className="relative mt-24 border-t border-slate-200/60 bg-white/40 backdrop-blur-sm">
      <div className="max-w-6xl mx-auto px-6 py-12 md:py-16">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-10 md:gap-6">
          
          {/* Logo & Brand description */}
          <div className="md:col-span-2 space-y-4">
            <Link to="/" className="flex items-center gap-2">
              <div className="p-1.5 bg-gradient-to-tr from-brand-600 to-violet-500 rounded-lg text-white">
                <Sparkles size={16} />
              </div>
              <span className="font-display font-bold text-lg text-slate-800 tracking-tight">
                SkillBridge<span className="text-brand-600">.AI</span>
              </span>
            </Link>
            <p className="text-sm text-slate-500 max-w-sm leading-relaxed">
              SkillBridge AI is a premium, state-of-the-art career analysis, resume scoring, and customized visual roadmap compiler enabling students to bridge gaps and match top tech expectations.
            </p>
          </div>

          {/* Quick Nav Links */}
          <div className="space-y-4">
            <h4 className="text-sm font-semibold text-slate-800 uppercase tracking-wider">Navigation</h4>
            <ul className="space-y-2 text-sm text-slate-500 font-medium">
              <li>
                <Link to="/" className="hover:text-brand-600 transition-colors duration-200">Home Landing</Link>
              </li>
              <li>
                <Link to="/features" className="hover:text-brand-600 transition-colors duration-200">Features Dashboard</Link>
              </li>
              <li>
                <a href="#demo" className="hover:text-brand-600 transition-colors duration-200">Live Scanning Demo</a>
              </li>
            </ul>
          </div>

          {/* Contact and Social Connections */}
          <div className="space-y-4">
            <h4 className="text-sm font-semibold text-slate-800 uppercase tracking-wider">Connect</h4>
            <ul className="space-y-2 text-sm text-slate-500">
              <li className="flex items-center gap-2">
                <Mail size={16} className="text-slate-400" />
                <a href="mailto:support@skillbridge.ai" className="hover:text-brand-600 transition-colors duration-200">support@skillbridge.ai</a>
              </li>
              <li className="flex items-center gap-2 pt-2">
                <a href="#" className="p-2 bg-slate-100 hover:bg-brand-50 hover:text-brand-600 rounded-full transition-all duration-300">
                  <Code2 size={16} />
                </a>
                <a href="#" className="p-2 bg-slate-100 hover:bg-brand-50 hover:text-brand-600 rounded-full transition-all duration-300">
                  <Link2 size={16} />
                </a>
              </li>
            </ul>
          </div>

        </div>

        {/* Divider & Subfoot */}
        <div className="border-t border-slate-200/50 mt-12 pt-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500 font-medium">
          <p>© {new Date().getFullYear()} SkillBridge AI. Built for Academic Project Viva & Production Success.</p>
          <div className="flex items-center gap-6">
            <a href="#privacy" className="flex items-center gap-1 hover:text-brand-600 transition-colors">
              <Shield size={12} />
              Privacy Policy
            </a>
            <a href="#terms" className="flex items-center gap-1 hover:text-brand-600 transition-colors">
              <FileText size={12} />
              Terms & Conditions
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
}
