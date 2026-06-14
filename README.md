# AI Support Email Analysis System 🤖✉️

Welcome to the **AI Support Email Analysis System**! This project is an automated AI "Support Desk" built completely in Python. It is designed to act like a 24/7 human IT support agent.

If you are a beginner who only knows a little bit of Python, don't worry! This document will explain **exactly** how everything works, the concepts behind the AI, and what every single file in this project does.

---

## 🏗️ How It Works (The Architecture)

Imagine an invisible robot sitting at a computer. This system follows 6 logical steps every time it runs:

1. **Reading Emails (IMAP):** The system connects to a real Gmail inbox and pulls down unread emails.
2. **The Spam Filter:** Before waking up the AI, it checks if the email is a marketing newsletter or a "no-reply" email. If it is, it throws it in a "Promotional" pile.
3. **The AI Brain (Ollama):** It hands the real emails to a local, private Artificial Intelligence (an LLM). The AI reads the email and acts like a detective to extract key details (Product Name, Priority, Issue).
4. **The Knowledge Base (RAG):** The AI searches through a local database of PDF manuals and technical documents to find the exact instructions needed to solve the customer's problem.
5. **Drafting & Sending (SMTP):** The AI writes a professional, friendly response email containing the technical solution, and instantly fires it back to the customer.
6. **Logging (Excel & SQLite):** It creates a record of everything it did. It dynamically creates an Excel tab for the specific product (e.g., "CODESYS HMI") and logs the ticket there.

---

## 🧠 Core Concepts Explained Simply

### 1. What is an LLM? (Large Language Model)
An LLM is the core "brain" of this system (like ChatGPT). We use a local AI engine called **Ollama** running a model called `phi3`. Because we run it locally, no customer data is ever sent to the internet!

**How does it give the "exact answer" instead of rambling?**
We use a technique called **Prompt Engineering**. Instead of just saying "Read this email", we pass the AI a strict template:
> *"You are an expert support analyst. Read this email and return a JSON dictionary with exactly these keys: 'company_name', 'product', 'requirement', 'priority', 'email_type'. Do not say anything else."*

Because we strictly instruct the AI to only output machine-readable JSON data, the Python script can perfectly understand the AI's thoughts and use them to trigger the next steps.

### 2. What is RAG? (Retrieval-Augmented Generation)
AI models are smart, but they don't know the specific manuals for *your* company's products. RAG is the solution.
- We take all your company's PDF manuals and slice them into paragraphs.
- We use an AI to convert those paragraphs into **numbers** (called Embeddings) and save them in a Vector Database (**ChromaDB**).
- When a customer emails an issue, the system converts their issue into numbers, does math to find the most mathematically similar paragraph from the manuals, and hands that paragraph to the AI to write the final email!

### 3. What are IMAP and SMTP?
- **IMAP:** The internet protocol used for *Reading* emails from a server.
- **SMTP:** The internet protocol used for *Sending* emails out to the world.

---

## 📂 Directory Structure & File Breakdown

Here is every single file in the project and what it does:

```text
C:\AI Support Email Analysis system\
│
├── config/                         # Settings and Configurations
│   ├── config.yaml                 # The master settings file (Email passwords, AI settings)
│   └── response_templates.yaml     # The templates the AI uses to format the final email reply
│
├── data/                           # Storage (Where the data lives)
│   ├── chroma_db/                  # The invisible Vector Database for the Knowledge Base
│   ├── support_docs/               # Put your company PDF/Text manuals in here!
│   ├── emails.db                   # A SQLite database backup of all processed emails
│   └── tracking.xlsx               # The beautiful Excel spreadsheet where tickets are logged
│
├── src/                            # Source Code (The actual Python scripts)
│   ├── main.py                     # The BOSS file. You run this file to start the entire pipeline.
│   │
│   ├── email_parser/               # Everything related to reading emails
│   │   ├── email_processor.py      # Cleans up messy email text and checks for empty bodies
│   │   ├── email_reader.py         # Used for reading fake/test JSON emails (Offline mode)
│   │   └── imap_reader.py          # The script that logs into Gmail to download real emails
│   │
│   ├── excel/                      # Everything related to Excel
│   │   └── excel_manager.py        # Uses 'openpyxl' to dynamically create tabs and write rows
│   │
│   ├── llm/                        # Everything related to the AI Brain
│   │   └── ollama_client.py        # The script that talks to the Ollama server to extract data
│   │
│   ├── rag/                        # Everything related to the Knowledge Base
│   │   ├── document_loader.py      # Reads the PDFs in the support_docs folder
│   │   ├── knowledge_base.py       # Slices the PDFs and saves them into ChromaDB
│   │   └── retriever.py            # Searches ChromaDB to find answers
│   │
│   ├── response/                   # Everything related to replying
│   │   ├── email_composer.py       # Combines the AI's solution with the YAML email templates
│   │   └── email_sender.py         # Logs into Gmail SMTP and actually fires off the email
│   │
│   └── utils/                      # Helper scripts
│       ├── config_loader.py        # Helps Python read the config.yaml file
│       ├── database.py             # Manages saving backups to SQLite
│       ├── exceptions.py           # Custom error messages
│       ├── logger.py               # Prints the colored text to your terminal screen
│       └── state_manager.py        # Remembers which emails it already processed so it doesn't double-reply
│
├── .env                            # Hidden file containing your App Passwords securely
├── LICENSE                         # MIT License file
├── README.md                       # This file!
└── requirements.txt                # List of Python libraries needed to run the project
```

---

## 🚀 How to Run the System

1. **Activate the Virtual Environment:**
   A virtual environment is a contained bubble for Python so libraries don't mess up your computer.
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

2. **Start the AI Engine:**
   Ensure Ollama is running in the background on your computer.

3. **Run the Pipeline:**
   Execute the "Boss" script to trigger the entire 6-step architecture!
   ```powershell
   python src/main.py
   ```

## 📜 License
This project is licensed under the MIT License. See the `LICENSE` file for details.
