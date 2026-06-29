import os

content = """import React, { useState, useEffect } from 'react';
import { Download, Plus, Trash2, GripVertical, ChevronDown, ChevronUp, Brain } from 'lucide-react';

const ROLES = [
  'Software Engineer', 'Data Analyst', 'AI/ML Engineer', 
  'Frontend Developer', 'Backend Developer', 'Full Stack Developer'
];

const DEFAULT_ORDERS = {
  'Software Engineer': ['Professional Summary', 'Technical Skills', 'Experience', 'Projects', 'Education', 'Internships', 'Certifications', 'Achievements', 'Leadership', 'Languages', 'Custom'],
  'Data Analyst': ['Professional Summary', 'Technical Skills', 'Experience', 'Education', 'Projects', 'Certifications', 'Achievements', 'Leadership', 'Languages', 'Internships', 'Custom'],
  'AI/ML Engineer': ['Professional Summary', 'Education', 'Technical Skills', 'Experience', 'Projects', 'Certifications', 'Achievements', 'Leadership', 'Languages', 'Internships', 'Custom'],
  'Frontend Developer': ['Professional Summary', 'Technical Skills', 'Projects', 'Experience', 'Education', 'Internships', 'Certifications', 'Achievements', 'Leadership', 'Languages', 'Custom'],
  'Backend Developer': ['Professional Summary', 'Technical Skills', 'Experience', 'Projects', 'Education', 'Internships', 'Certifications', 'Achievements', 'Leadership', 'Languages', 'Custom'],
  'Full Stack Developer': ['Professional Summary', 'Technical Skills', 'Experience', 'Projects', 'Education', 'Internships', 'Certifications', 'Achievements', 'Leadership', 'Languages', 'Custom']
};

export default function ResumeBuilder({ data, user }) {
  const [activeTemplate, setActiveTemplate] = useState('classic');
  const [targetRole, setTargetRole] = useState('Software Engineer');
  
  const [builderData, setBuilderData] = useState({
    personalDetails: { name: '', email: '', phone: '', linkedin: '', github: '' },
    professionalSummary: '',
    education: [],
    technicalSkills: { 'Languages': '', 'AI/ML': '', 'Web Technologies': '', 'Databases': '', 'Cloud': '', 'Tools': '', 'Core Concepts': '' },
    projects: [],
    experience: [],
    internships: [],
    certifications: [],
    achievements: [],
    leadership: [],
    languages: '',
    customSections: [],
    sectionOrder: DEFAULT_ORDERS['Software Engineer']
  });

  const [expandedSection, setExpandedSection] = useState('personalDetails');
  
  // Auto-populate when data changes
  useEffect(() => {
    if (!data) return;
    
    setBuilderData(prev => ({
      ...prev,
      personalDetails: {
        ...prev.personalDetails,
        name: data?.parsed_sections?.name || user?.name || '',
        email: data?.parsed_sections?.email || user?.email || '',
        phone: data?.parsed_sections?.phone || '',
      },
      professionalSummary: data?.parsed_sections?.summary || '',
      experience: prev.experience.length ? prev.experience : [{ role: 'Role', company: 'Company', duration: '', bullets: [data?.parsed_sections?.experience || ''] }],
      education: prev.education.length ? prev.education : [{ institution: data?.parsed_sections?.education || 'University', degree: '', year: '', cgpa: '' }],
      technicalSkills: {
        ...prev.technicalSkills,
        'Core Concepts': data?.parsed_sections?.skills ? (Array.isArray(data.parsed_sections.skills) ? data.parsed_sections.skills.join(', ') : data.parsed_sections.skills) : ''
      }
    }));
  }, [data, user]);

  useEffect(() => {
    setBuilderData(prev => ({ ...prev, sectionOrder: DEFAULT_ORDERS[targetRole] }));
  }, [targetRole]);

  const handleExport = async (format) => {
    try {
      const payload = { ...builderData, format, template: activeTemplate };
      const response = await fetch('http://localhost:5000/api/export-resume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${(builderData.personalDetails.name || 'Resume').replace(/\\s+/g, '_')}_Resume.${format}`;
        document.body.appendChild(a);
        a.click();
        a.remove();
      } else {
        alert("Failed to export resume.");
      }
    } catch (err) {
      console.error(err);
      alert("Error exporting resume.");
    }
  };

  const updatePersonal = (field, val) => setBuilderData(prev => ({ ...prev, personalDetails: { ...prev.personalDetails, [field]: val } }));
  const updateSkills = (cat, val) => setBuilderData(prev => ({ ...prev, technicalSkills: { ...prev.technicalSkills, [cat]: val } }));

  const updateArrayItem = (key, index, field, val) => {
    setBuilderData(prev => {
      const arr = [...prev[key]];
      arr[index] = { ...arr[index], [field]: val };
      return { ...prev, [key]: arr };
    });
  };
  
  const addArrayItem = (key, defaultObj) => setBuilderData(prev => ({ ...prev, [key]: [...prev[key], defaultObj] }));
  const removeArrayItem = (key, index) => setBuilderData(prev => ({ ...prev, [key]: prev[key].filter((_, i) => i !== index) }));

  const updateBullet = (key, index, bulletIdx, val) => {
    setBuilderData(prev => {
      const arr = [...prev[key]];
      const bullets = [...arr[index].bullets];
      bullets[bulletIdx] = val;
      arr[index] = { ...arr[index], bullets };
      return { ...prev, [key]: arr };
    });
  };
  
  const addBullet = (key, index) => setBuilderData(prev => {
    const arr = [...prev[key]];
    arr[index] = { ...arr[index], bullets: [...(arr[index].bullets || []), ''] };
    return { ...prev, [key]: arr };
  });

  const removeBullet = (key, index, bulletIdx) => setBuilderData(prev => {
    const arr = [...prev[key]];
    arr[index] = { ...arr[index], bullets: arr[index].bullets.filter((_, i) => i !== bulletIdx) };
    return { ...prev, [key]: arr };
  });

  const renderArraySection = (title, key, fields, defaultObj) => (
    <div className="space-y-4">
      {builderData[key].map((item, idx) => (
        <div key={idx} className="p-4 border border-slate-200 rounded-xl relative group bg-slate-50/50">
          <button onClick={() => removeArrayItem(key, idx)} className="absolute top-3 right-3 text-red-400 hover:text-red-600">
            <Trash2 size={14} />
          </button>
          <div className="grid grid-cols-2 gap-3 mb-3">
            {fields.map(f => (
              <input key={f.name} placeholder={f.label} value={item[f.name]} onChange={e => updateArrayItem(key, idx, f.name, e.target.value)} className="glass-input text-sm" />
            ))}
          </div>
          {item.bullets !== undefined && (
            <div className="space-y-2">
              <label className="text-xs font-semibold text-slate-500">Bullets (Quantified Achievements)</label>
              {item.bullets.map((b, bIdx) => (
                <div key={bIdx} className="flex items-center gap-2">
                  <span className="text-slate-400">•</span>
                  <input value={b} onChange={e => updateBullet(key, idx, bIdx, e.target.value)} className="glass-input text-xs w-full" placeholder="e.g. Increased performance by 40%..." />
                  <button onClick={() => removeBullet(key, idx, bIdx)} className="text-slate-400 hover:text-red-500"><Trash2 size={12} /></button>
                </div>
              ))}
              <button onClick={() => addBullet(key, idx)} className="text-[10px] text-brand-600 font-semibold flex items-center gap-1"><Plus size={10}/> Add Bullet</button>
            </div>
          )}
        </div>
      ))}
      <button onClick={() => addArrayItem(key, defaultObj)} className="w-full py-2 border-2 border-dashed border-slate-200 rounded-xl text-xs font-bold text-slate-500 hover:border-brand-300 hover:text-brand-600 transition-colors flex items-center justify-center gap-1">
        <Plus size={14} /> Add {title}
      </button>
    </div>
  );

  const Accordion = ({ id, title, children }) => (
    <div className="border border-slate-100 rounded-xl bg-white overflow-hidden shadow-sm">
      <button onClick={() => setExpandedSection(expandedSection === id ? null : id)} className="w-full px-4 py-3 flex justify-between items-center bg-slate-50 hover:bg-slate-100 transition-colors">
        <span className="font-bold text-slate-700 text-sm">{title}</span>
        {expandedSection === id ? <ChevronUp size={16} className="text-slate-500" /> : <ChevronDown size={16} className="text-slate-500" />}
      </button>
      {expandedSection === id && <div className="p-4 space-y-4">{children}</div>}
    </div>
  );

  return (
    <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-300">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
        <div>
          <h2 className="font-display font-extrabold text-2xl text-slate-800">Advanced AI Resume Workspace</h2>
          <p className="text-slate-500 text-sm mt-1">Build comprehensive, modern tech resumes with intelligent reordering.</p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <select value={targetRole} onChange={e => setTargetRole(e.target.value)} className="glass-input text-xs font-bold w-40">
            {ROLES.map(r => <option key={r} value={r}>{r}</option>)}
          </select>
          <div className="flex bg-slate-100 p-1 rounded-xl">
            {['classic', 'modern', 'minimalist'].map(t => (
              <button key={t} onClick={() => setActiveTemplate(t)} className={`px-3 py-1.5 text-xs font-bold rounded-lg transition-all capitalize ${activeTemplate === t ? 'bg-white text-slate-800 shadow-sm' : 'text-slate-500 hover:text-slate-805'}`}>
                {t}
              </button>
            ))}
          </div>
          <button onClick={() => handleExport('pdf')} className="btn-primary py-2 px-4 text-xs font-semibold flex items-center gap-1.5"><Download size={13} /> PDF</button>
          <button onClick={() => handleExport('docx')} className="btn-secondary py-2 px-4 text-xs font-semibold flex items-center gap-1.5"><Download size={13} /> DOCX</button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        
        {/* LEFT: Editor Panels */}
        <div className="space-y-3 max-h-[800px] overflow-y-auto pr-2 custom-scrollbar">
          
          <Accordion id="personalDetails" title="Personal Information">
            <div className="grid grid-cols-2 gap-3">
              <input placeholder="Full Name" value={builderData.personalDetails.name} onChange={e => updatePersonal('name', e.target.value)} className="glass-input text-sm col-span-2" />
              <input placeholder="Email" type="email" value={builderData.personalDetails.email} onChange={e => updatePersonal('email', e.target.value)} className="glass-input text-sm" />
              <input placeholder="Phone" value={builderData.personalDetails.phone} onChange={e => updatePersonal('phone', e.target.value)} className="glass-input text-sm" />
              <input placeholder="LinkedIn URL" value={builderData.personalDetails.linkedin} onChange={e => updatePersonal('linkedin', e.target.value)} className="glass-input text-sm" />
              <input placeholder="GitHub URL" value={builderData.personalDetails.github} onChange={e => updatePersonal('github', e.target.value)} className="glass-input text-sm" />
            </div>
          </Accordion>

          <Accordion id="professionalSummary" title="Professional Summary">
            <textarea rows="4" value={builderData.professionalSummary} onChange={e => setBuilderData(p => ({...p, professionalSummary: e.target.value}))} className="glass-input text-sm w-full" placeholder="Brief summary of your professional background..."></textarea>
          </Accordion>

          <Accordion id="technicalSkills" title="Technical Skills">
            <div className="grid grid-cols-1 gap-3">
              {Object.keys(builderData.technicalSkills).map(cat => (
                <div key={cat}>
                  <label className="text-[10px] font-bold text-slate-500 uppercase">{cat}</label>
                  <input placeholder="Comma separated..." value={builderData.technicalSkills[cat]} onChange={e => updateSkills(cat, e.target.value)} className="glass-input text-sm w-full mt-1" />
                </div>
              ))}
            </div>
          </Accordion>

          <Accordion id="experience" title="Professional Experience">
            {renderArraySection('Experience', 'experience', [
              {name: 'company', label: 'Company Name'}, {name: 'role', label: 'Job Title'}, {name: 'duration', label: 'Duration (e.g. Jan 2021 - Present)'}
            ], {company: '', role: '', duration: '', bullets: ['']})}
          </Accordion>

          <Accordion id="projects" title="Projects">
            {renderArraySection('Project', 'projects', [
              {name: 'name', label: 'Project Name'}, {name: 'techStack', label: 'Tech Stack'}, {name: 'problemSolved', label: 'Problem Solved'}
            ], {name: '', techStack: '', problemSolved: '', bullets: ['']})}
          </Accordion>

          <Accordion id="education" title="Education">
            {renderArraySection('Education', 'education', [
              {name: 'institution', label: 'Institution'}, {name: 'degree', label: 'Degree'}, {name: 'year', label: 'Year'}, {name: 'cgpa', label: 'CGPA'}
            ], {institution: '', degree: '', year: '', cgpa: ''})}
          </Accordion>

          <Accordion id="internships" title="Internships">
             {renderArraySection('Internship', 'internships', [
              {name: 'company', label: 'Company'}, {name: 'role', label: 'Role'}, {name: 'duration', label: 'Duration'}
            ], {company: '', role: '', duration: '', bullets: ['']})}
          </Accordion>
          
          <Accordion id="achievements" title="Achievements">
             <div className="space-y-2">
                {builderData.achievements.map((item, idx) => (
                  <div key={idx} className="flex gap-2">
                    <input value={item} onChange={e => {
                        const arr = [...builderData.achievements]; arr[idx] = e.target.value; setBuilderData(p => ({...p, achievements: arr}));
                    }} className="glass-input text-sm w-full" />
                    <button onClick={() => {
                        const arr = [...builderData.achievements]; arr.splice(idx, 1); setBuilderData(p => ({...p, achievements: arr}));
                    }} className="text-slate-400"><Trash2 size={14}/></button>
                  </div>
                ))}
                <button onClick={() => setBuilderData(p => ({...p, achievements: [...p.achievements, '']}))} className="text-xs text-brand-600 font-bold">+ Add Achievement</button>
             </div>
          </Accordion>

          <Accordion id="languages" title="Languages">
            <input placeholder="e.g. English (Fluent), Spanish (Basic)" value={builderData.languages} onChange={e => setBuilderData(p => ({...p, languages: e.target.value}))} className="glass-input text-sm w-full" />
          </Accordion>

        </div>

        {/* RIGHT: Live Preview */}
        <div className="p-6 bg-white border border-slate-200 shadow-premium rounded-2xl min-h-[800px] font-sans text-xs text-slate-800 relative">
          <div className="absolute top-3 right-3 text-[9px] bg-slate-100 text-slate-400 font-bold px-2 py-0.5 rounded uppercase">{activeTemplate}</div>
          
          <div className={`${activeTemplate === 'classic' ? 'text-center' : 'text-left'} pb-3 mb-4 border-b border-slate-150`}>
            <h4 className={`text-xl font-bold uppercase tracking-tight ${activeTemplate === 'modern' ? 'text-brand-600' : 'text-slate-900'}`}>{builderData.personalDetails.name || 'Your Name'}</h4>
            <p className="text-[10px] text-slate-500 mt-1 font-medium">
              {[builderData.personalDetails.email, builderData.personalDetails.phone, builderData.personalDetails.linkedin, builderData.personalDetails.github].filter(Boolean).join('   |   ')}
            </p>
          </div>

          <div className="space-y-4">
            {builderData.sectionOrder.map(sec => {
              
              if (sec === 'Professional Summary' && builderData.professionalSummary) {
                return (
                  <div key={sec}>
                    <h5 className={`font-bold text-[10px] uppercase mb-1 tracking-wider ${activeTemplate==='modern'?'text-brand-600':'text-slate-800'}`}>{sec}</h5>
                    <div className="w-full h-px bg-slate-200 mb-2"></div>
                    <p className="text-[10px] leading-relaxed text-slate-700 whitespace-pre-wrap">{builderData.professionalSummary}</p>
                  </div>
                );
              }
              
              if (sec === 'Technical Skills' && Object.values(builderData.technicalSkills).some(v => v.trim())) {
                return (
                  <div key={sec}>
                    <h5 className={`font-bold text-[10px] uppercase mb-1 tracking-wider ${activeTemplate==='modern'?'text-brand-600':'text-slate-800'}`}>{sec}</h5>
                    <div className="w-full h-px bg-slate-200 mb-2"></div>
                    <div className="space-y-1">
                      {Object.entries(builderData.technicalSkills).filter(([_, v]) => v.trim()).map(([k, v]) => (
                        <p key={k} className="text-[10px]"><span className="font-bold">{k}:</span> {v}</p>
                      ))}
                    </div>
                  </div>
                );
              }

              if (sec === 'Experience' && builderData.experience.length > 0) {
                return (
                  <div key={sec}>
                    <h5 className={`font-bold text-[10px] uppercase mb-1 tracking-wider ${activeTemplate==='modern'?'text-brand-600':'text-slate-800'}`}>{sec}</h5>
                    <div className="w-full h-px bg-slate-200 mb-2"></div>
                    <div className="space-y-3">
                      {builderData.experience.map((item, i) => (
                        <div key={i}>
                          <div className="flex justify-between items-center font-bold text-[10px]">
                            <span>{item.role} {item.company && `- ${item.company}`}</span>
                            <span className="font-normal italic">{item.duration}</span>
                          </div>
                          {item.bullets.length > 0 && (
                            <ul className="list-disc pl-4 mt-1 space-y-0.5">
                              {item.bullets.filter(b => b.trim()).map((b, idx) => <li key={idx} className="text-[10px] text-slate-700">{b}</li>)}
                            </ul>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                );
              }

              if (sec === 'Projects' && builderData.projects.length > 0) {
                return (
                  <div key={sec}>
                    <h5 className={`font-bold text-[10px] uppercase mb-1 tracking-wider ${activeTemplate==='modern'?'text-brand-600':'text-slate-800'}`}>{sec}</h5>
                    <div className="w-full h-px bg-slate-200 mb-2"></div>
                    <div className="space-y-3">
                      {builderData.projects.map((item, i) => (
                        <div key={i}>
                          <div className="font-bold text-[10px]">
                            <span>{item.name}</span> {item.techStack && <span className="font-normal italic text-slate-500">| {item.techStack}</span>}
                          </div>
                          {item.bullets.length > 0 && (
                            <ul className="list-disc pl-4 mt-1 space-y-0.5">
                              {item.bullets.filter(b => b.trim()).map((b, idx) => <li key={idx} className="text-[10px] text-slate-700">{b}</li>)}
                            </ul>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                );
              }

              if (sec === 'Education' && builderData.education.length > 0) {
                return (
                  <div key={sec}>
                    <h5 className={`font-bold text-[10px] uppercase mb-1 tracking-wider ${activeTemplate==='modern'?'text-brand-600':'text-slate-800'}`}>{sec}</h5>
                    <div className="w-full h-px bg-slate-200 mb-2"></div>
                    <div className="space-y-2">
                      {builderData.education.map((item, i) => (
                        <div key={i} className="flex justify-between items-start text-[10px]">
                          <div>
                            <span className="font-bold">{item.institution}</span>
                            {item.degree && <div>{item.degree} {item.cgpa && `(CGPA: ${item.cgpa})`}</div>}
                          </div>
                          <span className="italic">{item.year}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                );
              }

              if (sec === 'Internships' && builderData.internships.length > 0) {
                return (
                  <div key={sec}>
                    <h5 className={`font-bold text-[10px] uppercase mb-1 tracking-wider ${activeTemplate==='modern'?'text-brand-600':'text-slate-800'}`}>{sec}</h5>
                    <div className="w-full h-px bg-slate-200 mb-2"></div>
                    <div className="space-y-3">
                      {builderData.internships.map((item, i) => (
                        <div key={i}>
                          <div className="flex justify-between items-center font-bold text-[10px]">
                            <span>{item.role} {item.company && `- ${item.company}`}</span>
                            <span className="font-normal italic">{item.duration}</span>
                          </div>
                          {item.bullets.length > 0 && (
                            <ul className="list-disc pl-4 mt-1 space-y-0.5">
                              {item.bullets.filter(b => b.trim()).map((b, idx) => <li key={idx} className="text-[10px] text-slate-700">{b}</li>)}
                            </ul>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                );
              }

              if (sec === 'Achievements' && builderData.achievements.some(a => a.trim())) {
                return (
                  <div key={sec}>
                    <h5 className={`font-bold text-[10px] uppercase mb-1 tracking-wider ${activeTemplate==='modern'?'text-brand-600':'text-slate-800'}`}>{sec}</h5>
                    <div className="w-full h-px bg-slate-200 mb-2"></div>
                    <ul className="list-disc pl-4 space-y-0.5">
                      {builderData.achievements.filter(a => a.trim()).map((a, i) => <li key={i} className="text-[10px] text-slate-700">{a}</li>)}
                    </ul>
                  </div>
                );
              }

              if (sec === 'Languages' && builderData.languages.trim()) {
                return (
                  <div key={sec}>
                    <h5 className={`font-bold text-[10px] uppercase mb-1 tracking-wider ${activeTemplate==='modern'?'text-brand-600':'text-slate-800'}`}>{sec}</h5>
                    <div className="w-full h-px bg-slate-200 mb-2"></div>
                    <p className="text-[10px] text-slate-700">{builderData.languages}</p>
                  </div>
                );
              }

              return null;
            })}
          </div>

        </div>
      </div>
    </div>
  );
}
"""

with open('src/components/ResumeBuilder.jsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Created ResumeBuilder component")
