---
title: RAG PDF Chatbot
emoji: 📚
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 4.0.0
app_file: ragpdf.py
pinned: false
license: mit
---

# RAG PDF Chatbot

An AI-powered PDF question-answering system using Retrieval Augmented Generation (RAG) with OpenAI's GPT models and FAISS vector search.

## Features

- 📄 **PDF Processing**: Upload and process PDF documents
- 🔍 **Semantic Search**: Uses FAISS for efficient document retrieval
- 💬 **Question Answering**: Ask questions about your PDF documents
- 🔐 **Secure API Key**: Enter your OpenAI API key securely (session-only, not stored)
- 📖 **Source Citations**: View page numbers and content snippets for answers

## How to Use

1. **Enter Your API Key**: 
   - Get your OpenAI API key from [OpenAI Platform](https://platform.openai.com/api-keys)
   - Enter it in the "OpenAI API Key" field (it's stored in session memory only)

2. **Upload a PDF**:
   - Click "Upload PDF" and select your PDF file
   - Click "Process PDF" to create the searchable index

3. **Ask Questions**:
   - Type your question in the text box
   - Click "Get Answer" to receive an AI-generated response based on your PDF

## Privacy & Security

- Your API key is stored in session memory only and is cleared when you close the app
- PDF files are processed in memory and not permanently stored
- All processing happens in your browser session

## Requirements

- OpenAI API key (get one at https://platform.openai.com/api-keys)
- PDF file to upload

## Technical Details

- **Framework**: Gradio
- **LLM**: OpenAI GPT-3.5-turbo
- **Embeddings**: OpenAI Embeddings
- **Vector Store**: FAISS
- **Text Processing**: LangChain with RecursiveCharacterTextSplitter

## License

MIT License
