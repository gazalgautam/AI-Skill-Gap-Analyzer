import re

def fix_features():
    with open('src/pages/Features.jsx', 'r', encoding='utf-8') as f:
        content = f.read()

    # Wrap tabs with ErrorBoundary
    # Replace the {activeTab === 'something' && ( with {activeTab === 'something' && ( <ErrorBoundary>
    # We will do this manually for the main activeTab contents
    
    # Also fix undefined accesses using safe fallback arrays/objects
    
    # Fix ATS Checker
    content = content.replace('data.ats_results.ats_score', '(data?.ats_results?.ats_score || 0)')
    content = content.replace('data.ats_results.section_completeness', '(data?.ats_results?.section_completeness || {})')
    content = content.replace('data.ats_results.improvement_suggestions.map', '(data?.ats_results?.improvement_suggestions || []).map')

    # Fix Roadmap
    content = content.replace('data.roadmap_nodes.map', '(data?.roadmap_nodes || []).map')

    # Fix LinkedIn
    content = content.replace('const [linkedinAnalysis, setLinkedinAnalysis] = useState(data?.linkedin_results || null);', 'const [linkedinAnalysis, setLinkedinAnalysis] = useState(data?.linkedin_results || {profile_strength:0, headline_quality:"", recruiter_friendliness:0, keyword_search_indexing:0, about_suggestions:"", completeness_checklist:[], skills_optimization:[]});')

    # Also remove any setBuilderData calls from the grammar assistant to prevent ReferenceError
    content = re.sub(r'setBuilderData\(prev => \(\{[\s\S]*?\}\)\);', '', content)
    
    with open('src/pages/Features.jsx', 'w', encoding='utf-8') as f:
        f.write(content)

    print("Patched Features.jsx to handle old analysis data and remove setBuilderData.")

if __name__ == '__main__':
    fix_features()
