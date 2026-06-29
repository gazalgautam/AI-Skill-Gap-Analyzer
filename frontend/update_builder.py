import re
import os

def update_resume_builder():
    file_path = 'src/components/ResumeBuilder.jsx'
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update personalDetails state
    content = content.replace(
        "personalDetails: { name: '', email: '', phone: '', linkedin: '', github: '' },",
        "personalDetails: { name: '', email: '', phone: '', linkedin: '', github: '', portfolio: '', address: '' },"
    )

    # 2. Remove the auto-populate useEffect
    # We'll use regex to remove the useEffect block that depends on [data, user]
    content = re.sub(
        r"// Auto-populate when data changes\s*useEffect\(\(\) => \{[\s\S]*?\}, \[data, user\]\);",
        "",
        content
    )

    # 3. Add state for AI suggestions
    # Find activeTemplate state to insert near it
    suggestion_state = """
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [suggestions, setSuggestions] = useState(null);
  const [isGeneratingSuggestions, setIsGeneratingSuggestions] = useState(false);

  const generateSuggestions = async () => {
    setIsGeneratingSuggestions(true);
    setShowSuggestions(true);
    try {
      const response = await fetch('http://localhost:5000/api/generate-resume-suggestions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target_role: targetRole, resume_text: data?.resume_text || '' })
      });
      if (response.ok) {
        const result = await response.json();
        setSuggestions(result);
      } else {
        alert("Failed to generate suggestions.");
      }
    } catch (err) {
      console.error(err);
      alert("Error generating suggestions.");
    } finally {
      setIsGeneratingSuggestions(false);
    }
  };
"""
    content = content.replace(
        "const [targetRole, setTargetRole] = useState('Software Engineer');",
        f"const [targetRole, setTargetRole] = useState('Software Engineer');\n{suggestion_state}"
    )

    # 4. Update the "Add Bullet" placeholder in renderArraySection
    content = content.replace(
        'placeholder="e.g. Increased performance by 40%..."',
        'placeholder="Enter achievement bullet point"'
    )

    # 5. Update the Personal Details fields
    personal_ui_old = """          <Accordion id="personalDetails" title="Personal Information">
            <div className="grid grid-cols-2 gap-3">
              <input placeholder="Full Name" value={builderData.personalDetails.name} onChange={e => updatePersonal('name', e.target.value)} className="glass-input text-sm col-span-2" />
              <input placeholder="Email" value={builderData.personalDetails.email} onChange={e => updatePersonal('email', e.target.value)} className="glass-input text-sm" />
              <input placeholder="Phone" value={builderData.personalDetails.phone} onChange={e => updatePersonal('phone', e.target.value)} className="glass-input text-sm" />
              <input placeholder="LinkedIn URL" value={builderData.personalDetails.linkedin} onChange={e => updatePersonal('linkedin', e.target.value)} className="glass-input text-sm" />
              <input placeholder="GitHub URL" value={builderData.personalDetails.github} onChange={e => updatePersonal('github', e.target.value)} className="glass-input text-sm" />
            </div>
          </Accordion>"""
    
    personal_ui_new = """          <Accordion id="personalDetails" title="Personal Information">
            <div className="grid grid-cols-2 gap-3">
              <input placeholder="Enter your full name" value={builderData.personalDetails.name} onChange={e => updatePersonal('name', e.target.value)} className="glass-input text-sm col-span-2" />
              <input placeholder="Enter your email address" value={builderData.personalDetails.email} onChange={e => updatePersonal('email', e.target.value)} className="glass-input text-sm" />
              <input placeholder="Enter your phone number" value={builderData.personalDetails.phone} onChange={e => updatePersonal('phone', e.target.value)} className="glass-input text-sm" />
              <input placeholder="Enter your LinkedIn URL" value={builderData.personalDetails.linkedin} onChange={e => updatePersonal('linkedin', e.target.value)} className="glass-input text-sm" />
              <input placeholder="Enter your GitHub URL" value={builderData.personalDetails.github} onChange={e => updatePersonal('github', e.target.value)} className="glass-input text-sm" />
              <input placeholder="Enter your Portfolio Website" value={builderData.personalDetails.portfolio} onChange={e => updatePersonal('portfolio', e.target.value)} className="glass-input text-sm" />
              <input placeholder="Enter your Address / Location" value={builderData.personalDetails.address} onChange={e => updatePersonal('address', e.target.value)} className="glass-input text-sm" />
            </div>
          </Accordion>"""
    content = content.replace(personal_ui_old, personal_ui_new)

    # Also update Professional Summary placeholder
    content = content.replace(
        '<textarea rows={4} placeholder="Summary..."',
        '<textarea rows={4} placeholder="Enter your professional summary"'
    )

    # 6. Add "Generate AI Suggestions" button at the top
    top_header_old = """      {/* HEADER CONTROLS */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-4 glass-panel mb-6">
        <div>
          <h2 className="text-xl font-display font-extrabold text-slate-800">Resume Workspace</h2>
          <p className="text-xs text-slate-500 font-medium">Auto-populates from AI analysis</p>
        </div>"""
    
    top_header_new = """      {/* HEADER CONTROLS */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-4 glass-panel mb-6">
        <div>
          <h2 className="text-xl font-display font-extrabold text-slate-800 flex items-center gap-2">Resume Workspace</h2>
          <p className="text-xs text-slate-500 font-medium">Build a professional template from scratch</p>
        </div>
        <button onClick={generateSuggestions} className="btn-secondary py-2 px-4 text-sm flex items-center gap-2 bg-indigo-50 text-indigo-600 border border-indigo-200 hover:bg-indigo-100 transition-colors shadow-sm">
          <Brain size={16} /> Generate AI Suggestions
        </button>"""
    content = content.replace(top_header_old, top_header_new)

    # 7. Add Suggestions Side Panel inside the Left Column
    # We'll inject it just inside the Left Column
    left_col_marker = "{/* LEFT COLUMN: Input Forms (2/3 width) */}\n        <div className=\"lg:w-2/3 space-y-4 max-h-[800px] overflow-y-auto pr-2 pb-20 custom-scrollbar\">\n"
    
    suggestions_panel = """
          {/* AI SUGGESTIONS PANEL */}
          {showSuggestions && (
            <div className="bg-indigo-50/50 border border-indigo-100 rounded-2xl p-5 mb-4 animate-in slide-in-from-top-4 relative">
              <button onClick={() => setShowSuggestions(false)} className="absolute top-4 right-4 text-indigo-400 hover:text-indigo-600">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M18 6L6 18M6 6l12 12"/></svg>
              </button>
              <h3 className="font-display font-bold text-indigo-900 flex items-center gap-2 mb-4">
                <Brain size={18} className="text-indigo-500" /> AI Content Suggestions
              </h3>
              
              {isGeneratingSuggestions ? (
                <div className="flex flex-col items-center justify-center py-6">
                  <div className="w-6 h-6 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin mb-2"></div>
                  <p className="text-xs text-indigo-600 font-medium">Generating tailored content...</p>
                </div>
              ) : suggestions ? (
                <div className="space-y-5 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
                  {/* Summary */}
                  <div className="space-y-2">
                    <h4 className="text-xs font-bold text-indigo-800 uppercase tracking-wider">Professional Summary</h4>
                    <div className="space-y-2">
                      {suggestions.summary?.map((s, i) => (
                        <div key={i} className="bg-white p-3 rounded-xl border border-indigo-50 text-sm text-slate-700 hover:border-indigo-200 cursor-text select-text transition-colors">
                          {s}
                        </div>
                      ))}
                    </div>
                  </div>
                  
                  {/* Projects */}
                  <div className="space-y-2">
                    <h4 className="text-xs font-bold text-indigo-800 uppercase tracking-wider">Project Bullet Points</h4>
                    <ul className="space-y-1 bg-white p-3 rounded-xl border border-indigo-50 text-sm text-slate-700">
                      {suggestions.projects?.map((p, i) => (
                        <li key={i} className="flex gap-2"><span className="text-indigo-400">•</span> <span className="select-text">{p}</span></li>
                      ))}
                    </ul>
                  </div>

                  {/* Achievements */}
                  <div className="space-y-2">
                    <h4 className="text-xs font-bold text-indigo-800 uppercase tracking-wider">Achievement Statements</h4>
                    <ul className="space-y-1 bg-white p-3 rounded-xl border border-indigo-50 text-sm text-slate-700">
                      {suggestions.achievements?.map((a, i) => (
                        <li key={i} className="flex gap-2"><span className="text-indigo-400">•</span> <span className="select-text">{a}</span></li>
                      ))}
                    </ul>
                  </div>
                  
                  {/* Skills */}
                  <div className="space-y-2">
                    <h4 className="text-xs font-bold text-indigo-800 uppercase tracking-wider">Skills Categories</h4>
                    <div className="bg-white p-3 rounded-xl border border-indigo-50 grid grid-cols-2 gap-3 text-xs">
                      {Object.entries(suggestions.skills || {}).map(([cat, skills]) => (
                        <div key={cat}>
                          <span className="font-semibold text-slate-700">{cat}:</span> <span className="text-slate-600 select-text">{skills}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-indigo-600">Click generate to view suggestions.</p>
              )}
            </div>
          )}
"""
    content = content.replace(left_col_marker, left_col_marker + suggestions_panel)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
        
if __name__ == '__main__':
    update_resume_builder()
