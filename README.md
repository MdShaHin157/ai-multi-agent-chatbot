\# AI Multi-Agent Chatbot



This project is an AI-powered chatbot built using LangChain and Google Gemini.



\## Features



\- AI chat with Gemini

\- PDF document search (RAG)

\- Image text extraction (OCR)

\- Web search tool

\- Conversation memory

\- LangSmith tracing



\## Technologies Used



\- Python

\- LangChain

\- Google Gemini API

\- FAISS Vector Database

\- Streamlit

\- Tesseract OCR



\## Project Structure



ai\_chatbot\_project/

│

├── backend/

│   ├── agents.py

│   ├── rag.py

│   ├── ocr.py

│   └── search.py

│

├── frontend/

│   └── app.py

│

├── data/

│

├── requirements.txt

└── README.md



\## Run the Project



Install dependencies:



pip install -r requirements.txt



Run the chatbot:



streamlit run frontend/app.py

