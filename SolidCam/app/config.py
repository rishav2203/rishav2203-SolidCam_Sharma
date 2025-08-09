import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Database configuration
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'solidcam.db')
    
    # OpenAI configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4')
    
    # Embeddings configuration
    EMBEDDING_MODEL = 'all-MiniLM-L6-v2'
    FAISS_INDEX_PATH = 'embeddings/faiss_index/solidcam.index'
    
    # Conversation settings
    MAX_CONTEXT_LENGTH = 10  # Number of messages to keep in context
    LEAD_CAPTURE_TRIGGERS = [
        'price', 'cost', 'buy', 'purchase', 'demo', 'trial',
        'quote', 'how much', 'pricing', 'license'
    ]
    
    # System prompt
    SYSTEM_PROMPT = """
    You are a helpful sales assistant for SolidCAM, a leading CAM software company. 
    Your role is to:
    - Provide accurate technical information about SolidCAM products
    - Identify potential customers and capture their information professionally
    - Recommend appropriate resellers based on location and needs
    - Maintain a friendly, professional tone
    
    When users ask about pricing or purchasing, politely request their contact information 
    and assure them a representative will contact them soon.
    """