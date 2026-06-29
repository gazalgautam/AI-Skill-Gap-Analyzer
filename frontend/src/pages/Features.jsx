import React, { useState, useEffect, useCallback } from 'react';
import { 
  LayoutDashboard, FileText, CheckSquare, SpellCheck, Map, Briefcase, 
  BookOpen, MessageSquare, ShieldCheck, UserCheck, Download, Sparkles,
  Plus, Trash2, ArrowRight, Brain, AlertCircle, RefreshCw, BarChart3, Database,
  Eye, Search, X, CheckCircle, Loader, AlertTriangle, Zap
} from 'lucide-react';
import { Radar } from 'react-chartjs-2';
import { 
  Chart as ChartJS, 
  RadialLinearScale, 
  PointElement, 
  LineElement, 
  Filler, 
  Tooltip, 
  Legend 
} from 'chart.js';
import ResumeBuilder from '../components/ResumeBuilder';
import { ErrorBoundary } from '../components/ErrorBoundary';


// Register ChartJS elements for radar render
ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend);

export default function Features({ user, activeAnalysis, setActiveAnalysis, onOpenAuth }) {
  const [activeTab, setActiveTab] = useState('overview');

  // No more mock data — user must upload a resume to see real analytics
  const data = activeAnalysis;
  const hasAnalysis = !!activeAnalysis;

  // Resume Builder state moved to ResumeBuilder component

  // ─── Toast Notification System ───────────────────────────────────────────
  const [toast, setToast] = useState(null); // { type: 'success'|'error'|'loading', message }
  const showToast = useCallback((type, message, duration = 3500) => {
    setToast({ type, message });
    if (type !== 'loading') {
      setTimeout(() => setToast(null), duration);
    }
  }, []);
  const hideToast = useCallback(() => setToast(null), []);

  // ─── Export Loading State ─────────────────────────────────────────────────
  const [isExporting, setIsExporting] = useState(false);

  // ─── Resume Builder Export ────────────────────────────────────────────────

  // ─── Dashboard Report Download ────────────────────────────────────────────
  const downloadReport = async (format = 'pdf') => {
    const resumeId = data?.resume_id;
    if (!resumeId) {
      showToast('error', 'Upload a resume first to download the report.');
      return;
    }
    if (isExporting) return;
    setIsExporting(true);
    showToast('loading', `Generating ${format.toUpperCase()} report…`);
    try {
      const response = await fetch(
        `http://localhost:5000/api/export-report?resume_id=${resumeId}&format=${format}`
      );
      if (!response.ok) {
        const errData = await response.json().catch(() => ({}));
        throw new Error(errData.error || `Server returned ${response.status}`);
      }
      const blob = await response.blob();
      if (blob.size === 0) throw new Error('Generated file is empty');
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      const role = (data?.matching_analytics?.role || 'report').replace(/\s+/g, '_').toLowerCase();
      a.download = `SkillBridge_Report_${role}.${format}`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      showToast('success', `✓ Report downloaded as ${format.toUpperCase()}!`);
    } catch (err) {
      console.error('Report download error:', err);
      showToast('error', `Report failed: ${err.message}`);
    } finally {
      setIsExporting(false);
    }
  };

  // ─── Sample Resume Download ───────────────────────────────────────────────
  const triggerSampleDownload = async (role, format) => {
    if (isExporting) return;
    setIsExporting(true);
    showToast('loading', `Generating sample resume for ${role}…`);
    try {
      const response = await fetch(
        `http://localhost:5000/api/export-sample?role=${encodeURIComponent(role)}&format=${format}`
      );
      if (!response.ok) {
        const errData = await response.json().catch(() => ({}));
        throw new Error(errData.error || `Server returned ${response.status}`);
      }
      const blob = await response.blob();
      if (blob.size === 0) throw new Error('Generated file is empty');
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${role.replace(/\s+/g, '_')}_Sample_Resume.${format}`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      showToast('success', `✓ Sample resume downloaded!`);
    } catch (err) {
      console.error('Sample download error:', err);
      showToast('error', `Download failed: ${err.message}`);
    } finally {
      setIsExporting(false);
    }
  };

  // ─── Resume Builder AI hints state ───────────────────────────────────────


  // ----------------- 2. GRAMMAR ASSISTANT STATE -----------------
  const [grammarText, setGrammarText] = useState("");

  useEffect(() => {
    if (data?.parsed_sections?.experience) {
      setGrammarText(data.parsed_sections.experience);
    } else if (data?.resume_text) {
      setGrammarText(data.resume_text.substring(0, 1000));
    }
  }, [data]);
  const [grammarCorrections, setGrammarCorrections] = useState([]);
  const [grammarScores, setGrammarScores] = useState({
    grammar: 60,
    ats: 55,
    tone: 60,
    readability: 70,
    impression: 61
  });
  const [scanningGrammar, setScanningGrammar] = useState(false);
  const [selectedCorrection, setSelectedCorrection] = useState(null);

  // Trigger real-time grammar scanning from our backend NLP parser!
  const runGrammarScan = async (inputText = grammarText) => {
    setScanningGrammar(true);
    setSelectedCorrection(null);
    try {
      const response = await fetch('http://localhost:5000/api/grammar-check', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: inputText })
      });
      if (response.ok) {
        const result = await response.json();
        setGrammarCorrections(result.corrections || []);
        setGrammarScores(result.scores || {
          grammar: 100,
          ats: 100,
          tone: 100,
          readability: 100,
          impression: 100
        });
      }
    } catch (err) {
      console.error("Error connecting to grammar checker backend:", err);
    } finally {
      setTimeout(() => setScanningGrammar(false), 900); // 900ms smooth scanning delay
    }
  };

  // Run automatically on mount once
  useEffect(() => {
    runGrammarScan(grammarText);
  }, []);

  // Click handler to apply a specific correction in-place
  const applyGrammarFix = (correctionItem, replacement = null) => {
    const chosenAlternative = replacement || correctionItem.suggested;
    const regex = new RegExp(correctionItem.original, "i");
    const newText = grammarText.replace(regex, chosenAlternative);
    
    setGrammarText(newText);
    

    // Filter out the resolved correction
    setGrammarCorrections(prev => prev.filter(c => c.original !== correctionItem.original));
    
    // Dynamically update scores
    setGrammarScores(prev => {
      const isRed = correctionItem.color === "red";
      const isYellow = correctionItem.color === "yellow";
      const isBlue = correctionItem.color === "blue";
      
      const newGrammar = isRed ? Math.min(100, prev.grammar + 15) : prev.grammar;
      const newAts = isYellow ? Math.min(100, prev.ats + 12) : (isBlue ? Math.min(100, prev.ats + 5) : prev.ats);
      const newTone = isBlue ? Math.min(100, prev.tone + 15) : prev.tone;
      const newRead = isRed ? Math.min(100, prev.readability + 8) : (isYellow ? Math.min(100, prev.readability + 4) : prev.readability);
      
      return {
        grammar: newGrammar,
        ats: newAts,
        tone: newTone,
        readability: newRead,
        impression: Math.floor((newGrammar + newAts + newTone + newRead) / 4)
      };
    });

    if (selectedCorrection && selectedCorrection.original === correctionItem.original) {
      setSelectedCorrection(null);
    }
  };

  // Ignore suggestion card
  const ignoreGrammarSuggestion = (originalWord) => {
    setGrammarCorrections(prev => prev.filter(c => c.original !== originalWord));
    if (selectedCorrection && selectedCorrection.original === originalWord) {
      setSelectedCorrection(null);
    }
  };

  // Bulk apply all corrections instantly!
  const applyAllGrammarFixes = () => {
    let newText = grammarText;
    grammarCorrections.forEach(item => {
      const regex = new RegExp(item.original, "i");
      newText = newText.replace(regex, item.suggested);
    });

    setGrammarText(newText);
    
    
    setGrammarCorrections([]);
    setGrammarScores({
      grammar: 100,
      ats: 100,
      tone: 100,
      readability: 100,
      impression: 100
    });
    setSelectedCorrection(null);
  };

  // Full high-fidelity rewrite block replacement!
  const handleFullRewrite = () => {
    const eliteRewrite = "Spearheaded enterprise webapp development, architecting high-availability PostgreSQL database models. Collaborated with cross-functional engineering teams to build and deploy modern React/Next.js frameworks, implementing containerized test suites and automated deployment workflows.";
    setGrammarText(eliteRewrite);
    
    setGrammarCorrections([]);
    setGrammarScores({
      grammar: 100,
      ats: 98,
      tone: 100,
      readability: 95,
      impression: 98
    });
    setSelectedCorrection(null);
  };

  // Parse grammarText and split by active grammar corrections, rendering them as underlined clickable spans
  const renderHighlightedText = () => {
    if (!grammarCorrections || grammarCorrections.length === 0) {
      return <span>{grammarText}</span>;
    }
    
    let elements = [];
    let currentIndex = 0;
    
    // Sort corrections strictly by starting index to avoid overlap logic errors
    const sorted = [...grammarCorrections].sort((a, b) => a.start - b.start);
    
    for (let i = 0; i < sorted.length; i++) {
      const item = sorted[i];
      const startIdx = grammarText.toLowerCase().indexOf(item.original.toLowerCase(), currentIndex);
      
      // If match is not found or occurs before our current cursor index, skip it
      if (startIdx === -1 || startIdx < currentIndex) continue;
      
      // Push any clean text before the matched error
      if (startIdx > currentIndex) {
        elements.push(
          <span key={`text-${currentIndex}-${startIdx}`} className="text-slate-700">
            {grammarText.substring(currentIndex, startIdx)}
          </span>
        );
      }
      
      // Choose colored underline class based on category
      let underlineClass = "border-b-2 border-dashed border-red-500 hover:bg-red-50/50";
      if (item.color === "yellow") underlineClass = "border-b-2 border-dashed border-amber-500 hover:bg-amber-50/50";
      if (item.color === "blue") underlineClass = "border-b-2 border-dashed border-indigo-500 hover:bg-indigo-50/50";
      
      const currentMatch = grammarText.substring(startIdx, startIdx + item.original.length);
      elements.push(
        <span
          key={`highlight-${startIdx}-${item.original}`}
          onClick={() => setSelectedCorrection(item)}
          className={`${underlineClass} font-semibold cursor-pointer pb-0.5 px-0.5 rounded transition-all duration-200 bg-white/10`}
          title={`Click to resolve: ${item.original}`}
        >
          {currentMatch}
        </span>
      );
      
      currentIndex = startIdx + item.original.length;
    }
    
    // Append any trailing text after the final matched error
    if (currentIndex < grammarText.length) {
      elements.push(
        <span key={`text-end-${currentIndex}`} className="text-slate-700">
          {grammarText.substring(currentIndex)}
        </span>
      );
    }
    
    return elements;
  };

  // ----------------- LINKEDIN REVIEW STATE -----------------
  const [linkedinTab, setLinkedinTab] = useState('paste'); // 'paste' or 'upload'
  const [linkedinInput, setLinkedinInput] = useState('');
  const [linkedinUploading, setLinkedinUploading] = useState(false);
  const [linkedinAnalysis, setLinkedinAnalysis] = useState(data?.linkedin_results || {profile_strength:0, headline_quality:"", recruiter_friendliness:0, keyword_search_indexing:0, about_suggestions:"", completeness_checklist:[], skills_optimization:[]});
  const [showLinkedinResults, setShowLinkedinResults] = useState(false);

  // Fix F3: Call real backend API instead of using setTimeout with fake data
  const runLinkedinReview = async (e) => {
    if (e) e.preventDefault();
    setLinkedinUploading(true);
    try {
      const textToAnalyze = linkedinInput.trim() || (data?.extracted_skills?.join(', ') || '');
      const response = await fetch('http://localhost:5000/api/linkedin-review', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: textToAnalyze })
      });
      if (response.ok) {
        const result = await response.json();
        setLinkedinAnalysis(result);
        setShowLinkedinResults(true);
      } else {
        const errData = await response.json().catch(() => ({}));
        alert(errData.error || 'LinkedIn analysis failed.');
      }
    } catch (err) {
      console.error('LinkedIn review error:', err);
      alert('Could not connect to backend. Please ensure the server is running.');
    } finally {
      setLinkedinUploading(false);
    }
  };

  // ----------------- ADVANCED AI AUDIT STATE -----------------
  const [advancedJobDesc, setAdvancedJobDesc] = useState('');
  const [isAuditing, setIsAuditing] = useState(false);
  const [advancedAuditResult, setAdvancedAuditResult] = useState(null);

  const runAdvancedAudit = async () => {
    if (!data?.resume_id) {
      alert("No active resume found. Please upload a resume on the Home page first.");
      return;
    }
    setIsAuditing(true);
    showToast('loading', 'Running Deep AI Reasoning Engine...', 4000);
    try {
      const response = await fetch('http://localhost:5000/api/advanced-audit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          resume_id: data.resume_id,
          job_description: advancedJobDesc
        })
      });
      const result = await response.json();
      if (response.ok) {
        setAdvancedAuditResult(result);
        showToast('success', 'Advanced Audit Completed!');
      } else {
        alert(result.error || 'Audit failed.');
      }
    } catch (err) {
      console.error(err);
      alert('Failed to connect to backend.');
    } finally {
      setIsAuditing(false);
    }
  };

  const downloadAdvancedReport = async () => {
    if (!data?.resume_id) return;
    showToast('loading', 'Generating Advanced PDF Report...');
    try {
      const res = await fetch(`http://localhost:5000/api/export-advanced-report?resume_id=${data.resume_id}`);
      if (res.ok) {
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `advanced_ai_audit_${data.resume_id}.pdf`;
        a.click();
        showToast('success', 'Report Downloaded Successfully!');
      } else {
        const d = await res.json();
        alert(d.error || 'Failed to generate report.');
      }
    } catch(err) {
      alert('Error downloading report.');
    }
  };

  // ----------------- 3. CHATBOT STATE -----------------
  const [chatMessages, setChatMessages] = useState([
    { sender: 'bot', text: "Hello! I am your SkillBridge AI Career Assistant. Ask me anything about required skills, resumes, or interview prep!" }
  ]);
  const [chatInput, setChatInput] = useState('');

  const sendChatMessage = async (e) => {
    e.preventDefault();
    if (!chatInput.trim()) return;

    const userMsg = { sender: 'user', text: chatInput };
    setChatMessages(prev => [...prev, userMsg]);
    const inputToSubmit = chatInput;
    setChatInput('');

    try {
      const response = await fetch('http://localhost:5000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: inputToSubmit })
      });
      const resData = await response.json();
      setChatMessages(prev => [...prev, { sender: 'bot', text: resData.reply }]);
    } catch (err) {
      setChatMessages(prev => [...prev, { sender: 'bot', text: "I'm connected to the local SkillBridge dictionary. Try asking about 'Python skills', 'Frontend', or 'ATS optimization'!" }]);
    }
  };

  // ----------------- 4. ADMIN METRICS STATE -----------------
  const [adminSubTab, setAdminSubTab] = useState('dashboard'); // 'dashboard', 'users', 'resumes'
  const [adminMetrics, setAdminMetrics] = useState({
    total_users: 0,
    total_resumes: 0,
    total_scans: 0,
    average_ats_score: 0,
    average_match_ratio: 0
  });

  const [adminUsers, setAdminUsers] = useState([]);
  const [adminResumes, setAdminResumes] = useState([]);
  const [isLoadingAdmin, setIsLoadingAdmin] = useState(false);

  useEffect(() => {
    if (activeTab === 'admin') {
      const fetchAdminData = async () => {
        setIsLoadingAdmin(true);
        try {
          const res = await fetch('http://localhost:5000/api/admin/metrics');
          if (res.ok) {
            const data = await res.json();
            setAdminMetrics(data.metrics);
            setAdminUsers(data.users);
            setAdminResumes(data.resumes);
          }
        } catch (err) {
          console.error("Failed to load admin metrics", err);
        } finally {
          setIsLoadingAdmin(false);
        }
      };
      fetchAdminData();
    }
  }, [activeTab]);

  const toggleUserStatus = (id) => {
    setAdminUsers(prev => prev.map(u => u.id === id ? { ...u, status: u.status === 'Active' ? 'Suspended' : 'Active' } : u));
  };

  const deleteResume = (id) => {
    setAdminResumes(prev => prev.filter(r => r.id !== id));
    alert("Scanned resume log purged from reports record!");
  };

  const [skillsTaxonomy, setSkillsTaxonomy] = useState([
    { name: "React", category: "Frameworks" },
    { name: "Python", category: "Languages" },
    { name: "MySQL", category: "Databases" },
    { name: "Git", category: "Tools" }
  ]);

  const [newSkillName, setNewSkillName] = useState('');
  const [newSkillCat, setNewSkillCat] = useState('Languages');

  const addSkillToTaxonomy = (e) => {
    e.preventDefault();
    if (!newSkillName.trim()) return;
    setSkillsTaxonomy(prev => [...prev, { name: newSkillName, category: newSkillCat }]);
    setNewSkillName('');
    alert("Custom skill added to database taxonomy!");
  };

  const deleteSkillFromTaxonomy = (name) => {
    setSkillsTaxonomy(prev => prev.filter(s => s.name !== name));
    alert("Skill removed from active database catalog!");
  };

  // ----------------- CHARTS INTEGRATION (Fix F4 — dynamic from real data) -----------------
  const rd = data?.radar_data || {};
  const radarChartData = {
    labels: ['Languages', 'Frameworks', 'Databases', 'Tools', 'Soft Skills'],
    datasets: [
      {
        label: 'Your Resume Stacks',
        data: [
          rd.languages ?? 50,
          rd.frameworks ?? 50,
          rd.databases ?? 30,
          rd.tools ?? 50,
          rd.soft_skills ?? 40
        ],
        backgroundColor: 'rgba(99, 102, 241, 0.2)',
        borderColor: 'rgba(99, 102, 241, 0.8)',
        borderWidth: 2,
        pointBackgroundColor: 'rgba(99, 102, 241, 1)',
      },
      {
        label: 'Industry Requirements',
        data: [90, 85, 70, 75, 80],
        backgroundColor: 'rgba(16, 185, 129, 0.1)',
        borderColor: 'rgba(16, 185, 129, 0.6)',
        borderWidth: 1.5,
        pointBackgroundColor: 'rgba(16, 185, 129, 1)',
      }
    ],
  };

  const radarChartOptions = {
    scales: {
      r: {
        angleLines: { display: true, color: 'rgba(226, 232, 240, 0.5)' },
        grid: { color: 'rgba(226, 232, 240, 0.5)' },
        pointLabels: { font: { size: 11, weight: '600' }, color: '#475569' },
        suggestedMin: 0,
        suggestedMax: 100
      }
    },
    plugins: {
      legend: { display: true, position: 'bottom', labels: { boxWidth: 12, font: { size: 11 } } }
    }
  };

  // Document download triggers (Uses proper downloadReport helper now)
  const triggerDownload = (format) => {
    downloadReport(format);
  };

  return (
    <div className="max-w-6xl mx-auto px-6 py-8 relative z-10">
      
      {/* ─── TOAST NOTIFICATION UI ───────────────────────────────────────────── */}
      {toast && (
        <div className="fixed top-24 left-1/2 -translate-x-1/2 z-50 animate-in slide-in-from-top-4 fade-in duration-300">
          <div className={`
            glass-panel px-6 py-3 rounded-full flex items-center gap-3 shadow-premium border
            ${toast.type === 'loading' ? 'border-brand-300/50 bg-white/90' : ''}
            ${toast.type === 'success' ? 'border-emerald-400/50 bg-emerald-50/90 text-emerald-700' : ''}
            ${toast.type === 'error' ? 'border-red-400/50 bg-red-50/90 text-red-700' : ''}
          `}>
            {toast.type === 'loading' && <Loader size={16} className="animate-spin text-brand-500" />}
            {toast.type === 'success' && <CheckCircle size={16} className="text-emerald-500" />}
            {toast.type === 'error' && <AlertTriangle size={16} className="text-red-500" />}
            <span className={`text-sm font-semibold ${toast.type === 'loading' ? 'text-slate-700' : ''}`}>
              {toast.message}
            </span>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
        
        {/* SIDEBAR NAVIGATION FRAME */}
        <div className="lg:col-span-1 space-y-4">
          <div className="glass-panel p-6 border-white/60 shadow-premium space-y-6">
            <div>
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Analysis Target</span>
              <h2 className="font-display font-bold text-xl text-slate-800 mt-1">{data?.matching_analytics?.role || 'No Analysis'}</h2>
              <div className="inline-flex items-center gap-1.5 px-3 py-1 bg-brand-50 border border-brand-100 rounded-full text-xs font-medium text-brand-600 mt-2">
                <Brain size={12} />
                <span>Explainable AI Scanned</span>
              </div>
            </div>

            <hr className="border-slate-200/50" />

            <div className="space-y-1.5 font-medium text-slate-600">
              {[
                { id: 'overview', label: 'Dashboard Overview', icon: <LayoutDashboard size={18} /> },
                { id: 'builder', label: 'AI Resume Builder', icon: <FileText size={18} /> },
                { id: 'ats', label: 'ATS Score Checker', icon: <CheckSquare size={18} /> },
                { id: 'grammar', label: 'Grammar Assistant', icon: <SpellCheck size={18} /> },
                { id: 'roadmap', label: 'Milestone Roadmap', icon: <Map size={18} /> },
                { id: 'linkedin', label: 'LinkedIn Review', icon: <Briefcase size={18} /> },
                { id: 'samples', label: 'Reports & History', icon: <BookOpen size={18} /> },
                { id: 'chatbot', label: 'Career AI Bot', icon: <MessageSquare size={18} /> },
                { id: 'admin', label: 'Admin Control Panel', icon: <ShieldCheck size={18} /> },
                { id: 'advanced-audit', label: 'Advanced AI Audit', icon: <Zap size={18} className="text-amber-500" /> }
              ].map(tab => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-full px-4 py-3 rounded-xl flex items-center gap-3 transition-all duration-200 text-left ${
                    activeTab === tab.id 
                      ? 'text-brand-600 bg-brand-50/50 font-semibold' 
                      : 'hover:text-slate-900 hover:bg-slate-100/40'
                  }`}
                >
                  {tab.icon}
                  <span className="text-sm">{tab.label}</span>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* ACTIVE WORKSPACE REGION */}
        <div className="lg:col-span-3">
          <div className="glass-panel p-8 border-white/60 shadow-premium min-h-[500px]">
            
            {/* 1. OVERVIEW & ANALYTICS DASHBOARD */}
            {activeTab === 'overview' && !hasAnalysis && (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-300 flex flex-col items-center justify-center min-h-[400px] text-center">
                <div className="w-20 h-20 rounded-full bg-brand-50 border-2 border-brand-100 flex items-center justify-center text-brand-500 shadow-sm">
                  <BarChart3 size={36} />
                </div>
                <div>
                  <h2 className="font-display font-extrabold text-2xl text-slate-800">No Resume Analyzed Yet</h2>
                  <p className="text-slate-500 text-sm mt-2 max-w-md">Upload a resume on the Home page to see your real skill match scores, ATS compatibility, and career roadmap here.</p>
                </div>
                <a href="/" className="btn-primary py-3 px-8 text-sm font-semibold">← Go to Home & Upload Resume</a>
              </div>
            )}
            {activeTab === 'overview' && hasAnalysis && (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-300">
                <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                  <div>
                    <h2 className="font-display font-extrabold text-2xl text-slate-800">Scanned Profile Analytics</h2>
                    <p className="text-slate-500 text-sm mt-1">Live metrics comparing your active resume drafts against industry expectations.</p>
                  </div>
                  
                  {/* Download reports */}
                  <div className="flex items-center gap-2">
                    <button 
                      onClick={() => triggerDownload('pdf')}
                      className="btn-secondary py-2 px-4 text-xs font-semibold"
                    >
                      <Download size={13} />
                      Export PDF
                    </button>
                    <button 
                      onClick={() => triggerDownload('docx')}
                      className="btn-secondary py-2 px-4 text-xs font-semibold"
                    >
                      <Download size={13} />
                      Export DOCX
                    </button>
                  </div>
                </div>

                {/* Score Meters Grid */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  
                  {/* Skill Match Ratio */}
                  <div className="glass-card flex flex-col justify-between">
                    <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Skill Match Ratio</span>
                    <div className="flex items-baseline gap-1 my-4">
                      <span className="text-4xl font-extrabold text-slate-800">{data.matching_analytics.match_percentage}%</span>
                    </div>
                    <div className="w-full bg-slate-100 rounded-full h-1.5">
                      <div className="bg-brand-600 h-1.5 rounded-full" style={{ width: `${data.matching_analytics.match_percentage}%` }}></div>
                    </div>
                  </div>

                  {/* ATS Compatibility */}
                  <div className="glass-card flex flex-col justify-between">
                    <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">ATS Score Checker</span>
                    <div className="flex items-baseline gap-1 my-4">
                      <span className="text-4xl font-extrabold text-emerald-600">{(data?.ats_results?.ats_score || 0)}/100</span>
                    </div>
                    <div className="w-full bg-slate-100 rounded-full h-1.5">
                      <div className="bg-emerald-500 h-1.5 rounded-full" style={{ width: `${(data?.ats_results?.ats_score || 0)}%` }}></div>
                    </div>
                  </div>

                  {/* Recruiter Friendliness */}
                  <div className="glass-card flex flex-col justify-between">
                    <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Recruiter Readiness</span>
                    <div className="flex items-baseline gap-1 my-4">
                      <span className="text-4xl font-extrabold text-violet-600">{data.matching_analytics.recruiter_readiness_score}/100</span>
                    </div>
                    <div className="w-full bg-slate-100 rounded-full h-1.5">
                      <div className="bg-violet-500 h-1.5 rounded-full" style={{ width: `${data.matching_analytics.recruiter_readiness_score}%` }}></div>
                    </div>
                  </div>

                </div>

                {/* Radar Chart & Skill Tags */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-center pt-4">
                  <div>
                    <h3 className="font-semibold text-slate-700 mb-6">Competency Radar Comparison</h3>
                    <div className="max-w-[320px] mx-auto">
                      <Radar data={radarChartData} options={radarChartOptions} />
                    </div>
                  </div>

                  <div className="space-y-6">
                    <div>
                      <h3 className="font-semibold text-slate-700 mb-3">Matched Stack Checklist ({data.matching_analytics.matched_skills.length})</h3>
                      <div className="flex flex-wrap gap-2">
                        {data.matching_analytics.matched_skills.map(s => (
                          <span key={s} className="px-3 py-1 bg-emerald-50 border border-emerald-100 rounded-full text-xs font-medium text-emerald-700 flex items-center gap-1">
                            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
                            {s}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div>
                      <h3 className="font-semibold text-slate-700 mb-3">Identified Skill Gaps ({data.matching_analytics.missing_skills.length})</h3>
                      <div className="flex flex-wrap gap-2">
                        {data.matching_analytics.missing_skills.map(s => (
                          <span key={s} className="px-3 py-1 bg-rose-50 border border-rose-100 rounded-full text-xs font-medium text-rose-700 flex items-center gap-1">
                            <span className="w-1.5 h-1.5 rounded-full bg-rose-500"></span>
                            {s}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>

              </div>
            )}

            {/* 2. AI RESUME BUILDER */}
            {activeTab === 'builder' && <ResumeBuilder data={data} user={user} />}

            {/* 3. ATS SCORE CHECKER */}
            {activeTab === 'ats' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-300">
                <div>
                  <h2 className="font-display font-extrabold text-2xl text-slate-800">ATS Optimization Inspector</h2>
                  <p className="text-slate-500 text-sm mt-1">Review standard formatting structure checklist items and critical missing terms.</p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  
                  {/* Detailed score list */}
                  <div className="space-y-6">
                    <div className="flex items-center gap-6 bg-slate-50 p-6 rounded-2xl border border-slate-200/50">
                      <div className="w-24 h-24 rounded-full border-8 border-emerald-500 flex items-center justify-center font-display font-bold text-2xl text-emerald-600 shadow-sm shrink-0">
                        {(data?.ats_results?.ats_score || 0)}%
                      </div>
                      <div>
                        <h4 className="font-semibold text-slate-800">Formatting Grade</h4>
                        <p className="text-xs text-slate-400 mt-1">Evaluates spacing and standard readable section titles.</p>
                      </div>
                    </div>

                    <div className="space-y-3">
                      <h4 className="font-semibold text-slate-700 text-sm">Parser Completeness Checklist</h4>
                      {Object.entries((data?.ats_results?.section_completeness || {})).map(([sec, found]) => (
                        <div key={sec} className="flex items-center justify-between p-3.5 bg-white/40 border border-slate-100 rounded-xl">
                          <span className="text-xs font-semibold text-slate-600">{sec} Section</span>
                          <span className={`text-xs font-bold px-2.5 py-0.5 rounded-full ${
                            found ? 'bg-emerald-50 text-emerald-600' : 'bg-rose-50 text-rose-600'
                          }`}>
                            {found ? 'Detected' : 'Missing'}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Recommendations */}
                  <div className="space-y-6">
                    <div className="p-5 bg-rose-50/50 border border-rose-100 rounded-2xl">
                      <h4 className="text-xs font-bold text-rose-700 flex items-center gap-1.5 mb-3.5">
                        <AlertCircle size={14} />
                        Identified Action Items
                      </h4>
                      <ul className="space-y-3 text-xs text-slate-600 font-medium">
                        {(data?.ats_results?.improvement_suggestions || []).map((sig, i) => (
                          <li key={i} className="flex gap-2 items-start bg-white/60 p-3 rounded-lg border border-white/50">
                            <span className="w-1.5 h-1.5 rounded-full bg-rose-500 shrink-0 mt-1.5"></span>
                            <p className="leading-relaxed">{sig}</p>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>

                </div>
              </div>
            )}

            {/* 4. GRAMMAR ASSISTANT */}
            {activeTab === 'grammar' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-300">
                
                {/* Dashboard Action Header */}
                <div className="flex flex-col xl:flex-row xl:items-center justify-between gap-6 pb-4 border-b border-slate-100">
                  <div>
                    <h2 className="font-display font-extrabold text-2xl text-slate-800 flex items-center gap-2">
                      <Sparkles className="text-brand-500 animate-pulse" size={24} />
                      AI Writing & Phrasing Assistant
                    </h2>
                    <p className="text-slate-500 text-sm mt-1">
                      Detect grammar typos, passive vocabulary, and weak technical phrasing. Click colored terms to review professional recommendations.
                    </p>
                  </div>
                  
                  <div className="flex flex-wrap items-center gap-3">
                    <button
                      onClick={() => runGrammarScan(grammarText)}
                      disabled={scanningGrammar}
                      className="btn-primary py-2 px-5 text-xs font-bold flex items-center gap-2 shadow-lg shadow-brand-500/10 hover:shadow-brand-500/20 transition-all duration-200"
                    >
                      <RefreshCw size={14} className={scanningGrammar ? "animate-spin" : ""} />
                      Run AI Proofreader
                    </button>
                    
                    {grammarCorrections.length > 0 && (
                      <button
                        onClick={applyAllGrammarFixes}
                        className="px-4 py-2 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-250 rounded-xl text-xs font-bold flex items-center gap-1.5 transition-all duration-200"
                      >
                        <CheckSquare size={13} />
                        Apply All Fixes ({grammarCorrections.length})
                      </button>
                    )}
                    
                    <button
                      onClick={handleFullRewrite}
                      className="px-4 py-2 bg-gradient-to-r from-violet-50 to-indigo-50 hover:from-violet-100 hover:to-indigo-100 text-indigo-700 border border-indigo-200 rounded-xl text-xs font-bold flex items-center gap-1.5 transition-all duration-200 shadow-sm"
                    >
                      <Sparkles size={13} className="text-indigo-500 animate-bounce" />
                      Rewrite Bullet Professionally
                    </button>
                  </div>
                </div>

                {/* Score Rings & Metrics Summary Dashboard */}
                <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                  {[
                    { label: "Global Rating", score: grammarScores.impression, color: "from-brand-500 to-indigo-500", ringBg: "border-brand-500/25" },
                    { label: "Grammar Index", score: grammarScores.grammar, color: "from-rose-500 to-red-500", ringBg: "border-rose-500/25" },
                    { label: "ATS Phrasing", score: grammarScores.ats, color: "from-amber-500 to-orange-500", ringBg: "border-amber-500/25" },
                    { label: "Style & Tone", score: grammarScores.tone, color: "from-violet-500 to-indigo-500", ringBg: "border-violet-500/25" },
                    { label: "Readability Score", score: grammarScores.readability, color: "from-emerald-500 to-teal-500", ringBg: "border-emerald-500/25" }
                  ].map((item, idx) => (
                    <div key={idx} className="glass-card p-4 flex flex-col items-center justify-center text-center space-y-3 shadow-premium hover:scale-[1.02] transition-transform duration-250">
                      <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">{item.label}</span>
                      <div className="relative w-16 h-16 flex items-center justify-center">
                        {/* Outer Glow ring background */}
                        <div className={`absolute inset-0 rounded-full border-4 ${item.ringBg}`}></div>
                        {/* Center Score */}
                        <span className="font-display font-black text-base text-slate-700">
                          {item.score}%
                        </span>
                      </div>
                      <div className="w-full bg-slate-100 rounded-full h-1 overflow-hidden">
                        <div className={`bg-gradient-to-r ${item.color} h-1 rounded-full`} style={{ width: `${item.score}%` }}></div>
                      </div>
                    </div>
                  ))}
                </div>

                {/* Main Split-Screen Section */}
                <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
                  
                  {/* LEFT SIDE: Original Draft Highlighter & Interactive Area */}
                  <div className="lg:col-span-7 space-y-5">
                    
                    {/* Visual highlighted sheet */}
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
                          Interactive Highlights Sheet
                        </span>
                        <span className="text-[10px] text-slate-400 font-semibold italic">
                          Click highlighted words to review corrections
                        </span>
                      </div>
                      
                      <div className="p-6 bg-white border border-slate-200 shadow-premium rounded-2xl min-h-[220px] font-sans leading-relaxed text-sm relative overflow-hidden group">
                        
                        {/* Glowing holographic AI laser scanning line */}
                        {scanningGrammar && (
                          <div className="absolute inset-0 bg-brand-500/[0.03] backdrop-blur-[1px] flex flex-col items-center justify-center z-10 transition-all duration-300">
                            <div className="absolute top-0 left-0 w-full h-[4px] bg-gradient-to-r from-transparent via-brand-500 to-transparent animate-[bounce_1.4s_infinite] shadow-[0_0_12px_rgba(99,102,241,0.9)]"></div>
                            <div className="bg-white/95 px-4.5 py-3 rounded-2xl shadow-premium border border-brand-100 flex items-center gap-2 text-xs font-bold text-brand-700 animate-pulse">
                              <RefreshCw size={14} className="animate-spin text-brand-500" />
                              NLP Assistant Scanning...
                            </div>
                          </div>
                        )}
                        
                        <div className="prose text-slate-700 whitespace-pre-wrap select-text leading-loose">
                          {renderHighlightedText()}
                        </div>
                      </div>
                    </div>

                    {/* Plain Text Input Editor */}
                    <div className="space-y-2">
                      <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider">
                        Resume Description Textarea (Edit raw text freely)
                      </label>
                      <textarea
                        rows={5}
                        value={grammarText}
                        onChange={(e) => {
                          setGrammarText(e.target.value);
                          
                          // debounced or on-demand scanning
                        }}
                        className="w-full bg-white border border-slate-200 rounded-2xl p-4 text-sm text-slate-700 focus:outline-none focus:ring-2 focus:ring-brand-500/80 focus:border-brand-500/80 duration-200 shadow-sm leading-relaxed"
                        placeholder="Type or paste your resume bullets here to scan grammar errors..."
                      />
                    </div>
                  </div>

                  {/* RIGHT SIDE: Side-by-Side Suggestion Review Panel */}
                  <div className="lg:col-span-5 space-y-6">
                    <h3 className="font-display font-bold text-lg text-slate-800 flex items-center gap-2">
                      <Brain size={20} className="text-brand-500" />
                      AI Writing Insights
                    </h3>

                    {/* Check if an alert is selected */}
                    {selectedCorrection ? (
                      <div className="p-6 bg-white border-2 border-slate-200/80 rounded-3xl shadow-premium animate-in fade-in slide-in-from-right-3 duration-250 space-y-5 relative">
                        {/* Close preview button */}
                        <button
                          onClick={() => setSelectedCorrection(null)}
                          className="absolute top-4 right-4 text-slate-400 hover:text-slate-600 transition-colors p-1 hover:bg-slate-100 rounded-lg"
                        >
                          <X size={15} />
                        </button>
                        
                        {/* Indicator Category Badge */}
                        <div>
                          <span className={`text-[10px] font-bold px-3 py-1 rounded-full border tracking-wide uppercase ${
                            selectedCorrection.color === "red" ? "bg-rose-50 text-red-600 border-red-150" : 
                            (selectedCorrection.color === "yellow" ? "bg-amber-50 text-amber-600 border-amber-150" : "bg-indigo-50 text-indigo-600 border-indigo-150")
                          }`}>
                            {selectedCorrection.type} Correction
                          </span>
                        </div>

                        {/* Side-by-side Comparison layout */}
                        <div className="space-y-3">
                          <div className="p-3.5 bg-slate-50 border border-slate-250/50 rounded-2xl">
                            <span className="block font-bold text-slate-400 uppercase text-[9px] mb-1">Current text</span>
                            <span className="text-slate-700 font-medium line-through decoration-red-400 text-xs">
                              {selectedCorrection.original}
                            </span>
                          </div>
                          
                          <div className="p-3.5 bg-emerald-50 border border-emerald-100 rounded-2xl">
                            <span className="block font-bold text-emerald-600 uppercase text-[9px] mb-1">AI Recommendation</span>
                            <span className="text-emerald-800 font-bold text-xs">
                              {selectedCorrection.suggested}
                            </span>
                          </div>
                        </div>

                        {/* Educational Explanation */}
                        <div className="space-y-2">
                          <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wider">Impact Analysis</h4>
                          <p className="text-xs text-slate-600 leading-relaxed font-medium">
                            {selectedCorrection.explanation}
                          </p>
                        </div>

                        {/* Synonym Chips */}
                        <div className="space-y-2">
                          <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wider">Alternative Professional Synonyms</h4>
                          <div className="flex flex-wrap gap-1.5">
                            {selectedCorrection.alternatives.map((syn, i) => (
                              <button
                                key={i}
                                onClick={() => applyGrammarFix(selectedCorrection, syn)}
                                className="px-2.5 py-1 bg-white border border-slate-200 hover:border-emerald-300 hover:bg-emerald-50/30 rounded-lg text-xs font-semibold text-slate-600 shadow-sm transition-all duration-200"
                              >
                                {syn}
                              </button>
                            ))}
                          </div>
                        </div>

                        {/* Action buttons */}
                        <div className="flex gap-2.5 pt-2">
                          <button
                            onClick={() => applyGrammarFix(selectedCorrection)}
                            className="btn-primary flex-1 py-2 text-xs font-bold shadow-lg shadow-brand-500/10"
                          >
                            Apply Fix
                          </button>
                          <button
                            onClick={() => ignoreGrammarSuggestion(selectedCorrection.original)}
                            className="btn-secondary py-2 px-3 text-xs font-bold"
                          >
                            Ignore
                          </button>
                        </div>

                      </div>
                    ) : (
                      /* If no correction is selected, list all alerts */
                      <div className="space-y-3 max-h-[460px] overflow-y-auto pr-1">
                        {grammarCorrections.length > 0 ? (
                          grammarCorrections.map((item, idx) => (
                            <div
                              key={idx}
                              onClick={() => setSelectedCorrection(item)}
                              className="p-4 bg-white border border-slate-200/80 rounded-2xl shadow-sm hover:border-brand-200 hover:shadow-premium transition-all duration-250 cursor-pointer flex items-center justify-between gap-4 group"
                            >
                              <div className="space-y-1">
                                <div className="flex items-center gap-2">
                                  <span className={`w-2 h-2 rounded-full ${
                                    item.color === "red" ? "bg-red-500 animate-pulse" : 
                                    (item.color === "yellow" ? "bg-amber-500" : "bg-indigo-500")
                                  }`}></span>
                                  <span className="font-display font-bold text-xs text-slate-700 capitalize">
                                    {item.type} Alert
                                  </span>
                                </div>
                                <p className="text-[11px] text-slate-500 font-medium">
                                  Replace "{item.original}" with "{item.suggested}"
                                </p>
                              </div>
                              <span className="text-[10px] font-bold text-brand-500 group-hover:translate-x-1 duration-200">
                                Review →
                              </span>
                            </div>
                          ))
                        ) : (
                          <div className="flex flex-col items-center justify-center py-16 px-6 text-center bg-white border border-slate-200/60 rounded-3xl space-y-4">
                            <span className="w-12 h-12 rounded-full bg-emerald-50 border border-emerald-100 flex items-center justify-center text-emerald-500 shadow-sm animate-bounce">
                              <CheckSquare size={22} />
                            </span>
                            <div>
                              <h4 className="font-bold text-slate-800 text-sm">Resume is High-Impact!</h4>
                              <p className="text-xs text-slate-400 mt-1 max-w-xs leading-relaxed">
                                No typos, weak phrasings, or passive voice patterns detected. Your resume bullets possess maximum recruiter impression.
                              </p>
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                  </div>

                </div>
              </div>
            )}

            {/* 5. CAREER ROADMAP */}
            {activeTab === 'roadmap' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-300">
                <div>
                  <h2 className="font-display font-extrabold text-2xl text-slate-800">Visual Milestone Pathway</h2>
                  <p className="text-slate-500 text-sm mt-1">Connected chronological progress milestones compiled from missing skills.</p>
                </div>

                {/* Animated Timeline */}
                <div className="relative pl-8 border-l border-slate-200/80 space-y-10 py-2 ml-4">
                  {(data?.roadmap_nodes || []).map((node, idx) => (
                    <div key={idx} className="relative">
                      
                      {/* Timeline point */}
                      <span className="absolute -left-[41px] top-1.5 w-6 h-6 rounded-full bg-white border-4 border-brand-500 flex items-center justify-center shadow-sm"></span>

                      <div className="glass-card p-6 border-white/60 space-y-4">
                        <h3 className="font-display font-bold text-lg text-slate-800">{node.title}</h3>
                        <p className="text-xs text-slate-500 leading-relaxed">{node.description}</p>
                        
                        <div className="p-3.5 bg-slate-50 border border-slate-100 rounded-xl text-xs space-y-2">
                          <p><strong className="text-slate-600">Skills to Master:</strong> {node.skills_to_learn}</p>
                          {node.recommended_projects.length > 0 && (
                            <p>
                              <strong className="text-slate-600">Recommended Project:</strong>{' '}
                              <span className="font-semibold text-brand-600">{node.recommended_projects[0].name}</span> - {node.recommended_projects[0].desc}
                            </p>
                          )}
                          {node.recommended_certifications.length > 0 && (
                            <p><strong className="text-slate-600">Target Certification:</strong> {node.recommended_certifications.join(', ')}</p>
                          )}
                        </div>
                      </div>

                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 6. LINKEDIN REVIEW */}
            {activeTab === 'linkedin' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-300">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div>
                    <h2 className="font-display font-extrabold text-2xl text-slate-800">LinkedIn Profile Intelligence Review</h2>
                    <p className="text-slate-500 text-sm mt-1">Audit your online branding profile completeness, keywords index ratio, and search discoverability.</p>
                  </div>
                  {showLinkedinResults && (
                    <button 
                      onClick={() => {
                        setShowLinkedinResults(false);
                        setLinkedinInput('');
                      }}
                      className="btn-secondary py-2 px-4 text-xs font-semibold"
                    >
                      Audit New Profile
                    </button>
                  )}
                </div>

                {!showLinkedinResults ? (
                  <div className="glass-panel p-8 border-white/60 shadow-premium max-w-2xl mx-auto space-y-6">
                    <div className="flex justify-center border-b border-slate-100 pb-4 gap-4">
                      <button
                        onClick={() => setLinkedinTab('paste')}
                        className={`px-4 py-2 text-xs font-bold rounded-xl transition-all duration-200 ${
                          linkedinTab === 'paste' 
                            ? 'bg-brand-500 text-white shadow-sm' 
                            : 'text-slate-500 hover:bg-slate-50'
                        }`}
                      >
                        Paste Profile Text
                      </button>
                      <button
                        onClick={() => setLinkedinTab('upload')}
                        className={`px-4 py-2 text-xs font-bold rounded-xl transition-all duration-200 ${
                          linkedinTab === 'upload' 
                            ? 'bg-brand-500 text-white shadow-sm' 
                            : 'text-slate-500 hover:bg-slate-50'
                        }`}
                      >
                        Upload LinkedIn PDF Export
                      </button>
                    </div>

                    {linkedinTab === 'paste' ? (
                      <div className="space-y-4">
                        <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider">Paste Summary, Headline, or Experience</label>
                        <textarea
                          rows={6}
                          value={linkedinInput}
                          onChange={(e) => setLinkedinInput(e.target.value)}
                          placeholder="Example: Full Stack Intern at ByteCorp. Hardworking programmer building React websites. Passionate about solving problems..."
                          className="w-full bg-slate-50/50 border border-slate-200 rounded-2xl p-4 text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-brand-500 duration-200"
                        />
                      </div>
                    ) : (
                      <div className="border-2 border-dashed border-slate-200 rounded-3xl p-12 text-center hover:border-brand-400 transition-all duration-200 bg-slate-50/30 group cursor-pointer relative">
                        <input 
                          type="file" 
                          accept=".pdf"
                          onChange={(e) => runLinkedinReview()}
                          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                        />
                        <div className="flex flex-col items-center justify-center space-y-3">
                          <span className="w-12 h-12 rounded-2xl bg-white border border-slate-100 flex items-center justify-center text-brand-500 shadow-sm group-hover:scale-105 duration-200">
                            <Download size={22} className="rotate-180 text-brand-500" />
                          </span>
                          <div>
                            <p className="text-xs font-bold text-slate-700">Drag & drop your LinkedIn PDF export</p>
                            <p className="text-[10px] text-slate-400 mt-1">Only PDF profiles exported directly from LinkedIn are supported</p>
                          </div>
                        </div>
                      </div>
                    )}

                    <div className="flex justify-end mt-4">
                      <button
                        onClick={runLinkedinReview}
                        disabled={linkedinUploading || (linkedinTab === 'paste' && !linkedinInput.trim())}
                        className="btn-primary py-2.5 px-6 text-xs font-bold disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                      >
                        {linkedinUploading ? (
                          <>
                            <RefreshCw size={14} className="animate-spin" />
                            Analyzing online profile...
                          </>
                        ) : (
                          <>
                            Analyze Branding
                            <ArrowRight size={14} />
                          </>
                        )}
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 animate-in fade-in slide-in-from-bottom-3 duration-300">
                    
                    {/* Left Column: Metric Scores */}
                    <div className="space-y-6">
                      <div className="glass-card p-6 flex flex-col items-center justify-center text-center space-y-4">
                        <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Global Branding Score</span>
                        <div className="w-28 h-28 rounded-full border-8 border-violet-500/80 flex items-center justify-center font-display font-black text-3xl text-violet-600 shadow-sm">
                          {linkedinAnalysis.profile_strength}%
                        </div>
                        <div>
                          <h4 className="font-semibold text-slate-800 text-sm">Discoverability Status</h4>
                          <p className={`text-xs font-bold mt-1 inline-block px-2.5 py-0.5 rounded-full ${
                            linkedinAnalysis.profile_strength >= 80 ? 'bg-emerald-50 text-emerald-600' : 'bg-amber-50 text-amber-600'
                          }`}>
                            {linkedinAnalysis.headline_quality}
                          </p>
                        </div>
                      </div>

                      <div className="glass-card p-5 space-y-4">
                        <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Search Ranking Heuristics</span>
                        <div className="space-y-3">
                          <div>
                            <div className="flex justify-between text-xs text-slate-600 font-semibold mb-1">
                              <span>Recruiter Friendliness</span>
                              <span>{linkedinAnalysis.recruiter_friendliness}%</span>
                            </div>
                            <div className="w-full bg-slate-100 rounded-full h-1.5">
                              <div className="bg-violet-500 h-1.5 rounded-full" style={{ width: `${linkedinAnalysis.recruiter_friendliness}%` }}></div>
                            </div>
                          </div>
                          <div>
                            <div className="flex justify-between text-xs text-slate-600 font-semibold mb-1">
                              <span>Keyword Search Indexing</span>
                              <span>{linkedinAnalysis.keyword_search_indexing ?? 0}%</span>
                            </div>
                            <div className="w-full bg-slate-100 rounded-full h-1.5">
                              <div className="bg-emerald-500 h-1.5 rounded-full" style={{ width: `${linkedinAnalysis.keyword_search_indexing ?? 0}%` }}></div>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* Middle Column: Tailored Summary & Completeness Check */}
                    <div className="space-y-6 lg:col-span-2">
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        
                        {/* Profile Summary template */}
                        <div className="space-y-4">
                          <h4 className="font-semibold text-slate-700 text-sm flex items-center gap-1.5">
                            <Sparkles size={16} className="text-violet-500" />
                            Branded Summary Template
                          </h4>
                          <div className="p-4 bg-slate-50 border border-slate-200/60 text-slate-600 rounded-2xl text-xs leading-relaxed italic font-medium relative group shadow-sm">
                            "{linkedinAnalysis.about_suggestions}"
                            <div className="absolute right-3 bottom-3 opacity-0 group-hover:opacity-100 duration-200">
                              <span className="text-[9px] font-bold bg-white text-slate-400 border px-2 py-0.5 rounded shadow-sm">SEO Optimized</span>
                            </div>
                          </div>

                          <h4 className="font-semibold text-slate-700 text-sm mt-4">Headline Suggestion</h4>
                          <div className="p-4 bg-violet-50 border border-violet-100 text-violet-900 rounded-2xl text-xs font-semibold leading-relaxed">
                            "{linkedinAnalysis.about_suggestions || 'Run LinkedIn analysis to generate an optimized headline.'}"
                          </div>
                        </div>

                        {/* Completeness metrics */}
                        <div className="space-y-4">
                          <h4 className="font-semibold text-slate-700 text-sm">Completeness Checklist</h4>
                          <div className="space-y-2.5">
                            {(linkedinAnalysis.completeness_checklist || [
                              { label: "Profile Headline", status: "Not Analyzed", color: "bg-slate-50 text-slate-500" },
                              { label: "About Summary Section", status: "Not Analyzed", color: "bg-slate-50 text-slate-500" },
                              { label: "Technical Skills Listing", status: "Not Analyzed", color: "bg-slate-50 text-slate-500" },
                              { label: "Work Experience Description", status: "Not Analyzed", color: "bg-slate-50 text-slate-500" }
                            ]).map((item, i) => (
                              <div key={i} className="flex items-center justify-between p-3 bg-white/40 border border-slate-100 rounded-xl text-xs">
                                <span className="font-medium text-slate-600">{item.label}</span>
                                <span className={`font-bold px-2 py-0.5 rounded-full ${item.color}`}>
                                  {item.status}
                                </span>
                              </div>
                            ))}
                          </div>

                          <h4 className="font-semibold text-slate-700 text-sm mt-4">LinkedIn Search Skill tags</h4>
                          <div className="flex flex-wrap gap-1.5">
                            {linkedinAnalysis.skills_optimization.slice(0, 7).map(tag => (
                              <span key={tag} className="px-2.5 py-1 bg-white border border-slate-150 rounded-xl text-[10px] font-semibold text-slate-500 shadow-sm hover:text-brand-600 hover:border-brand-200 transition-colors duration-200">
                                + {tag}
                              </span>
                            ))}
                          </div>
                        </div>

                      </div>
                    </div>

                  </div>
                )}
              </div>
            )}

            {/* 7. REPORTS & HISTORY */}
            {activeTab === 'samples' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-300">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
                  <div>
                    <h2 className="font-display font-extrabold text-2xl text-slate-800">Your Reports & History</h2>
                    <p className="text-slate-500 text-sm mt-1">Review previously uploaded resumes, ATS scores, and historical analytics.</p>
                  </div>
                </div>

                {loadingHistory ? (
                  <div className="flex justify-center items-center h-48">
                    <div className="w-8 h-8 border-4 border-brand-500 border-t-transparent rounded-full animate-spin"></div>
                  </div>
                ) : resumeHistory.length > 0 ? (
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
                    {resumeHistory.map((item, i) => (
                      <div key={i} className="glass-card p-6 border-white/60 space-y-5 hover:-translate-y-1 hover:shadow-premium transition-all duration-300 cursor-pointer group flex flex-col justify-between">
                        <div>
                          <div className="flex items-start justify-between">
                            <h3 className="font-display font-bold text-lg text-slate-800" title={item.filename}>
                              {item.filename.length > 20 ? item.filename.substring(0, 20) + '...' : item.filename}
                            </h3>
                            <span className="px-2 py-1 bg-brand-50 text-brand-600 rounded-lg text-[10px] font-bold uppercase">{item.role}</span>
                          </div>
                          
                          <p className="text-xs text-slate-500 mt-2 font-medium line-clamp-2">
                            Extracted Skills: {item.parsed_skills ? (Array.isArray(item.parsed_skills) ? item.parsed_skills.join(', ') : (item.parsed_skills.startsWith('[') ? JSON.parse(item.parsed_skills).join(', ') : item.parsed_skills)) : 'None extracted'}
                          </p>

                          <div className="flex items-center gap-4 mt-4 text-[10px] font-semibold text-slate-400">
                            <div className="flex items-center gap-1.5"><Brain size={12}/> Match: {item.match_percentage}%</div>
                            <div className="flex items-center gap-1.5"><CheckSquare size={12}/> ATS: {item.ats_score}%</div>
                          </div>
                        </div>

                        <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
                          <span className="text-xs font-bold text-slate-600">{new Date(item.created_at).toLocaleDateString()}</span>
                          <button className="text-[10px] font-bold text-brand-500 flex items-center gap-1 group-hover:underline">
                            Archived Report <ArrowRight size={12}/>
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-12">
                    <p className="text-slate-500 text-sm">No historical reports found. Upload a resume to get started!</p>
                  </div>
                )}
              </div>
            )}

            {/* 8. AI CAREER ASSISTANT CHATBOT */}
            {activeTab === 'chatbot' && (
              <div className="space-y-6 animate-in fade-in slide-in-from-bottom-2 duration-300">
                <div>
                  <h2 className="font-display font-extrabold text-2xl text-slate-800">Interactive Career AI Assistant</h2>
                  <p className="text-slate-500 text-sm mt-1">Ask questions about required stacks, ATS score optimization, or roadmap milestones.</p>
                </div>

                {/* Dialog frame */}
                <div className="border border-slate-200/60 rounded-2xl bg-white/40 p-4 min-h-[300px] flex flex-col justify-between">
                  <div className="space-y-4 max-h-[250px] overflow-y-auto pr-2">
                    {chatMessages.map((msg, i) => (
                      <div key={i} className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
                        <div className={`p-3 rounded-2xl text-xs max-w-sm leading-relaxed ${
                          msg.sender === 'user' 
                            ? 'bg-brand-600 text-white rounded-tr-none' 
                            : 'bg-white border border-slate-200 text-slate-700 rounded-tl-none shadow-sm'
                        }`}>
                          {msg.text}
                        </div>
                      </div>
                    ))}
                  </div>

                  <form onSubmit={sendChatMessage} className="flex gap-2 pt-4 border-t border-slate-200/50 mt-4">
                    <input
                      type="text"
                      placeholder="Ask about required python skills or ATS tips..."
                      value={chatInput}
                      onChange={(e) => setChatInput(e.target.value)}
                      className="glass-input py-2 text-xs flex-grow"
                    />
                    <button type="submit" className="btn-primary py-2 px-4 text-xs font-semibold shrink-0">
                      Send
                    </button>
                  </form>
                </div>
              </div>
            )}

            {/* 9. ADMIN PANEL */}
            {activeTab === 'admin' && (
              <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4">
                
                {/* Admin Header */}
                <div className="flex justify-between items-center">
                  <div>
                    <h2 className="font-display font-extrabold text-2xl text-slate-800">Admin Control Workspace</h2>
                    <p className="text-slate-500 mt-1">Platform analytics and taxonomy management</p>
                  </div>
                  <div className="flex gap-2">
                    {[
                      { id: 'taxonomy', label: 'Skill Taxonomy', icon: <Database size={16} /> },
                      { id: 'users', label: 'User Management', icon: <UserCheck size={16} /> },
                      { id: 'resumes', label: 'Resume Logs', icon: <FileText size={16} /> }
                    ].map(sub => (
                      <button 
                        key={sub.id}
                        onClick={() => setAdminSubTab(sub.id)}
                        className={`
                          flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold transition-colors
                          ${adminSubTab === sub.id 
                            ? 'bg-slate-800 text-white' 
                            : 'bg-white text-slate-600 hover:bg-slate-50 border border-slate-200'}
                        `}
                      >
                        {sub.icon} {sub.label}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Sub Tab: Dashboard/Taxonomy Overview */}
                {adminSubTab === 'taxonomy' && (
                  <div className="space-y-6">
                    {/* Metrics Cards */}
                    <div className="grid grid-cols-4 gap-4">
                      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                        <span className="text-sm font-semibold text-slate-500 uppercase">Total Users</span>
                        <span className="block text-2xl font-extrabold text-slate-800 mt-1">{adminMetrics.total_users} Users</span>
                      </div>
                      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                        <span className="text-sm font-semibold text-slate-500 uppercase">Total Scans</span>
                        <span className="block text-2xl font-extrabold text-slate-800 mt-1">{adminMetrics.total_scans} Scans</span>
                      </div>
                      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                        <span className="text-sm font-semibold text-slate-500 uppercase">Avg ATS Score</span>
                        <span className="block text-2xl font-extrabold text-emerald-600 mt-1">{adminMetrics.average_ats_score}%</span>
                      </div>
                      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                        <span className="text-sm font-semibold text-slate-500 uppercase">Avg Match Ratio</span>
                        <span className="block text-2xl font-extrabold text-brand-600 mt-1">{adminMetrics.average_match_ratio}%</span>
                      </div>
                    </div>

                    {/* Taxonomy Editor */}
                    <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
                      <div className="p-6 border-b border-slate-100 flex justify-between items-center">
                        <h3 className="font-bold text-lg text-slate-800">Skill Taxonomy Registry</h3>
                        
                        <form onSubmit={addSkillToTaxonomy} className="flex gap-2">
                          <input 
                            type="text" 
                            placeholder="New Skill..." 
                            value={newSkillName}
                            onChange={(e) => setNewSkillName(e.target.value)}
                            className="px-3 py-1.5 border border-slate-200 rounded text-sm focus:outline-none focus:border-brand-500"
                            required
                          />
                          <select 
                            value={newSkillCat}
                            onChange={(e) => setNewSkillCat(e.target.value)}
                            className="px-3 py-1.5 border border-slate-200 rounded text-sm focus:outline-none focus:border-brand-500"
                          >
                            <option value="Languages">Languages</option>
                            <option value="Frameworks">Frameworks</option>
                            <option value="Databases">Databases</option>
                            <option value="Tools">Tools</option>
                            <option value="Soft Skills">Soft Skills</option>
                          </select>
                          <button type="submit" className="bg-brand-600 hover:bg-brand-700 text-white px-4 py-1.5 rounded text-sm font-semibold transition-colors">
                            Add Skill
                          </button>
                        </form>
                      </div>
                      <table className="w-full text-left border-collapse">
                        <thead>
                          <tr className="bg-slate-50 text-slate-500 text-xs uppercase tracking-wider">
                            <th className="p-4 font-semibold border-b border-slate-200">Skill Name</th>
                            <th className="p-4 font-semibold border-b border-slate-200">Category</th>
                            <th className="p-4 font-semibold border-b border-slate-200 text-right">Actions</th>
                          </tr>
                        </thead>
                        <tbody>
                          {skillsTaxonomy.map(skill => (
                            <tr key={skill.name} className="border-b border-slate-100 hover:bg-slate-50">
                              <td className="p-4 font-medium text-slate-800">{skill.name}</td>
                              <td className="p-4 text-slate-600">
                                <span className="bg-slate-100 text-slate-600 px-2 py-1 rounded text-xs font-semibold">
                                  {skill.category}
                                </span>
                              </td>
                              <td className="p-4 text-right">
                                <button onClick={() => deleteSkillFromTaxonomy(skill.name)} className="text-red-500 hover:text-red-700 font-medium text-sm">Remove</button>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}

                {/* Sub Tab: User Directory */}
                {adminSubTab === 'users' && (
                  <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
                    <div className="p-6 border-b border-slate-100 flex justify-between items-center">
                      <h3 className="font-bold text-lg text-slate-800">User Management</h3>
                      <div className="flex gap-2 items-center">
                        <Search className="text-slate-400" size={18} />
                        <input type="text" placeholder="Search by email..." className="text-sm outline-none w-48" />
                      </div>
                    </div>
                    <table className="w-full text-left border-collapse">
                      <thead>
                        <tr className="bg-slate-50 text-slate-500 text-xs uppercase tracking-wider">
                          <th className="p-4 font-semibold border-b border-slate-200">Name</th>
                          <th className="p-4 font-semibold border-b border-slate-200">Email</th>
                          <th className="p-4 font-semibold border-b border-slate-200">Role</th>
                          <th className="p-4 font-semibold border-b border-slate-200">Status</th>
                          <th className="p-4 font-semibold border-b border-slate-200 text-right">Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {adminUsers.map(user => (
                          <tr key={user.id} className="border-b border-slate-100 hover:bg-slate-50">
                            <td className="p-4 font-medium text-slate-800">{user.name}</td>
                            <td className="p-4 text-slate-600 text-sm">{user.email}</td>
                            <td className="p-4 text-slate-600 text-sm">{user.role}</td>
                            <td className="p-4">
                              <span className={`px-2 py-1 rounded text-xs font-bold ${
                                user.status === 'Active' ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700'
                              }`}>
                                {user.status}
                              </span>
                            </td>
                            <td className="p-4 text-right">
                              <button onClick={() => toggleUserStatus(user.id)} className="text-brand-600 hover:text-brand-800 font-medium text-sm">
                                {user.status === 'Active' ? 'Suspend' : 'Activate'}
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}

                {/* Sub Tab: Resume Logs */}
                {adminSubTab === 'resumes' && (
                  <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
                    <div className="p-6 border-b border-slate-100 flex justify-between items-center">
                      <h3 className="font-bold text-lg text-slate-800">Platform Analysis Logs</h3>
                      <button className="text-sm font-semibold text-brand-600 flex items-center gap-1 hover:text-brand-800">
                        <Download size={16} /> Export All
                      </button>
                    </div>
                    <table className="w-full text-left border-collapse">
                      <thead>
                        <tr className="bg-slate-50 text-slate-500 text-xs uppercase tracking-wider">
                          <th className="p-4 font-semibold border-b border-slate-200">Filename</th>
                          <th className="p-4 font-semibold border-b border-slate-200">Uploaded By</th>
                          <th className="p-4 font-semibold border-b border-slate-200">ATS Score</th>
                          <th className="p-4 font-semibold border-b border-slate-200">Date</th>
                          <th className="p-4 font-semibold border-b border-slate-200 text-right">Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {adminResumes.map(resume => (
                          <tr key={resume.id} className="border-b border-slate-100 hover:bg-slate-50">
                            <td className="p-4 font-medium text-slate-800 flex items-center gap-2">
                              <FileText size={16} className="text-slate-400" />
                              {resume.filename}
                            </td>
                            <td className="p-4 text-slate-600 text-sm">{resume.user}</td>
                            <td className="p-4">
                              <span className={`px-2 py-1 rounded text-xs font-bold ${
                                resume.score >= 80 ? 'bg-emerald-100 text-emerald-700' : 
                                resume.score >= 70 ? 'bg-amber-100 text-amber-700' : 'bg-red-100 text-red-700'
                              }`}>
                                {resume.score}%
                              </span>
                            </td>
                            <td className="p-4 text-slate-600 text-sm">{resume.date}</td>
                            <td className="p-4 text-right">
                              <button onClick={() => deleteResume(resume.id)} className="text-slate-400 hover:text-red-600">
                                <Trash2 size={16} />
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            )}

            {/* ADVANCED AI AUDIT REGION */}
            {activeTab === 'advanced-audit' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-300">
                <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                  <div>
                    <h2 className="font-display font-extrabold text-2xl text-slate-800 flex items-center gap-2">
                      <Zap className="text-amber-500" /> Advanced AI Resume Audit
                    </h2>
                    <p className="text-slate-500 text-sm mt-1">Claude-style deep reasoning engine acting as a recruiter and hiring manager.</p>
                  </div>
                  {advancedAuditResult && (
                    <button onClick={downloadAdvancedReport} className="btn-secondary py-2 px-4 text-xs font-semibold">
                      <Download size={13} /> Export Audit PDF
                    </button>
                  )}
                </div>

                {!advancedAuditResult ? (
                  <div className="bg-slate-50 border border-slate-200 rounded-2xl p-8 space-y-6">
                    <h3 className="font-bold text-lg text-slate-800">Configure Audit Parameters</h3>
                    <div className="space-y-3">
                      <label className="text-sm font-semibold text-slate-700">Target Job Description (Optional but recommended)</label>
                      <textarea
                        value={advancedJobDesc}
                        onChange={(e) => setAdvancedJobDesc(e.target.value)}
                        placeholder="Paste the job description here for highly tailored feedback..."
                        className="w-full h-32 p-4 rounded-xl border border-slate-200 focus:ring-2 focus:ring-brand-500 text-sm outline-none"
                      ></textarea>
                    </div>
                    <button 
                      onClick={runAdvancedAudit} 
                      disabled={isAuditing}
                      className="btn-primary w-full py-4 text-base font-bold"
                    >
                      {isAuditing ? (
                        <><RefreshCw className="animate-spin" size={18} /> Running Deep Analysis...</>
                      ) : (
                        <><Sparkles size={18} /> Run Advanced AI Audit</>
                      )}
                    </button>
                  </div>
                ) : (
                  <div className="space-y-8">
                    {/* Probabilities */}
                    <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                      <div className="col-span-2 md:col-span-1 bg-amber-500 text-white rounded-2xl p-4 flex flex-col justify-center items-center text-center shadow-sm">
                        <span className="text-xs font-bold uppercase tracking-wide opacity-80">Overall</span>
                        <span className="text-3xl font-extrabold">{advancedAuditResult.probabilities.overall_probability}%</span>
                      </div>
                      <div className="bg-white border border-slate-200 rounded-2xl p-4 flex flex-col justify-center items-center text-center">
                        <span className="text-xs font-bold text-slate-500 uppercase tracking-wide">Tech Fit</span>
                        <span className="text-2xl font-extrabold text-slate-800">{advancedAuditResult.probabilities.technical_fit}</span>
                      </div>
                      <div className="bg-white border border-slate-200 rounded-2xl p-4 flex flex-col justify-center items-center text-center">
                        <span className="text-xs font-bold text-slate-500 uppercase tracking-wide">ATS</span>
                        <span className="text-2xl font-extrabold text-slate-800">{advancedAuditResult.probabilities.ats_score}</span>
                      </div>
                      <div className="bg-white border border-slate-200 rounded-2xl p-4 flex flex-col justify-center items-center text-center">
                        <span className="text-xs font-bold text-slate-500 uppercase tracking-wide">Experience</span>
                        <span className="text-2xl font-extrabold text-slate-800">{advancedAuditResult.probabilities.experience_score}</span>
                      </div>
                      <div className="bg-white border border-slate-200 rounded-2xl p-4 flex flex-col justify-center items-center text-center">
                        <span className="text-xs font-bold text-slate-500 uppercase tracking-wide">Recruiter</span>
                        <span className="text-2xl font-extrabold text-slate-800">{advancedAuditResult.probabilities.recruiter_score}</span>
                      </div>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      {/* Left Column */}
                      <div className="space-y-6">
                        {/* Role Match */}
                        <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
                          <h3 className="font-bold text-slate-800 flex items-center gap-2 mb-3"><UserCheck size={18} className="text-brand-500" /> 1. Role Match Analysis</h3>
                          <p className="text-sm text-slate-600 mb-4">{advancedAuditResult.role_match.explanation}</p>
                        </div>
                        
                        {/* Red Flags */}
                        <div className="bg-white border border-red-200 rounded-2xl p-6 shadow-sm">
                          <h3 className="font-bold text-red-700 flex items-center gap-2 mb-3"><AlertTriangle size={18} /> 2. Resume Red Flags</h3>
                          {advancedAuditResult.red_flags.length > 0 ? (
                            <ul className="space-y-2">
                              {advancedAuditResult.red_flags.map((flag, i) => (
                                <li key={i} className="text-sm text-red-600 flex items-start gap-2">
                                  <span className="mt-0.5">•</span> <span>{flag}</span>
                                </li>
                              ))}
                            </ul>
                          ) : (
                            <p className="text-sm text-emerald-600 font-semibold"><CheckCircle size={16} className="inline mr-1" /> No major red flags detected!</p>
                          )}
                        </div>

                        {/* Recruiter Perspective */}
                        <div className="bg-slate-50 border border-slate-200 rounded-2xl p-6 shadow-sm">
                          <h3 className="font-bold text-slate-800 flex items-center gap-2 mb-4"><Eye size={18} className="text-indigo-500" /> 3. 30-Second Recruiter Perspective</h3>
                          <div className="space-y-4">
                            <div>
                              <span className="text-xs font-bold text-emerald-600 uppercase tracking-wider">Positive Impressions</span>
                              <ul className="mt-1 text-sm text-slate-600">
                                {advancedAuditResult.recruiter_perspective.positive_impressions.map((p,i) => <li key={i}>✓ {p}</li>)}
                              </ul>
                            </div>
                            <div>
                              <span className="text-xs font-bold text-amber-600 uppercase tracking-wider">Concerns</span>
                              <ul className="mt-1 text-sm text-slate-600">
                                {advancedAuditResult.recruiter_perspective.concerns.map((c,i) => <li key={i}>! {c}</li>)}
                              </ul>
                            </div>
                          </div>
                        </div>
                      </div>

                      {/* Right Column */}
                      <div className="space-y-6">
                        {/* Rewrites */}
                        <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
                          <h3 className="font-bold text-slate-800 flex items-center gap-2 mb-1"><SpellCheck size={18} className="text-brand-500" /> 4. AI Rewrite Suggestions</h3>
                          <p className="text-xs text-slate-500 mb-4">{advancedAuditResult.experience_analysis.feedback}</p>
                          {advancedAuditResult.rewrites.length > 0 ? (
                            <div className="space-y-4">
                              {advancedAuditResult.rewrites.map((rw, i) => (
                                <div key={i} className="p-3 bg-slate-50 rounded-lg border border-slate-100 text-sm">
                                  <div className="text-slate-500 mb-2 line-through">{rw.original}</div>
                                  <div className="text-emerald-700 font-medium">✨ {rw.improved}</div>
                                </div>
                              ))}
                            </div>
                          ) : (
                            <p className="text-sm text-slate-600">Your bullet points are strong and quantified.</p>
                          )}
                        </div>

                        {/* Action Plan */}
                        <div className="bg-brand-50 border border-brand-100 rounded-2xl p-6 shadow-sm">
                          <h3 className="font-bold text-brand-900 flex items-center gap-2 mb-3"><Map size={18} /> 5. Personalized Action Plan</h3>
                          <ul className="space-y-2 mb-4">
                            {advancedAuditResult.action_plan.top_improvements.map((imp, i) => (
                              <li key={i} className="text-sm text-brand-800 flex items-start gap-2">
                                <span className="bg-brand-200 text-brand-700 rounded-full w-4 h-4 flex items-center justify-center text-[10px] font-bold mt-0.5 shrink-0">{i+1}</span>
                                <span>{imp}</span>
                              </li>
                            ))}
                          </ul>
                          <div className="pt-3 border-t border-brand-200 flex items-center justify-between text-sm">
                            <span className="font-semibold text-brand-900">Estimated Impact</span>
                            <span className="font-bold text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded-full">{advancedAuditResult.action_plan.estimated_improvement}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}

          </div>
        </div>

      </div>
    </div>
  );
}
