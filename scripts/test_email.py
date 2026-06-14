import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.config_loader import ConfigLoader
from src.email.email_reader import EmailReader
from src.utils.logger import setup_logging

def main():
    config = ConfigLoader("config/config.yaml").config
    setup_logging(level="DEBUG", log_format="console")
    
    print(f"Connecting to IMAP: {config.email.imap_host} as {config.email.account_email}...")
    try:
        reader = EmailReader(config.email)
        reader.connect()
        print("Successfully connected!")
        
        emails = reader.fetch_unread(limit=2)
        print(f"Found {len(emails)} unread emails.")
        for e in emails:
            print(f"- {e.subject} from {e.sender}")
            
    except Exception as e:
        print(f"Error: {e}")
        
if __name__ == "__main__":
    main()
