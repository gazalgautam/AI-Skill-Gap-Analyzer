import re

def update_features():
    with open('src/pages/Features.jsx', 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Add import ResumeBuilder
    if 'import ResumeBuilder' not in content:
        import_stmt = "import ResumeBuilder from '../components/ResumeBuilder';\n"
        # Find the end of imports
        idx = content.rfind('import')
        end_idx = content.find(';', idx) + 1
        content = content[:end_idx] + '\n' + import_stmt + content[end_idx:]

    # 2. Remove builderData state block (approx lines 30-40)
    # Actually, we can just replace the whole builderData declaration
    pattern_builderData = r"  // ----------------- 1\. RESUME BUILDER STATE -----------------[\s\S]*?const \[activeTemplate, setActiveTemplate\] = useState\('classic'\);"
    content = re.sub(pattern_builderData, "  // Resume Builder state moved to ResumeBuilder component", content)

    # Remove aiSuggestions effect and state since it was tied to builderData
    pattern_aiSuggestions = r"  const \[aiSuggestions, setAiSuggestions\] = useState\(\[\]\);[\s\S]*?\}, \[builderData\]\);"
    content = re.sub(pattern_aiSuggestions, "", content)

    # 3. Update grammarText effect which referenced builderData
    pattern_grammarText = r"\} else if \(builderData\?\.experience\) \{\s*setGrammarText\(builderData\.experience\);\s*\}"
    content = re.sub(pattern_grammarText, "}", content)

    # 4. Remove handleExportResume function
    pattern_handleExport = r"  const handleExportResume = async \(format\) => \{[\s\S]*?  \};\n"
    content = re.sub(pattern_handleExport, "", content)

    # 5. Replace the entire JSX block for builder tab
    # It starts with {/* 2. AI RESUME BUILDER */}
    # and ends right before {/* 3. GRAMMAR & LINKEDIN ASSISTANT */}
    start_str = "{/* 2. AI RESUME BUILDER */}"
    end_str = "{/* 3. GRAMMAR & LINKEDIN ASSISTANT */}"
    start_idx = content.find(start_str)
    end_idx = content.find(end_str)

    if start_idx != -1 and end_idx != -1:
        new_jsx = "{/* 2. AI RESUME BUILDER */}\n            {activeTab === 'builder' && <ResumeBuilder data={data} user={user} />}\n\n            "
        content = content[:start_idx] + new_jsx + content[end_idx:]

    with open('src/pages/Features.jsx', 'w', encoding='utf-8') as f:
        f.write(content)
        
if __name__ == '__main__':
    update_features()
