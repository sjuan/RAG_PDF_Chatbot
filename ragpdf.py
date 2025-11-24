import os

import gradio as gr

import logging

from langchain_community.document_loaders import PyMuPDFLoader

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_openai import OpenAIEmbeddings

from langchain_community.vectorstores import FAISS

from langchain_openai import ChatOpenAI

from langchain_core.prompts import PromptTemplate

from langchain_classic.chains import RetrievalQA



# Logging for debugging

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)



# Storage for FAISS index
vectorstore = None

# Session-scoped API key storage (not persistent, cleared on session end)
session_api_key = None

# Function to set API key (session-only, not persistent)
def set_api_key(api_key):
    """Set the OpenAI API key for the current session only."""
    global session_api_key
    if api_key and api_key.strip():
        session_api_key = api_key.strip()
        os.environ["OPENAI_API_KEY"] = session_api_key
        return "✅ API key set successfully! (Session-only, will be cleared when you close the app)"
    session_api_key = None
    if "OPENAI_API_KEY" in os.environ:
        del os.environ["OPENAI_API_KEY"]
    return "⚠️ Please enter a valid API key."

# Function to check if API key is set
def check_api_key():
    """Check if API key is set for the session."""
    if not session_api_key and "OPENAI_API_KEY" not in os.environ:
        return False
    return True

# Function to clear API key
def clear_api_key():
    """Clear the OpenAI API key from the session."""
    global session_api_key
    session_api_key = None
    if "OPENAI_API_KEY" in os.environ:
        del os.environ["OPENAI_API_KEY"]
    return "✅ API key cleared successfully!", ""  # Return empty string for input field



# Step1: process pdf and create FAISS index

def process_pdf(pdf_file):

    """

    Processes an uploaded PDF, extracts text, generates embeddings, and stores them in a FAISS index.



    Args:

        pdf_file: Uploaded PDF file object from Gradio.



    Returns:

        str: Status message indicating success or failure.

    """

    global vectorstore

    

    try:
        # Check if API key is set
        if not check_api_key():
            return "⚠️ Please set your OpenAI API key first using the 'Set API Key' button above."

        if not pdf_file:

            return "Please upload pdf file here."



        # Validate file type

        if not pdf_file.name.lower().endswith('.pdf'):

            return " Invalid file format. please upload legit pdf dude."



        logger.info(f"Processing PDF: {getattr(pdf_file, 'name', str(pdf_file))}")



        # Load and process the PDF

        # PyMuPDFLoader expects a file path string, Gradio provides a file object with .name attribute

        pdf_path = pdf_file.name if hasattr(pdf_file, 'name') else str(pdf_file)

        loader = PyMuPDFLoader(pdf_path)

        documents = loader.load()



        if not documents:

            return "No content extracted from this darn thing."



        #Split text into digestible chunks

        text_splitter = RecursiveCharacterTextSplitter(

            chunk_size=1000,

            chunk_overlap=200,

            length_function=len

        )

        texts = text_splitter.split_documents(documents)

        for i, chunk in enumerate(texts):

            print(f"Chunk {i+1}: Page {chunk.metadata.get('page', 'N/A')}, Content snippet: {chunk.page_content[:100]}...")

            print(f"Metadata: {chunk.metadata}")



        # Generate embeddings and create FAISS index

        embeddings = OpenAIEmbeddings()

        vectorstore = FAISS.from_documents(texts, embeddings)

        vectorstore.save_local('index')



        logger.info("PDF processed and FAISS index created successfully")

        return " PDF processed successfully! ask away bro or broette."



    except Exception as e:

        logger.error(f"Error processing PDF: {str(e)}")

        return f"Error processing PDF: {str(e)}"



# Step 2: Define Custom Prompt Template

custom_prompt = PromptTemplate(

    input_variables=["context", "question"],

    template=(

        "You are an Sr data security analyst helping users answer questions based on a document.\n\n"

        "Use the following document context to answer the question:\n\n"

        "Context:\n{context}\n\n"

        "Question: {question}\n\n"

        "Provide a concise, accurate, and relevant response with detail. If the answer is not found in the document, "

        "do not use your general knowledge to provide accurate information."

    )

)

            

# 🔹 Step 3: Answer User Queries Using RAG

