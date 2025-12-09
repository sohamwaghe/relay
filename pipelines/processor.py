import json
from core.llm import LocalLLM
from core.rag import RAGSystem
from core.database import save_ticket, update_ticket

class TicketProcessor:
    def __init__(self):
        self.llm = LocalLLM()
        self.rag = RAGSystem()

    def classify_ticket(self, text):
        prompt = f"""
        Classify the following support ticket into one of these categories: [Billing, Technical, Refund, General].
        Return ONLY the category name.
        
        Ticket:
        {text}
        """
        category = self.llm.generate(prompt, system_prompt="You are a text classifier. Output only the category name.").strip()
        # Fallback cleanup
        for cat in ["Billing", "Technical", "Refund", "General"]:
            if cat.lower() in category.lower():
                return cat
        return "General"

    def draft_response(self, text, classification, context):
        prompt = f"""
        You are a support agent. Draft a helpful, professional response to this ticket.
        
        Ticket Classification: {classification}
        
        Context from Knowledge Base:
        {context}
        
        Customer Ticket:
        {text}
        """
        return self.llm.generate(prompt, system_prompt="You are a helpful customer support AI.")

    def process(self, text, source="manual"):
        print(f"Processing ticket from {source}...")
        
        # 1. Save initial ticket
        ticket_id = save_ticket(text, source)
        print(f"Ticket saved with ID: {ticket_id}")
        
        # 2. Classify
        category = self.classify_ticket(text)
        print(f"Classified as: {category}")
        
        # 3. RAG Retrieval
        context = self.rag.get_context_string(text)
        print(f"Retrieved context length: {len(context)} chars")
        
        # 4. Draft Response
        response = self.draft_response(text, category, context)
        print("Draft generated.")
        
        # 5. Update DB
        update_ticket(ticket_id, classification=category, response_draft=response, status="processed")
        print(f"Ticket {ticket_id} updated complete.")
        
        return {
            "id": ticket_id,
            "classification": category,
            "response": response,
            "context_used": bool(context)
        }
