AI Legal Advisor – Contract Review with RAG

An AI-powered contract review application that helps users understand legal agreements, summarize important clauses, identify potential risks, and ask questions about uploaded contracts using Retrieval-Augmented Generation (RAG).

Live Application:https://ai-legal-advisor-frontend.onrender.com

Backend API:https://two-ai-legal-advisor.onrender.com

API Documentation: https://two-ai-legal-advisor.onrender.com/docs

1. Project Overview

Reviewing lengthy legal agreements manually can be time-consuming. This project uses AI and RAG to help users understand contract documents more efficiently.

Users can upload PDF or DOCX agreements and receive:
Contract summaries.
Important clause extraction.
Potential risk identification.
AI-powered question answering.
Relevant contract evidence.
Downloadable review reports.

The application uses Google Gemini for AI-powered processing and ChromaDB for vector-based document retrieval.

note: This application provides informational assistance and is not a substitute for professional legal advice.

2. Key Features

Document Upload
Supports PDF and DOCX files.
Extracts text from uploaded agreements.
Processes contract content into smaller clauses.

Contract Summarization
Generates summaries covering important contract information, including:
Parties.
Payment terms.
Contract duration.
Renewal.
Termination.
Liability.
Dispute resolution.

Risk Analysis
Identifies potential contract risks using predefined rules and patterns, including:
Unlimited liability.
Termination without notice.
Automatic renewal.
Payment-related concerns.
Missing important contract sections.

Risk findings are indicators for further review, not definitive legal conclusions.

RAG-Based Question Answering
Converts contract clauses into vector embeddings.
Stores embeddings in ChromaDB.
Retrieves relevant clauses based on user questions.
Uses Google Gemini to generate answers grounded in retrieved contract content.
Provides supporting evidence.
Returns a not-found response when the agreement does not contain sufficient information.

Report Download
Allows users to download a contract review report from the application.

3. Technology Stack

Python 3.12 
FastAPI (BE)
Streamlit (FE)
Google Gemini (llm)
Gemini Embedding (model)
ChromaDB 
document processinns (PyMuPDF, python-docx)
REST API 
Python Virtual Environment 
Render (deployed)
Git and GitHub 

4. System Architecture

                USER
                  |
                  v
          STREAMLIT FRONTEND
                  |
                  v
             FASTAPI
                  |
          DOCUMENT UPLOAD
                  |
                  v
          DOCUMENT PROCESSING
                  |
             TEXT EXTRACTION
                  |
                  v
            CLAUSE SPLITTING
                  |
                  v
          GEMINI EMBEDDINGS
                  |
                  v
              CHROMADB
                  |
          +-------+--------+
          |                |
          v                v
     RISK ANALYSIS    CONTRACT SUMMARY
          |                |
          +-------+--------+
                  |
                  v
             RAG ENGINE
                  |
          USER QUESTION
                  |
                  v
          RELEVANT CLAUSES
                  |
                  v
            GOOGLE GEMINI
                  |
                  v
          ANSWER + EVIDENCE
                  |
                  v
          STREAMLIT FRONTEND


5. Project Folder Structure

AI-Legal-Advisor/
│
├── app/
│   ├── api/
│   │   └── routes.py
│   │
│   ├── core/
│   │
│   ├── database/
│   │   └── vector_store.py
│   │
│   ├── schemas/
│   │
│   ├── services/
│   │   ├── document_loader.py
│   │   ├── clause_splitter.py
│   │   ├── contract_processor.py
│   │   ├── llm_service.py
│   │   ├── pii_masker.py
│   │   ├── rag_service.py
│   │   ├── risk_analyzer.py
│   │   └── contract_summarizer.py
│   │
│   └── main.py
│
├── data/
│   ├── uploads/
│   ├── sample_agreements/
│   ├── processed/
│   └── chroma_db/
│
├── docs/
├── reports/
├── scripts/
├── tests/
│
├── streamlit_app.py
├── requirements.txt
├── requirements-frontend.txt
├── .gitignore
├── .env
└── README.md

6. Installation and Setup

Prerequisites

