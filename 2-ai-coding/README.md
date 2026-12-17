# 2-ai-coding

# Day 3 – AI-Powered Invoice & Email Data Extraction

## Project Overview

This project is an AI-powered data extraction application built using **Python, Streamlit, and Groq LLM**.

It allows users to paste unstructured or messy invoice/email text and automatically extracts important information such as:

- Name – Person or business name
- Date – Invoice date
- Amount – Total invoice amount
- Category – Expense category

The extracted information is displayed in a structured JSON format, making unorganized text easier to understand and process.

## Features

- **Text Input:** Paste messy invoice or email content.
- **AI-Powered Extraction:** Uses Groq LLM to identify important information.
- **JSON Output:** Displays extracted details in structured JSON format.
- **Error Handling:** Retries extraction up to 3 times if invalid JSON is returned.
- **Extraction Logging:** Saves extraction results and validation status in `day3.md`.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web application interface |
| Groq API | AI-powered text extraction |
| GPT-OSS-120B | Language model for information extraction |
| JSON | Structured data representation |
| VS Code | Development environment |

## Project Structure

```text
2-ai-coding/
│
├── file_extractions.py   # Main Python application
├── day3.md               # Extraction results and logs
├── README.md             # Project documentation
└── requirements.txt      # Project dependencies
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd 2-ai-coding
```

### 3. Install Dependencies

```bash
pip install streamlit groq
```

### 4. Configure Groq API Key

Get an API key from the Groq platform:

https://console.groq.com/

For security, store the API key as an environment variable instead of writing it directly in your Python source code.

For example, in your Python application:

```python
import os
from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
```

### 5. Run the Application

```bash
streamlit run file_extractions.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

## How It Works

1. The user opens the Streamlit application.
2. The user pastes unstructured invoice or email text.
3. The application sends the input text to the Groq API.
4. The AI model extracts the required information.
5. The response is converted into JSON format.
6. If JSON parsing fails, the application retries up to three times.
7. The extracted information is displayed on the screen.
8. The extraction attempt is recorded in `day3.md`.

## Sample Input

```text
TECHZONE ELECTRONICS
Invoice No: TZ-202
Date: 01-12-2026
Total Amount: Rs. 4248
Category: Electronics
```

## Sample Output

```json
[
  {
    "name": "TECHZONE ELECTRONICS",
    "date": "01-12-2026",
    "amount": 4248,
    "category": "Electronics"
  }
]
```

## Error Handling

The application attempts to generate valid JSON up to three times.

- If valid JSON is received, the extracted information is displayed.
- If invalid JSON is received, another attempt is made.
- If all attempts fail, an error message is displayed.

## Learning Outcomes

- Understanding Large Language Models (LLMs).
- Integrating the Groq API with Python.
- Building interactive applications using Streamlit.
- Extracting structured information from unstructured text.
- Working with JSON parsing and error handling.
- Implementing retry mechanisms for AI responses.
- Recording application results using file handling.

## Conclusion

This project demonstrates how AI and Large Language Models can simplify data extraction from unstructured invoices and emails. By combining Groq LLM with Streamlit, users can convert messy text into structured JSON data quickly and efficiently.

---

**Project:** AI-Powered Invoice & Email Data Extraction  
**Day:** 3  
**Category:** AI Coding / Prompt Engineering  
**Language:** Python
