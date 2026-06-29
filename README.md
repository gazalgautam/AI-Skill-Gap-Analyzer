# SkillBridge AI 🚀
### Premium AI Resume Intelligence & Career Milestones Platform

SkillBridge AI is a state-of-the-art career analysis, resume scoring, and customized visual roadmap compiler. Formulated with a luxury light SaaS design aesthetic inspired by Apple, Stripe, and Linear, it delivers an unforgettable experience for both candidates and evaluators.

---

## 🏗️ Project Architecture & Tech Stack

SkillBridge AI is built with a highly robust, decoupled, full-stack architecture:

- **Frontend Core**: React.js + Vite (ultra-fast builds, hot reloading)
- **Styling**: Tailwind CSS (preconfigured variables, typography tokens) + Custom Glassmorphism Panels & Animations (Framer Motion)
- **Visual Analytics**: Interactive Radar Charts & Progression meters compiled with Chart.js (`react-chartjs-2`)
- **Backend Core**: Python Flask + REST API Blueprints
- **Database Layer**: SQLite + SQLAlchemy ORM (zero-config, portable single-file database)
- **Explainable NLP Core**: lemmatization tokenization (`spaCy` `en_core_web_sm`) + Regex Phrase compilers (100% transparent and viva-friendly)
- **Report Compilers**: ReportLab (dynamic PDF generator) + python-docx (Microsoft Word template writer)

---

## 📁 Repository Directory Structure

```txt
AI skill Gap Analyzer/
├── backend/
│   ├── app.py                # Main Flask application & REST APIs
│   ├── database.py           # SQLAlchemy SQLite tables (9 models)
│   ├── nlp_engine.py         # Explainable AI, grammar, and roadmap calculators
│   ├── doc_generator.py      # PDF / DOCX compiler exporters
│   ├── requirements.txt      # Python dependencies list
│   └── skillbridge.db        # Automatically created SQLite database
├── frontend/
│   ├── package.json          # React node package definitions
│   ├── vite.config.js        # Vite compiler settings
│   ├── tailwind.config.js    # Tailwind layout variables & fonts
│   ├── index.html            # Core entry point (SEO optimized)
│   └── src/
│       ├── main.jsx          # React pipeline binder
│       ├── App.jsx           # Global state manager & routers
│       ├── index.css         # Styling system & glassmorphism variables
│       ├── components/       # Shared UI layouts (Navbar, Footer, AuthModal)
│       └── pages/            # View managers (Home, Features Dashboard)
└── README.md                 # Project handbook & Viva guide
```

---

## ⚡ Setup & Launch Instructions (Windows)

Follow these simple steps to launch both services concurrently:

### 1. Launch Backend API Server (Port 5000)
Open your terminal (PowerShell or Command Prompt) and run:
```bash
# Navigate to backend folder
cd "c:/Users/vikra/Desktop/AI skill Gap Analyzer/backend"

# (Optional) Create python virtual environment
python -m venv venv
venv\Scripts\activate

# Install required packages
pip install -r requirements.txt

# Download the spaCy NLP small English parser
python -m spacy download en_core_web_sm

# Launch server
python app.py
```
> [!NOTE]
> The database (`skillbridge.db`) will be automatically created and pre-seeded with 6 major career roles and 30+ default skills upon initial launch!

### 2. Launch React Frontend (Port 5173)
Open a **second** terminal window and run:
```bash
# Navigate to frontend folder
cd "c:/Users/vikra/Desktop/AI skill Gap Analyzer/frontend"

# Launch in local development mode
npm run dev
```

Open your browser and navigate to: **`http://localhost:5173`** to interact with the platform!

---

## 🧠 Explainable AI Processing Logic (For Project Viva)

External examiners often reject complex deep learning models because they are black boxes. SkillBridge AI utilizes a **100% transparent and explainable NLP pipeline**:

1. **Information Extraction**: We use `spaCy`'s tokenizer to clean resume documents into clean word arrays, stripping bullet points and syntax errors.
2. **Taxonomy Matching**: A predefined Skill Dictionary is compiled. The engine runs regex patterns mapping synonyms (e.g., matching "JS", "ES6", or "Javascript" as the core skill: **JavaScript**).
3. **Role Comparison**: The target career expectations are fetched from the database, and the skill match percentage is calculated mathematically:
   $$\text{Match \%} = \frac{\text{Skills Present}}{\text{Total Required Skills}} \times 100$$
4. **Rule-Based Roadmap**: Missing skills are sorted chronologically into three phases (Languages -> Frameworks & Databases -> Cloud/DevOps). Highly specific portfolio projects are recommended for each phase based on local rules.

---

## 🎓 Ultimate Project Viva Q&A Script

Study these answers to score top grades during your practical review:

### Q1: What is the main problem your project solves?
* **Answer**: Students learn academic coding but struggle to identify exactly what tech stacks companies expect for specific roles. SkillBridge AI acts as an intelligent career parser that isolates exact skill gaps, scores resume compatibility, and charts an actionable step-by-step roadmap to bridge those gaps.

### Q2: Why did you choose SQLite over MySQL?
* **Answer**: SQLite is a serverless, zero-configuration database that stores relational data inside a single portable file (`skillbridge.db`). This makes it highly lightweight, extremely easy to back up, and ideal for offline vivas and quick demonstrations, while still supporting standard SQL queries and full foreign-key constraints.

### Q3: How is your AI NLP engine implemented? Is it a black box?
* **Answer**: No, it is highly explainable! We combine `spaCy` tokenization (for robust text lemmatization) with deterministic Regex dictionary patterns. By matching resume keywords against a curated, database-backed industry taxonomy, we ensure 100% transparency. Every score, roadmap node, and grammar suggestion can be traced directly to an explicit matching rule.

### Q4: How does the dynamic report exporter compile files?
* **Answer**: The backend implements `ReportLab` to structure custom PDF pages (defining titles, tables, page constraints, and grid coordinates) on the fly, and utilizes `python-docx` to write standard editable XML documents for Microsoft Word, delivering complete, download-ready summaries without static templates.
