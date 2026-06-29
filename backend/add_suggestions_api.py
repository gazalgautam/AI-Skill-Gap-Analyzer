import re
import os

def update_backend():
    file_path = 'app.py'
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # The AI suggestions logic
    api_endpoint = '''
@app.route('/api/generate-resume-suggestions', methods=['POST'])
def generate_resume_suggestions():
    data = request.json
    target_role = data.get('target_role', 'Software Engineer')
    resume_text = data.get('resume_text', '')
    
    try:
        from core.gemini_service import gemini_manager
        
        prompt = f"""
        You are an expert ATS-optimized resume writer and career coach.
        The user is applying for a '{target_role}' role.
        Generate structured resume suggestions for this role.
        Do NOT include generic placeholders like "John Doe" or "[Company Name]". Use realistic, impressive examples.
        
        Context about the user (if any):
        {resume_text[:2000] if resume_text else 'No context provided. Generate highly effective generic examples for the role.'}
        
        Return ONLY a JSON object with this exact structure:
        {{
            "summary": [
                "3 different professional summary options (2-3 sentences each)"
            ],
            "projects": [
                "5 impressive project bullet points containing quantifiable metrics (e.g., 'Engineered a scalable REST API using Node.js, reducing latency by 40%...')"
            ],
            "skills": {{
                "Languages": "e.g., Python, JavaScript, SQL",
                "Frameworks/Tools": "e.g., React, Node.js, Docker",
                "Core Concepts": "e.g., System Design, Agile, TDD"
            }},
            "achievements": [
                "3 impressive achievement statements"
            ]
        }}
        """
        response_text = gemini_manager.generate_content(prompt)
        
        # Clean markdown formatting if present
        if response_text.startswith("```json"):
            response_text = response_text[7:-3]
        elif response_text.startswith("```"):
            response_text = response_text[3:-3]
            
        import json
        suggestions = json.loads(response_text)
        return jsonify(suggestions), 200
    except Exception as e:
        logger.error(f"Error generating suggestions: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500
'''

    # Insert it before @app.route('/api/export-resume', methods=['POST'])
    if '/api/generate-resume-suggestions' not in content:
        target = "@app.route('/api/export-resume', methods=['POST'])"
        content = content.replace(target, api_endpoint + '\n' + target)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == '__main__':
    update_backend()
