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

### How RAG Works (No Learning)

This application uses **Retrieval Augmented Generation (RAG)**, which means:

1. **PDF Processing (Local Only)**: When you upload a PDF, it's processed locally in your session. Text is extracted, split into chunks, and stored in a local FAISS vector database in memory only.

2. **Question Answering (No Learning)**: When you ask a question:
   - The system searches your local FAISS index for relevant PDF chunks
   - Those chunks are sent to OpenAI's GPT-3.5-turbo as context for that specific query
   - The model uses this context to answer your question
   - **The model does NOT store, remember, or learn from this content**

3. **Session Isolation**: Each user session is completely isolated. The vectorstore is stored in memory and cleared when the app restarts or your session ends. No data persists between sessions.

### Privacy Guarantees

- ✅ **No PDF content is sent to OpenAI for training** - Your documents are never used to train AI models
- ✅ **OpenAI's models do not learn from your documents** - Content is only used as context for answering your specific question
- ✅ **Each query is independent** - The model doesn't remember previous questions or documents
- ✅ **Your API key is stored in session memory only** and is cleared when you close the app
- ✅ **PDF files are processed in memory** and not permanently stored
- ✅ **All processing happens in your browser session** - Each session starts fresh with no memory of previous uploads

**What this means**: The model answers based on the PDF you provide, but does not retain that information. Your documents remain private and are not used to train the model.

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
