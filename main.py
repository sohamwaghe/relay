import time
import os
import sys
from core.database import init_db
from core.rag import RAGSystem
from pipelines.processor import TicketProcessor
from config import UPLOADS_DIR

def monitor_uploads(processor):
    print(f"Monitoring {UPLOADS_DIR} for txt files...")
    
    # Simple polling loop
    while True:
        try:
            files = [f for f in os.listdir(UPLOADS_DIR) if f.endswith('.txt')]
            for filename in files:
                filepath = os.path.join(UPLOADS_DIR, filename)
                
                print(f"\nFound new file: {filename}")
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                result = processor.process(content, source=filename)
                
                # Move to processed or delete
                # For now, just rename to .processed
                new_path = filepath + ".processed"
                os.rename(filepath, new_path)
                
                print(f"Finished processing {filename}. Result:\nCategory: {result['classification']}\nResponse Preview: {result['response'][:100]}...")
            
            time.sleep(2)
        except KeyboardInterrupt:
            print("\nStopping monitor.")
            break
        except Exception as e:
            print(f"Error in monitor loop: {e}")
            time.sleep(5)

def main():
    print("Initializing Relay...")
    init_db()
    
    print("Ingesting Knowledge Base...")
    rag = RAGSystem()
    count = rag.ingest_knowledge_base()
    print(f"Ingested {count} documents.")
    
    processor = TicketProcessor()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--monitor":
        monitor_uploads(processor)
    else:
        print("Usage: python main.py --monitor")
        print("Or drop a file in uploads/ and run with --monitor")
        
        # Interactive mode fallback
        while True:
            try:
                text = input("\nEnter ticket text (or 'q' to quit): ")
                if text.lower() == 'q':
                    break
                result = processor.process(text, source="interactive")
                print("\n--- Reply Draft ---\n")
                print(result['response'])
                print("\n-------------------\n")
            except KeyboardInterrupt:
                break

if __name__ == "__main__":
    main()