def answer_query(query):

    """

    Retrieves relevant content from the FAISS index and generates an answer using OpenAI.



    Args:

        query (str): User's question.



    Returns:

        tuple: (Answer, Sources) or (Error message, Empty string).

    """

    global vectorstore

    # Check if API key is set
    if not check_api_key():
        return "⚠️ Please set your OpenAI API key first using the 'Set API Key' button above.", ""

    if vectorstore is None:

        return "⚠️ No PDF has been processed yet. Please upload and process a PDF first.", ""



    if not query.strip():

        return "⚠️ Please enter a valid question.", ""



    try:

        # Initialize Retrieval-Based QA Chain

        qa_chain = RetrievalQA.from_chain_type(

            llm=ChatOpenAI(model="gpt-3.5-turbo", temperature=0.1),

            chain_type="stuff",

            retriever=vectorstore.as_retriever(search_kwargs={"k": 4}),

            return_source_documents=True,

            chain_type_kwargs={"prompt": custom_prompt}

        ) 

        

        logger.info(f"Processing query: {query}")

        logger.info(f"Chain input_key: {qa_chain.input_key}, input_keys: {qa_chain.input_keys}")



        # Extract answer and sources

        # RetrievalQA expects "query" as the input key

        result = qa_chain.invoke({"query": query})

        answer = result["result"]

        logger.info(f"Answer: {answer}")

        source_docs = result["source_documents"]



        # Determine if the answer came from the document or general knowledge

        # If the answer explicitly states the document lacks info, don't show sources

        sources = ""

        if "document does not provide information" not in answer.lower():

            sources = display_sources(source_docs)



        return answer, sources



    except Exception as e:

        logger.error(f"Error answering query: {str(e)}")

        return f" Error answering query: {str(e)}", ""



# Step 4: Format Source Documents

def display_sources(source_docs):

    

    if not source_docs:

        return ""  # Return empty string if no sources found, per user instruction



    source_text = "📖 **Sources Used:**\n\n"

    for i, doc in enumerate(source_docs, 1):

        page = doc.metadata.get("page", "N/A")

        content = doc.page_content[:200].replace('\n', ' ').strip()  # Clean content

        source_text += f"- **Page {page}** (Doc {i}): {content}...\n\n"



    return source_text



# Step 5: Build Gradio UI

with gr.Blocks() as rag_ui:

    gr.Markdown("## AI-Powered PDF Chatbot")
    gr.Markdown("Upload and ask questions to get answers powered by OpenAI! .docx and .txt coming soon!")

    # API Key Section
    with gr.Row():
        with gr.Column(scale=3):
            api_key_input = gr.Textbox(
                label="OpenAI API Key",
                placeholder="Enter your OpenAI API key here (sk-...)",
                type="password",
                info="⚠️ Session-only: Your API key is stored in memory for this session only and will be cleared when you close the app or refresh the page."
            )
        with gr.Column(scale=1):
            with gr.Row():
                api_key_button = gr.Button("Set API Key", variant="secondary")
                clear_key_button = gr.Button("Clear Key", variant="stop")
            api_key_status = gr.Textbox(label="API Key Status", interactive=False, lines=1)

    gr.Markdown("---")

    with gr.Row():

        pdf_input = gr.File(label="Upload PDF", file_types=[".pdf"])

        process_button = gr.Button("Process PDF", variant="primary")

    status_output = gr.Textbox(label="Status", interactive=False, lines=2)

    with gr.Row():

        query_input = gr.Textbox(label="Ask a Question", placeholder="Type your question here...")

        query_button = gr.Button("Get Answer", variant="primary")

    answer_output = gr.Textbox(label="Answer", interactive=False, lines=5)

    sources_output = gr.Textbox(label="Sources", interactive=False, lines=5)

    # Event Handlers
    api_key_button.click(
        fn=set_api_key,
        inputs=[api_key_input],
        outputs=[api_key_status]
    )
    
    clear_key_button.click(
        fn=clear_api_key,
        inputs=[],
        outputs=[api_key_status, api_key_input]
    )

    process_button.click(
        fn=process_pdf,
        inputs=[pdf_input],
        outputs=[status_output]
    )

    query_button.click(
        fn=answer_query,
        inputs=[query_input],
        outputs=[answer_output, sources_output]
    )



# Step 6: Launch Gradio App
# This configuration works for both:
# - Local execution: python ragpdf.py
# - Hugging Face Spaces: automatically detects and runs rag_ui

# Expose rag_ui at module level for Hugging Face Spaces
# When running locally, the if __name__ == "__main__" block launches it

if __name__ == "__main__":
    # Local execution
    rag_ui.launch(share=False)

