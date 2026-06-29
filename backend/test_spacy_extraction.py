import json
from nlp_engine import parse_resume_sections

mock_resume = """John Doe
Software Engineer
john.doe@email.com

SUMMARY
Passionate software engineer with 5 years of experience building scalable applications.

EXPERIENCE
Software Engineer at Google
Developed the main search API using Python and C++.
Led a team of 5 engineers to deliver the project on time.

Frontend Developer at Facebook
Created responsive UIs using React and TypeScript.
Optimized the database performance using MongoDB.

EDUCATION
Bachelor of Science in Computer Science
Stanford University

Master of Science in Artificial Intelligence
Massachusetts Institute of Technology
"""

print("Running spaCy NLP Extractor...")
parsed = parse_resume_sections(mock_resume)
print("\n--- Extracted Entities ---")
print(json.dumps(parsed, indent=2))
