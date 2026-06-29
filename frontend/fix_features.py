def fix_features():
    with open('src/pages/Features.jsx', 'r', encoding='utf-8') as f:
        lines = f.readlines()

    start_idx = -1
    end_idx = -1

    for i, line in enumerate(lines):
        if "{/* 2. AI RESUME BUILDER */}" in line:
            start_idx = i
        if "{/* 3. ATS SCORE CHECKER */}" in line:
            end_idx = i
            break

    if start_idx != -1 and end_idx != -1:
        # We need to replace everything from start_idx to end_idx - 1
        new_jsx = "            {/* 2. AI RESUME BUILDER */}\n            {activeTab === 'builder' && <ResumeBuilder data={data} user={user} />}\n\n"
        
        lines = lines[:start_idx] + [new_jsx] + lines[end_idx:]
        
        with open('src/pages/Features.jsx', 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print("Replaced builder block successfully!")
    else:
        print(f"Could not find indices: {start_idx}, {end_idx}")

if __name__ == '__main__':
    fix_features()
