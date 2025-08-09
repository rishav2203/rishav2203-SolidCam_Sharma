import os
import pickle
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from pathlib import Path
import sqlite3

class EmbeddingProcessor:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.embedding_dim = 384  # Dimension for all-MiniLM-L6-v2
        
    def load_documents(self):
        """Load and chunk documents from the database"""
        conn = sqlite3.connect('solidcam.db')
        cursor = conn.cursor()
        
        # In a real implementation, you would process the actual documentation files
        # Here we're just creating a placeholder
        documents = []
        doc_id = 0
        
        # Example document chunks (in reality, these would come from your documentation)
        example_docs = [
            "SolidCAM provides advanced CNC programming solutions",
            "iMachining technology reduces machining time significantly",
            "5-axis simultaneous machining support in SolidCAM",
            "Integrated CAD/CAM workflow with SolidWorks"
        ]
        
        for doc in example_docs:
            documents.append({
                'id': doc_id,
                'text': doc,
                'source': 'example'
            })
            doc_id += 1
            
        return documents
    
    def create_embeddings(self, documents):
        """Create embeddings for all documents"""
        texts = [doc['text'] for doc in documents]
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings
    
    def build_faiss_index(self, embeddings, documents):
        """Build and save FAISS index"""
        index = faiss.IndexFlatL2(self.embedding_dim)
        embeddings_np = np.array(embeddings).astype('float32')
        index.add(embeddings_np)
        
        # Create directory if it doesn't exist
        Path('embeddings/faiss_index').mkdir(parents=True, exist_ok=True)
        
        # Save index
        faiss.write_index(index, 'embeddings/faiss_index/solidcam.index')
        
        # Save document metadata
        with open('embeddings/faiss_index/doc_metadata.pkl', 'wb') as f:
            pickle.dump([{'id': doc['id'], 'text': doc['text']} for doc in documents], f)
            
        return index
    
    def process(self):
        """Main processing pipeline"""
        print("Loading documents...")
        documents = self.load_documents()
        
        print("Creating embeddings...")
        embeddings = self.create_embeddings(documents)
        
        print("Building FAISS index...")
        self.build_faiss_index(embeddings, documents)
        
        print("Embedding processing complete!")

if __name__ == "__main__":
    processor = EmbeddingProcessor()
    processor.process()