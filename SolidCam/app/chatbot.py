import faiss
import numpy as np
import pickle
from openai import OpenAI
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
from .config import Config
from .models import Lead, Conversation
from .lead_capture import LeadCapture
from .reseller_match import ResellerMatcher
import sqlite3

class SolidCAMChatbot:
    def __init__(self, db_conn: sqlite3.Connection):
        self.db = db_conn
        self.config = Config()
        self.client = OpenAI(api_key=self.config.OPENAI_API_KEY)
        self.embedding_model = SentenceTransformer(self.config.EMBEDDING_MODEL)
        self.lead_capture = LeadCapture(db_conn)
        # self.reseller_matcher = ResellerMatcher(db_conn)
        self.reseller_matcher = ResellerMatcher('data/resellers/solidcam_resellers.md')
        
        # Load FAISS index and document metadata
        self.index = faiss.read_index(self.config.FAISS_INDEX_PATH)
        with open('embeddings/faiss_index/doc_metadata.pkl', 'rb') as f:
            self.doc_metadata = pickle.load(f)
        
        # Conversation state
        self.active_leads = {}  # session_id: lead_id
    
    def search_documents(self, query: str, k: int = 3) -> List[Dict]:
        """Search for relevant documents using FAISS"""
        query_embedding = self.embedding_model.encode([query])
        distances, indices = self.index.search(query_embedding, k)
        
        results = []
        for idx, score in zip(indices[0], distances[0]):
            if idx >= 0:  # FAISS may return -1 for invalid indices
                doc = self.doc_metadata[idx]
                doc['score'] = float(score)
                results.append(doc)
        
        return results
    
    def generate_response(self, message: str, session_id: str) -> str:
        """Generate a response to the user message"""
        # Check if this is an existing lead
        lead_id = self.active_leads.get(session_id)
        
        # Check for lead capture triggers
        if self.lead_capture.should_capture_lead(message) and not lead_id:
            return self.lead_capture.init_capture_flow()
        
        # Get relevant documents for context
        relevant_docs = self.search_documents(message)
        context = "\n".join([doc['text'] for doc in relevant_docs])
        
        # Prepare conversation history
        conversation_history = self._get_conversation_history(lead_id) if lead_id else []
        
        # Generate response using OpenAI
        messages = [
            {"role": "system", "content": self.config.SYSTEM_PROMPT},
            *conversation_history,
            {"role": "user", "content": message}
        ]
        
        response = self.client.chat.completions.create(
            model=self.config.OPENAI_MODEL,
            messages=messages,
            temperature=0.7
        )
        
        response_text = response.choices[0].message.content
        
        # Save conversation if we have a lead
        if lead_id:
            self._save_conversation(lead_id, message, response_text)
        
        return response_text
    
    def _get_conversation_history(self, lead_id: int) -> List[Dict]:
        """Get recent conversation history for a lead"""
        cursor = self.db.cursor()
        cursor.execute(
            "SELECT message, response FROM conversations WHERE lead_id = ? ORDER BY timestamp DESC LIMIT ?",
            (lead_id, self.config.MAX_CONTEXT_LENGTH)
        )
        history = []
        for message, response in cursor.fetchall():
            history.insert(0, {"role": "user", "content": message})
            history.insert(1, {"role": "assistant", "content": response})
        return history
    
    def _save_conversation(self, lead_id: int, message: str, response: str):
        """Save conversation to database"""
        cursor = self.db.cursor()
        cursor.execute(
            "INSERT INTO conversations (lead_id, message, response) VALUES (?, ?, ?)",
            (lead_id, message, response)
        )
        self.db.commit()
    
    def process_message(self, message: str, session_id: str) -> str:
        """Main method to process a user message"""
        # First check if we're in a lead capture flow
        if session_id in self.lead_capture.pending_leads:
            lead_info = self.lead_capture.pending_leads[session_id]
            if self.lead_capture.is_complete_lead_info(message, lead_info):
                # Save the lead
                lead = self.lead_capture.save_lead(lead_info, message)
                self.active_leads[session_id] = lead.id
                del self.lead_capture.pending_leads[session_id]
                
                # Check if we should recommend a reseller
                if lead.location:
                    resellers = self.reseller_matcher.find_resellers(lead.location)
                    if resellers:
                        return (f"Thank you {lead.name}! A SolidCAM representative will contact you shortly. " +
                                self.reseller_matcher.format_reseller_recommendation(resellers))
                
                return f"Thank you {lead.name}! A SolidCAM representative will contact you shortly."
            else:
                return self.lead_capture.continue_capture_flow(message, lead_info)
        
        # Otherwise generate a normal response
        return self.generate_response(message, session_id)