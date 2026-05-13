"""
DEMO: Metadata Filtering with ChromaDB
Module 2: RAG Systems & Advanced Retrieval
---------------------------------------------------------
Goal: Segment the VelocityX policy using metadata to provide region-specific answers.
Learners will see:
1. Creating a ChromaDB collection with manual metadata.
2. Building complex filters (WHERE clauses) for segmentation.
3. Preventing "Context Degradation" by isolating specific policy rules.
"""

import os
import json
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

# Load environment variables
load_dotenv()
llm = ChatOpenAI(model="gpt-4o", temperature=0.5)
embeddings = OpenAIEmbeddings()

# --- 1. PRODUCT & POLICY SEGMENTATION DATA ---
# We define specific chunks from the VelocityX Policy with associated metadata tags.
policy_segments = [
    Document(
        page_content="Footwear Warranty: 6 months from delivery against manufacturing defects like sole separation.",
        metadata={"category": "Footwear", "region": "Global", "type": "Warranty"}
    ),
    Document(
        page_content="Apparel Warranty: 3 months from delivery against manufacturing defects like seam opening.",
        metadata={"category": "Apparel", "region": "Global", "type": "Warranty"}
    ),
    Document(
        page_content="North America Returns: 30-day window. Prepaid return labels are commonly available.",
        metadata={"category": "General", "region": "North America", "type": "Return"}
    ),
    Document(
        page_content="India Returns: Size exchanges are widely expected. Reverse pickup depends on PIN code serviceability.",
        metadata={"category": "General", "region": "India", "type": "Exchange"}
    ),
    Document(
        page_content="Football Boots: Not covered if damage is caused by abrasive turf or hard concrete surfaces.",
        metadata={"category": "Footwear", "region": "Global", "type": "Exclusion"}
    )
]

# --- 2. INITIALIZE CHROMADB ---
# Using a local directory for persistence
vector_db = Chroma.from_documents(
    documents=policy_segments,
    embedding=embeddings,
    collection_name="velocity_x_segments",
    persist_directory="./chroma_metadata_db"
)

def run_segmented_query(query, filter_metadata):
    """
    Executes a search in Chroma using a metadata filter.
    filter_metadata: A dictionary like {"region": "India"}
    """
    print(f"\nQUERY: {query}")
    print(f"SEGMENT FILTER: {filter_metadata}")

    # Chroma uses a 'where' dictionary for filtering
    # Example: {"region": "India"} or {"$and": [{"region": "Global"}, {"category": "Footwear"}]}
    results = vector_db.similarity_search(
        query,
        k=2,
        filter=filter_metadata
    )

    # Show which chunks were retrieved (with metadata) before answering
    if not results:
        print("Retrieved Chunks: None")
        return "No relevant policy found for this specific segment."

    print("\nRetrieved Chunks:")
    for i, res in enumerate(results, start=1):
        # Some Chroma returns Document-like objects with .page_content and .metadata
        content = getattr(res, "page_content", str(res))
        metadata = getattr(res, "metadata", {})
        print(f"- Chunk {i}: {content}")
        print(f"  Metadata: {metadata}")

    context = "\n".join([getattr(res, "page_content", str(res)) for res in results])

    prompt = f"Using ONLY the following policy segment:\n{context}\n\nAnswer: {query}"
    response = llm.invoke(prompt)
    return response.content

# --- 3. TEST CASES FOR SEGMENTATION-BASED QUERIES ---
if __name__ == "__main__":
    
    # CASE 1: Regional Segmentation (India vs Global)
    # Target: India-specific exchange expectations.
    print(run_segmented_query("How do I return my shoes?", {"region": "India"}))

    # CASE 2: Category Segmentation (Footwear vs Apparel)
    # Target: The 6-month footwear warranty, ignoring the 3-month apparel rule.
    print(run_segmented_query("What is the warranty period?", {"category": "Footwear"}))

    # CASE 3: Multi-Filter Segmentation (Global + Exclusion)
    # Target: Identifying usage-based exclusions for sports gear.
    print(run_segmented_query("Can I return boots used on concrete?", {"type": "Exclusion"}))