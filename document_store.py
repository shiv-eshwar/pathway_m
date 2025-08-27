import pathway as pw
from pathway.xpacks.llm.document_store import DocumentStore
from pathway.xpacks.llm.parsers import DoclingParser
from pathway.xpacks.llm.splitters import TokenCountSplitter
from pathway.xpacks.llm.embedders import OpenAIEmbedder
from pathway.stdlib.indexing.nearest_neighbors import BruteForceKnnFactory
from pathway.stdlib.indexing import TantivyBM25Factory, HybridIndexFactory
import os

def create_document_store():
    """Create DocumentStore with simple text processing"""
    
    # Read documents from data directory - use text format directly
    data_sources = pw.io.fs.read(
        "/app/finance_mcp/data",
        format="plaintext",
        with_metadata=True,
        mode="static"
    )
    
    # Simple text splitter  
    splitter = TokenCountSplitter(
        min_tokens=50,
        max_tokens=200
    )
    
    # Simple BM25-only retriever (no embeddings required)
    bm25_retriever = TantivyBM25Factory()
    
    # Create DocumentStore with minimal setup
    document_store = DocumentStore(
        docs=data_sources,
        splitter=splitter,
        retriever_factory=bm25_retriever
    )
    
    return document_store

def create_simple_document_store():
    """Create a simpler DocumentStore for testing without requiring external models"""
    
    # Read documents from data directory - use plaintext format
    data_sources = pw.io.fs.read(
        "/app/finance_mcp/data",
        format="plaintext",
        with_metadata=True,
        mode="static"
    )
    
    # Simple splitter
    splitter = TokenCountSplitter(
        min_tokens=50,
        max_tokens=200
    )
    
    # Simple BM25-only retriever (no embeddings required)
    bm25_retriever = TantivyBM25Factory()
    
    # Create DocumentStore
    document_store = DocumentStore(
        docs=data_sources,
        splitter=splitter,
        retriever_factory=bm25_retriever
    )
    
    return document_store

if __name__ == "__main__":
    try:
        print("Creating simple document store...")
        doc_store = create_document_store()
        print("Document store created successfully!")
        
        # Test query
        test_queries = pw.debug.table_from_markdown("""
        query,k,metadata_filter,filepath_globpattern
        "volatility risk management",3,,
        """)
        
        results = doc_store.retrieve_query(test_queries)
        print("Test query executed successfully!")
        
    except Exception as e:
        print(f"Error creating document store: {e}")