Python 3.12
 Git
 VS Code
Google Gemini API key

7.Clone the Repository

git clone https://github.com/logeshwaranb-dev/2.-AI-Legal-Advisor.git

8.Open the Project

cd 2.-AI-Legal-Advisor

9.Create a Virtual Environment

python -m venv venv312

10.Activate the Environment

Windows PowerShell: .\venv312\Scripts\Activate.ps1

11.Install Backend Dependencies

pip install -r requirements.txt

12.Install Frontend Dependencies

pip install -r requirements-frontend.txt

13.Configure Environment Variables

Create a `.env` file in the project root:

GEMINI_API_KEY=your_gemini_api_key (your api key )
GEMINI_MODEL=gemini-3.5-flash-lite
LLM_MODE=gemini

14.Run the Application Locally (Run the backend and frontend in two separate terminals)

15.Backend commend line :

cd E:\AI-Legal-Advisor
.\venv312\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload


16.Backend URL: http://127.0.0.1:8000

17.API documentation: http://127.0.0.1:8000/docs

18.Frontend commend line :

cd E:\AI-Legal-Advisor
.\venv312\Scripts\Activate.ps1
python -m streamlit run streamlit_app.py

19.Frontend URL: http://localhost:8501

20.API Endpoints

Upload Contract (POST /contracts/upload)

Uploads and processes a PDF or DOCX agreement.

Expected input: Contract file

21.Processing includes:
>>Text extraction.
>>Clause splitting.
>>Vector storage.
>>Contract summarization.
>>Risk analysis.

22.Ask Questions (POST /contracts/ask)

Example request:

{
  "filename": "Software Services Agreement.docx",
  "question": "What is the payment amount?",
  "top_k": 3
}

The API retrieves relevant contract clauses and generates an answer with supporting evidence.

23.RAG Workflow
The Retrieval-Augmented Generation workflow follows these steps:

1. Upload the agreement.
2. Extract document text.
3. Split text into clauses.
4. Generate embeddings.
5. Store embeddings in ChromaDB.
6. Receive a user question.
7. Convert the question into an embedding.
8. Retrieve relevant clauses.
9. Pass retrieved evidence to Google Gemini.
10. Generate an answer grounded in the contract.

24.>>>>>>>>>>>.Testing
Run the automated tests:pytest -v
>>>>>>>>>>>
The project has previously recorded 41 passing tests. Run the suite again after making changes to verify the current version.

25.Deployment – Render

The project is deployed as two separate Render web services.

26.Backend Service

>> Service: ai-legal-advisor

27.Build command:

pip install -r requirements.txt

Start command: unicorn app.main:app --host 0.0.0.0 --port $PORT

28.Frontend Service

Service: `ai-legal-advisor-frontend`

29.Build command: pip install -r requirements-frontend.txt

30.Start command: streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port $PORT

30.Environment variable: API_BASE_URL=https://two-ai-legal-advisor.onrender.com


31.Live Links
Frontend : https://ai-legal-advisor-frontend.onrender.com 
Backend : https://two-ai-legal-advisor.onrender.com 
API Docs : https://two-ai-legal-advisor.onrender.com/docs 

32.GitHub Workflow

Check modified files : git status

Add project changes: git add .

Commit changes: git commit -m "Update AI Legal Advisor project"

Push to GitHub: git push origin main


If Render Auto-Deploy is enabled, pushing to the main branch triggers deployment.

##>>>Before pushing, verify that `.env`, API keys, uploaded contracts, and local database files are excluded from Git.

33.Security and Limitations

This is a prototype and should not yet be treated as a production-grade legal platform.

34.Current limitations include:

1.No complete user authentication and document-level access control.
2.Local ChromaDB and uploaded-file storage may not persist across Render restarts or deployments.
3.Risk detection uses predefined rules and may miss complex legal issues.
4.AI-generated responses can be inaccurate or incomplete.
5.Render free services may sleep when inactive.

Do not upload confidential or sensitive legal agreements to the publicly deployed application until appropriate authentication, access controls, persistent storage, encryption, and privacy protections are implemented.


