# Document Summarizer

A GenAI-powered document summarization app using AWS Bedrock Converse API and Streamlit.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure AWS credentials (choose one):
   - Set environment variables in `.env` file (copy from `.env.example`)
   - Use AWS CLI: `aws configure`
   - Use IAM role (for EC2/Lambda)

3. Ensure your AWS account has access to Bedrock models (Claude 3)

## Run

```bash
streamlit run app.py
```

## Features

- Upload PDF documents for summarization
- Custom prompts for targeted summaries
- Multiple Claude model options
- Download summaries as text files

## AWS Permissions Required

Your IAM user/role needs `bedrock:InvokeModel` permission for the Bedrock runtime.
