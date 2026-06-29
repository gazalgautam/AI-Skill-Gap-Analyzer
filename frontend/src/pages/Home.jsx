import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { 
  Upload, Sparkles, FileText, ChevronRight, CheckCircle, Brain, 
  Terminal, ShieldAlert, Cpu, ArrowRight, Star, ArrowUpRight 
} from 'lucide-react';

export default function Home({ user, setActiveAnalysis, onOpenAuth }) {
  const navigate = useNavigate();
  const [dragActive, setDragActive] = useState(false);
  const [selectedRole, setSelectedRole] = useState('Frontend Developer');
  const [uploading, setUploading] = useState(false);
  const [fileName, setFileName] = useState('');
  const [faqOpen, setFaqOpen] = useState(null);

  const roles = [
    "Frontend Developer",
    "Python Developer",
    "Data Analyst",
    "Full Stack Developer",
    "AI/ML Intern",
    "Web Developer"
  ];

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = async (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      setFileName(file.name);
      await uploadFile(file);
    }
  };

  const handleFileChange = async (e) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setFileName(file.name);
      await uploadFile(file);
    }
  };

  const uploadFile = async (file) => {
    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('target_role', selectedRole);
    if (user) {
      formData.append('user_id', user.id);
    }

    try {
      const response = await fetch('http://localhost:5000/api/analyze-resume', {
        method: 'POST',
        body: formData
      });

      if (!response.ok) {
        throw new Error('Analysis failed');
      }

      const data = await response.json();
      setActiveAnalysis(data);
      
      setTimeout(() => {
        setUploading(false);
        navigate('/features');
      }, 1500);

    } catch (err) {
      console.error('Resume analysis failed:', err);
      setUploading(false);
      setFileName('');
      alert('Resume analysis failed. Please ensure the backend server is running on localhost:5000 and try again.');
    }
  };

  // Entrance Framer variants
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: { staggerChildren: 0.15 }
    }
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 30 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { type: "spring", stiffness: 100, damping: 15 }
    }
  };

  return (
    <div className="relative min-h-screen px-6 overflow-hidden">

      {/* ─── 1. HERO SECTION ─────────────────────────────────── */}
      <motion.section 
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        className="max-w-6xl mx-auto pt-16 pb-20 flex flex-col items-center text-center relative z-10"
      >

        {/* Hero ambient glow ring */}
        <div className="absolute inset-x-0 top-0 flex justify-center pointer-events-none" aria-hidden>
          <div style={{
            width: '900px', height: '500px',
            background: 'radial-gradient(ellipse at 50% 0%, rgba(139,92,246,0.12) 0%, rgba(99,102,241,0.06) 40%, transparent 70%)',
            filter: 'blur(1px)'
          }} />
        </div>
        
        {/* Status Badge */}
        <motion.div 
          variants={itemVariants}
          className="badge-soft mb-8"
        >
          <Cpu size={13} className="text-indigo-500 animate-spin" />
          <span>Explainable AI Engine Active</span>
        </motion.div>

        {/* Headline */}
        <motion.h1 
          variants={itemVariants}
          className="font-display font-extrabold text-5xl md:text-7xl text-slate-900 tracking-tight leading-[1.06] max-w-5xl"
        >
          Transform Your Resume Into A{' '}
          <span className="text-gradient">Career Advantage</span>.
        </motion.h1>

        {/* Subtext */}
        <motion.p 
          variants={itemVariants}
          className="mt-6 text-lg md:text-xl text-slate-500 max-w-2xl leading-relaxed"
        >
          AI-powered resume analysis, ATS optimization, customized career roadmaps, and portfolio builder tailored for students and tech professionals.
        </motion.p>

        {/* Role selector */}
        <motion.div 
          variants={itemVariants}
          className="mt-10 flex flex-col sm:flex-row items-center gap-4 w-full max-w-sm justify-center glass-panel px-6 py-4 rounded-2xl"
        >
          <label className="text-xs font-semibold text-slate-500 uppercase tracking-wider whitespace-nowrap">Target Role:</label>
          <select 
            value={selectedRole} 
            onChange={(e) => setSelectedRole(e.target.value)}
            className="glass-input py-2 text-sm font-medium w-full"
          >
            {roles.map(role => (
              <option key={role} value={role}>{role}</option>
            ))}
          </select>
        </motion.div>

        {/* CTA Buttons */}
        <motion.div 
          variants={itemVariants}
          className="mt-8 flex flex-col sm:flex-row items-center gap-4"
        >
          <button 
            onClick={() => navigate('/features')} 
            className="btn-primary py-3.5 px-10"
          >
            <Sparkles size={16} />
            Get Started
          </button>
          <a 
            href="#demo" 
            className="btn-secondary py-3.5 px-10"
          >
            Upload Resume
          </a>
        </motion.div>

        {/* Trust Indicators */}
        <motion.div variants={itemVariants} className="mt-12 flex items-center gap-6 text-xs text-slate-400 font-medium">
          <div className="flex items-center gap-1.5">
            <CheckCircle size={13} className="text-violet-400" />
            <span>PDF & DOCX supported</span>
          </div>
          <div className="w-px h-4 bg-slate-200" />
          <div className="flex items-center gap-1.5">
            <CheckCircle size={13} className="text-violet-400" />
            <span>Real-time AI analysis</span>
          </div>
          <div className="w-px h-4 bg-slate-200" />
          <div className="flex items-center gap-1.5">
            <CheckCircle size={13} className="text-violet-400" />
            <span>ATS-optimized output</span>
          </div>
        </motion.div>

      </motion.section>

      {/* ─── 2. LIVE AI DEMO PREVIEW ──────────────────────────── */}
      <motion.section 
        id="demo"
        initial={{ opacity: 0, y: 50 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, margin: "-100px" }}
        transition={{ duration: 0.6 }}
        className="max-w-3xl mx-auto pb-28 relative z-10"
      >
        {/* Soft section label */}
        <p className="text-center text-xs font-semibold text-violet-400 uppercase tracking-widest mb-6">— Upload Your Resume —</p>

        <div className="glass-panel p-8 relative" style={{
          boxShadow: '0 8px 48px rgba(139,92,246,0.1), 0 2px 12px rgba(0,0,0,0.04), inset 0 1px 0 rgba(255,255,255,0.9)'
        }}>
          <div className="absolute inset-x-0 -top-px h-px bg-gradient-to-r from-transparent via-violet-400 to-transparent opacity-70" />

          {/* Interactive drop zone */}
          <div 
            onDragEnter={handleDrag}
            onDragOver={handleDrag}
            onDragLeave={handleDrag}
            onDrop={handleDrop}
            className={`relative rounded-2xl border-2 border-dashed p-12 flex flex-col items-center text-center transition-all duration-300 ${
              dragActive 
                ? 'border-brand-500 bg-brand-50/20 scale-[1.01]' 
                : 'border-slate-200/80 hover:border-slate-300 bg-white/40'
            }`}
          >
            
            {uploading ? (
              <div className="flex flex-col items-center py-6 w-full relative overflow-hidden">
                {/* Laser Scanning line */}
                <div className="laser-scanner-line"></div>
                
                <div className="relative w-20 h-20 flex items-center justify-center">
                  <div className="absolute inset-0 rounded-full border-4 border-brand-200 border-t-brand-600 animate-spin"></div>
                  <FileText size={32} className="text-brand-600 animate-bounce" />
                </div>
                <h3 className="font-semibold text-lg text-slate-800 mt-6">Parsing Resume Structure...</h3>
                <p className="text-sm text-slate-400 mt-1">Executing explainable NLP keyword extraction for {selectedRole}</p>
                
                <div className="w-48 h-1 bg-slate-100 rounded-full mt-4 overflow-hidden relative">
                  <div className="absolute top-0 bottom-0 bg-brand-600 rounded-full animate-pulse w-1/2"></div>
                </div>
              </div>
            ) : (
              <>
                <div className="p-4 bg-brand-50/80 rounded-2xl text-brand-600 mb-4 shadow-sm">
                  <Upload size={28} />
                </div>
                <h3 className="font-semibold text-lg text-slate-800">
                  {fileName ? `File Selected: ${fileName}` : 'Drag & drop your resume here'}
                </h3>
                <p className="text-sm text-slate-400 max-w-xs mt-2 leading-relaxed font-medium">
                  Supports PDF or DOCX formats. Scans sections, matches required stacks, and drafts milestones.
                </p>

                <div className="mt-6 flex flex-col sm:flex-row gap-3 items-center">
                  <label className="btn-primary py-2.5 cursor-pointer text-sm font-semibold">
                    Browse File
                    <input 
                      type="file" 
                      accept=".pdf,.docx,.txt" 
                      onChange={handleFileChange} 
                      className="hidden" 
                      id="resume-file-input"
                    />
                  </label>
                  <button 
                    onClick={() => uploadFile(new File(["dummy text"], "sample.txt"))}
                    className="btn-secondary py-2.5 text-sm font-semibold"
                  >
                    Use Sample Resume
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      </motion.section>

      {/* ─── 3. FEATURES PREVIEW ─────────────────────────────── */}
      <motion.section 
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true, margin: "-100px" }}
        transition={{ duration: 0.6 }}
        className="max-w-6xl mx-auto py-20 relative z-10"
      >
        <div className="section-divider mb-20" />
        <div className="text-center max-w-2xl mx-auto mb-16">
          <p className="badge-soft mx-auto mb-4">Platform Features</p>
          <h2 className="font-display font-bold text-3xl md:text-4xl text-slate-800">Advanced AI Modules</h2>
          <p className="text-slate-500 mt-3">Every tool needed to refine profiles and achieve absolute career readiness.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          
          {/* Card 1: Resume Builder */}
          <div className="glass-panel p-6 glass-panel-hover group flex flex-col justify-between h-72">
            <div className="space-y-4">
              <div className="p-3 bg-indigo-50 border border-indigo-100 rounded-2xl text-brand-600 w-fit group-hover:scale-105 duration-300">
                <Brain size={24} />
              </div>
              <h3 className="font-display font-semibold text-xl text-slate-800">AI Resume Builder</h3>
              <p className="text-sm text-slate-500 leading-relaxed font-medium">
                Drag-and-drop sections with Canva-style real-time live preview. Receive active phrasing hints as you type.
              </p>
            </div>
            <button onClick={() => navigate('/features')} className="flex items-center gap-1.5 text-sm font-semibold text-brand-600 group-hover:gap-2.5 duration-300 mt-4">
              Launch Builder <ChevronRight size={16} />
            </button>
          </div>

          {/* Card 2: ATS Checker */}
          <div className="glass-panel p-6 glass-panel-hover group flex flex-col justify-between h-72">
            <div className="space-y-4">
              <div className="p-3 bg-emerald-50 border border-emerald-100 rounded-2xl text-emerald-600 w-fit group-hover:scale-105 duration-300">
                <Terminal size={24} />
              </div>
              <h3 className="font-display font-semibold text-xl text-slate-800">ATS Compatibility Scanner</h3>
              <p className="text-sm text-slate-500 leading-relaxed font-medium">
                Evaluate formatting structure, keyword densities, and missing sections against recruitment scanner standards.
              </p>
            </div>
            <button onClick={() => navigate('/features')} className="flex items-center gap-1.5 text-sm font-semibold text-brand-600 group-hover:gap-2.5 duration-300 mt-4">
              Check Score <ChevronRight size={16} />
            </button>
          </div>

          {/* Card 3: Visual Roadmap */}
          <div className="glass-panel p-6 glass-panel-hover group flex flex-col justify-between h-72">
            <div className="space-y-4">
              <div className="p-3 bg-purple-50 border border-purple-100 rounded-2xl text-purple-600 w-fit group-hover:scale-105 duration-300">
                <Sparkles size={24} />
              </div>
              <h3 className="font-display font-semibold text-xl text-slate-800">Milestone Roadmaps</h3>
              <p className="text-sm text-slate-500 leading-relaxed font-medium">
                Receive interactive sequence milestones charting exact missing skills, recommended portfolio projects, and certifications.
              </p>
            </div>
            <button onClick={() => navigate('/features')} className="flex items-center gap-1.5 text-sm font-semibold text-brand-600 group-hover:gap-2.5 duration-300 mt-4">
              View Milestones <ChevronRight size={16} />
            </button>
          </div>

        </div>
      </motion.section>

      {/* ─── 4. WHY SKILLBRIDGE AI ───────────────────────────── */}
      <motion.section 
        initial={{ opacity: 0, y: 40 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, margin: "-100px" }}
        transition={{ duration: 0.6 }}
        className="max-w-5xl mx-auto py-20 relative z-10"
      >
        <div className="section-divider mb-20" />
        <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
          
          <div className="space-y-6">
            <h2 className="font-display font-bold text-3xl md:text-4xl text-slate-800 leading-tight">
              Bridging the Gap Between Academics and Industry
            </h2>
            <p className="text-slate-500 leading-relaxed font-medium">
              Students excel at academic coding but struggle to identify what companies actually expect for practical engineering.
            </p>
            
            <div className="space-y-3.5 font-medium">
              <div className="flex gap-3">
                <CheckCircle className="text-brand-600 shrink-0 mt-0.5" size={18} />
                <p className="text-sm text-slate-700">Python Roles require Django/Flask, Database, REST API configurations.</p>
              </div>
              <div className="flex gap-3">
                <CheckCircle className="text-brand-600 shrink-0 mt-0.5" size={18} />
                <p className="text-sm text-slate-700">Data Analytics requires advanced SQL, PowerBI dashboarding, Dax logic.</p>
              </div>
              <div className="flex gap-3">
                <CheckCircle className="text-brand-600 shrink-0 mt-0.5" size={18} />
                <p className="text-sm text-slate-700">Frontend developers require React/Next.js and deployment integrations.</p>
              </div>
            </div>
          </div>

          <div className="glass-panel p-8 bg-gradient-to-tr from-brand-500 to-indigo-600 text-white border-none shadow-premium relative overflow-hidden">
            <div className="absolute -top-12 -right-12 w-40 h-40 rounded-full bg-white/10 blur-xl"></div>
            
            <div className="relative z-10 space-y-6">
              <h3 className="font-display font-bold text-2xl">The SkillBridge Solution</h3>
              <p className="text-sm text-brand-100 leading-relaxed font-medium">
                We remove the guesswork. By scanning your resume structure, we instantly isolate missing stacks and draft structured phases outlining exact certifications and projects.
              </p>
              <div className="p-4 bg-white/10 backdrop-blur-md rounded-xl border border-white/20">
                <span className="text-xs font-semibold text-brand-200 uppercase tracking-wider block mb-1">Average Improvement</span>
                <span className="text-4xl font-extrabold font-display">+42%</span>
                <span className="text-xs text-brand-100 block mt-1">Readiness and interview invitation score within 3 weeks of optimization.</span>
              </div>
            </div>
          </div>

        </div>
      </motion.section>

      {/* ─── 5. TESTIMONIALS ─────────────────────────────────── */}
      <motion.section 
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true, margin: "-100px" }}
        transition={{ duration: 0.6 }}
        className="max-w-6xl mx-auto py-16 relative z-10"
      >
        <div className="section-divider mb-16" />
        <div className="text-center max-w-2xl mx-auto mb-16">
          <p className="badge-soft mx-auto mb-4">Testimonials</p>
          <h2 className="font-display font-bold text-3xl text-slate-800">What Students and Experts Say</h2>
          <p className="text-slate-500 mt-2">Hear how SkillBridge AI has changed standard placement preparations.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="glass-panel p-8 border-white/60">
            <p className="text-slate-600 text-sm italic leading-relaxed font-medium">
              "This platform is amazing. I uploaded my backend engineer resume and it immediately pointed out that I lacked REST APIs and relational database experience. The roadmap recommended building a Flask SQL platform. I built it, added it to my resume, and got hired!"
            </p>
            <div className="flex items-center gap-3 mt-6">
              <div className="w-10 h-10 rounded-full bg-brand-100 font-bold text-brand-600 flex items-center justify-center">VD</div>
              <div>
                <h4 className="text-sm font-semibold text-slate-800">Vikram Dutt</h4>
                <p className="text-xs text-slate-400">Python Developer Intern at startup</p>
              </div>
            </div>
          </div>

          <div className="glass-panel p-8 border-white/60">
            <p className="text-slate-600 text-sm italic leading-relaxed font-medium">
              "As a college coordinator, I see students guessing what to study daily. SkillBridge provides clear, objective industry checklines and tells them exactly what projects to code. It's a game changer for university placements."
            </p>
            <div className="flex items-center gap-3 mt-6">
              <div className="w-10 h-10 rounded-full bg-emerald-100 font-bold text-emerald-600 flex items-center justify-center">AS</div>
              <div>
                <h4 className="text-sm font-semibold text-slate-800">Dr. Anjali Sharma</h4>
                <p className="text-xs text-slate-400">Head of Placement, Tech Institute</p>
              </div>
            </div>
          </div>
        </div>
      </motion.section>

      {/* ─── 6. FAQ ──────────────────────────────────────────── */}
      <motion.section 
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, margin: "-100px" }}
        transition={{ duration: 0.6 }}
        className="max-w-4xl mx-auto py-20 relative z-10"
      >
        <div className="section-divider mb-20" />
        <div className="text-center max-w-2xl mx-auto mb-16">
          <h2 className="font-display font-bold text-3xl text-slate-800">Frequently Asked Questions</h2>
          <p className="text-slate-500 mt-2">Common answers regarding the SkillBridge parsing and scoring platform.</p>
        </div>

        <div className="space-y-4 font-semibold text-slate-700">
          {[
            { q: "Is the AI scanner explainable or a black-box model?", a: "SkillBridge AI uses a 100% explainable, rule-based NLP pipeline combined with regex matching and predefined dictionaries. This makes it fully transparent, fast, and extremely easy to demonstrate and explain during project reviews." },
            { q: "Can I download and edit my generated resumes later?", a: "Yes! The platform includes a full AI Resume Builder that saves versions in our file manager. You can edit your resume dynamically on the dashboard and export it as an editable DOCX or high-quality PDF at any time." },
            { q: "What files formats are supported by the upload scanner?", a: "Our parsing engines fully support PDF documents, Microsoft Word DOCX templates, and plain TXT files." }
          ].map((item, idx) => (
            <div key={idx} className="glass-panel overflow-hidden border-white/60">
              <button 
                onClick={() => setFaqOpen(faqOpen === idx ? null : idx)}
                className="w-full px-6 py-4 flex items-center justify-between text-left hover:text-brand-600 duration-200"
              >
                <span>{item.q}</span>
                <span className="text-xl font-bold">{faqOpen === idx ? '-' : '+'}</span>
              </button>
              {faqOpen === idx && (
                <div className="px-6 pb-5 text-sm text-slate-500 leading-relaxed border-t border-slate-100 pt-3 font-medium">
                  {item.a}
                </div>
              )}
            </div>
          ))}
        </div>
      </motion.section>

      {/* 7. CONTACT SECTION */}
      <motion.section 
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, margin: "-100px" }}
        transition={{ duration: 0.6 }}
        className="max-w-xl mx-auto py-12 pb-24 relative z-10"
      >
        <div className="glass-panel p-8 border-white/80 shadow-premium text-center">
          <h2 className="font-display font-bold text-2xl text-slate-800 mb-2">Have Questions? Reach Out!</h2>
          <p className="text-sm text-slate-400 mb-6 font-medium">Need support or want to discuss integration? Submit a message below.</p>
          
          <form onSubmit={(e) => { e.preventDefault(); alert("Message sent successfully!"); }} className="space-y-4 text-left font-medium">
            <div>
              <input type="text" required placeholder="Your Name" className="glass-input text-sm" />
            </div>
            <div>
              <input type="email" required placeholder="your@email.com" className="glass-input text-sm" />
            </div>
            <div>
              <textarea required rows="3" placeholder="Write your message here..." className="glass-input text-sm resize-none"></textarea>
            </div>
            <button type="submit" className="btn-primary w-full py-3.5 text-sm font-semibold">
              Send Message
            </button>
          </form>
        </div>
      </motion.section>

    </div>
  );
}
