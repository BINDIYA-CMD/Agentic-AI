"""
LAB: Module 2 - Chunking Strategy Demo
---------------------------------------------------------
Goal:
Load the VelocityX Policy PDF and demonstrate different
LangChain chunking strategies.

This program demonstrates:
1. CharacterTextSplitter
2. RecursiveCharacterTextSplitter
3. TokenTextSplitter

This version does NOT:
- Create embeddings
- Store data in ChromaDB
- Run retrieval or RAG

Required packages:
pip install langchain langchain-community langchain-text-splitters pypdf tiktoken python-dotenv
"""

from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import (
    CharacterTextSplitter,
    RecursiveCharacterTextSplitter,
    TokenTextSplitter
)


load_dotenv()


PDF_FILE_PATH = "VelocityX Ecommerce Warranty, Returns & Exchange Policy.pdf"


# --------------------------------------------------
# 1. LOAD PDF
# --------------------------------------------------

def load_pdf():
    """
    Loads the PDF using PyPDFLoader.
    Each page becomes one LangChain Document.
    """

    loader = PyPDFLoader(PDF_FILE_PATH)
    documents = loader.load()

    print("\n================ PDF LOAD DIAGNOSTICS ================")
    print(f"Total pages loaded: {len(documents)}")

    if documents:
        print("\nSample page metadata:")
        print(documents[0].metadata)

        print("\nSample page content preview:")
        print(documents[0].page_content[:700])
        print("... [truncated]")

    return documents


# --------------------------------------------------
# 2. PRINT CHUNK DIAGNOSTICS
# --------------------------------------------------

def print_chunk_diagnostics(strategy_name, chunks, max_chunks_to_print=3):
    """
    Prints basic diagnostics for each chunking strategy.
    """

    print("\n\n======================================================")
    print(f"CHUNKING STRATEGY: {strategy_name}")
    print("======================================================")
    print(f"Total chunks created: {len(chunks)}")

    for i, chunk in enumerate(chunks[:max_chunks_to_print], start=1):
        print(f"\n---------------- Chunk {i} ----------------")

        if hasattr(chunk, "metadata"):
            print(f"Metadata: {chunk.metadata}")

        if hasattr(chunk, "page_content"):
            content = chunk.page_content
        else:
            content = str(chunk)

        print(f"Chunk length: {len(content)} characters")
        print("Chunk preview:")
        print(content[:800])

        if len(content) > 800:
            print("... [truncated]")


# --------------------------------------------------
# 3. STRATEGY 1: CHARACTER TEXT SPLITTER
# --------------------------------------------------

def character_chunking(documents):
    """
    Basic fixed-size character chunking.

    This splitter breaks text based on a separator and character count.
    It is simple, but may cut ideas in the middle if the separator is not enough.
    """

    splitter = CharacterTextSplitter(
        separator="\n",
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(documents)

    print_chunk_diagnostics(
        strategy_name="CharacterTextSplitter",
        chunks=chunks
    )

    return chunks


# --------------------------------------------------
# 4. STRATEGY 2: RECURSIVE CHARACTER TEXT SPLITTER
# --------------------------------------------------

def recursive_character_chunking(documents):
    """
    Recursive chunking.

    This is one of the most commonly used chunking methods for RAG.
    It tries to preserve natural text boundaries by splitting in this order:

    1. Paragraphs
    2. Lines
    3. Sentences or spaces
    4. Individual characters, if needed

    This usually creates cleaner chunks than basic character splitting.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = splitter.split_documents(documents)

    print_chunk_diagnostics(
        strategy_name="RecursiveCharacterTextSplitter",
        chunks=chunks
    )

    return chunks


# --------------------------------------------------
# 5. STRATEGY 3: TOKEN TEXT SPLITTER
# --------------------------------------------------

def token_chunking(documents):
    """
    Token-based chunking.

    This is useful when you want chunks to fit within model token limits.
    It uses tokens instead of characters.

    For example:
    - chunk_size=300 means roughly 300 tokens
    - chunk_overlap=50 means 50 tokens overlap between chunks
    """

    splitter = TokenTextSplitter(
        chunk_size=300,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    print_chunk_diagnostics(
        strategy_name="TokenTextSplitter",
        chunks=chunks
    )

    return chunks



# --------------------------------------------------
# 7. COMPARE STRATEGIES
# --------------------------------------------------

def compare_chunking_strategies(results):
    """
    Prints a simple comparison table.
    """

    print("\n\n================ CHUNKING STRATEGY COMPARISON ================")

    print(f"{'Strategy':40} | {'Chunks Created':15}")
    print("-" * 60)

    for strategy_name, chunks in results.items():
        print(f"{strategy_name:40} | {len(chunks):15}")


# --------------------------------------------------
# 8. MAIN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":

    documents = load_pdf()

    character_chunks = character_chunking(documents)

    recursive_chunks = recursive_character_chunking(documents)

    token_chunks = token_chunking(documents)

    results = {
        "CharacterTextSplitter": character_chunks,
        "RecursiveCharacterTextSplitter": recursive_chunks,
        "TokenTextSplitter": token_chunks,
    }

    compare_chunking_strategies(results)

    print("\nChunking demo complete.")