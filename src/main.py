"""
AI Support Email Analysis System - Main Pipeline Entry Point

Usage:
    python src/main.py

Pipeline Flow:
    1. Read emails from data/sample_emails.json
    2. Extract requirement details via Ollama LLM
    3. Search knowledge base (RAG) for relevant documentation
    4. Generate solution recommendation via Ollama LLM
    5. Update data/tracking.xlsx with results
    6. Generate professional response email draft
    7. Save results to SQLite and mark email as processed
"""

import sys
import os

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logging, get_logger
from src.utils.database import DatabaseManager
from src.utils.state_manager import StateManager

from src.email_parser.email_reader import EmailReader
from src.email_parser.email_processor import EmailProcessor
from src.email_parser.imap_reader import ImapEmailReader
from src.llm.ollama_client import OllamaClient
from src.rag.knowledge_base import KnowledgeBase
from src.rag.retriever import Retriever
from src.excel.excel_manager import ExcelManager
from src.response.email_composer import EmailComposer
from src.response.email_sender import EmailSender


def run_pipeline(config_path: str = "config/config.yaml") -> None:
    """Run the full email analysis pipeline end-to-end."""

    # -----------------------------------------------------------------------
    # Setup
    # -----------------------------------------------------------------------
    config = ConfigLoader(config_path).config
    setup_logging(
        level=config.get("logging", {}).get("level", "INFO"),
        log_file=config.get("logging", {}).get("file", "logs/app.log"),
    )
    logger = get_logger(__name__)
    logger.info("=" * 60)
    logger.info("AI Support Email Analysis System — Starting pipeline")
    logger.info("=" * 60)

    # -----------------------------------------------------------------------
    # Initialise components
    # -----------------------------------------------------------------------
    db = DatabaseManager(config["output"]["database_path"])
    db.init()

    state = StateManager(config["output"]["state_file"])

    if config["email"]["source"].lower() == "imap":
        email_reader = ImapEmailReader(config["email"])
    else:
        email_reader = EmailReader(config["email"]["source"])
        
    email_processor = EmailProcessor()

    ollama = OllamaClient(config["ollama"])

    kb = KnowledgeBase(config["chroma"])
    kb.initialize()
    retriever = Retriever(kb, config["chroma"])

    excel = ExcelManager(config["output"]["excel_path"])
    excel.init_workbook()

    composer = EmailComposer(templates_path="config/response_templates.yaml")
    sender = EmailSender(config["email"])

    # -----------------------------------------------------------------------
    # Process emails
    # -----------------------------------------------------------------------
    emails = email_reader.read_emails()
    logger.info("Found %d email(s) to process", len(emails))

    processed = 0
    skipped = 0
    failed = 0

    for raw_email in emails:
        email_id = raw_email.get("id") or raw_email.get("message_id", "unknown")

        if state.is_processed(email_id):
            logger.info("Skipping already-processed email: %s", email_id)
            skipped += 1
            continue

        logger.info("--- Processing email: %s ---", email_id)

        try:
            # Step 1: Parse email into structured object
            email = email_processor.process(raw_email)
            if not email:
                logger.warning("Email %s failed basic validation, skipping.", email_id)
                skipped += 1
                continue

            # Level 1: Promotional Filter
            if raw_email.get("is_promotional"):
                logger.info("Level 1 Filter: Flagged as Promotional. Skipping AI.")
                extracted = {
                    "company_name": "", "contact": "", "requirement": "Promotional / Automated email",
                    "product": "Promotional", "priority": "low", "email_type": "Junk / Spam"
                }
                solution = "Skipped (Promotional)"
                response_draft = ""
                
                logger.info("Updating tracking spreadsheet (Promotional tab)...")
                excel.append_row(email, extracted, solution)
                
                db.save(email_id, email, extracted, solution, response_draft)
                state.mark_processed(email_id)
                logger.info("✓ Successfully processed email: %s", email_id)
                processed += 1
                continue

            # Step 2: Extract requirement via Ollama
            logger.info("Extracting requirements via LLM...")
            extracted = ollama.extract_requirement(email)
            logger.info(
                "Extracted: type=%s company=%s product=%s priority=%s",
                extracted.get("email_type", "?"),
                extracted.get("company_name", "?"),
                extracted.get("product", "?"),
                extracted.get("priority", "?"),
            )

            # Level 2: AI Support Desk Filter
            email_type = extracted.get("email_type", "").lower()
            if "junk" in email_type or "spam" in email_type or "other" in email_type:
                logger.info("Level 2 Filter: AI flagged as %s. Skipping auto-reply.", extracted.get("email_type"))
                extracted["product"] = "Junk"
                solution = f"Skipped ({extracted.get('email_type')})"
                response_draft = ""
                
                logger.info("Updating tracking spreadsheet (Junk tab)...")
                excel.append_row(email, extracted, solution)
                
                db.save(email_id, email, extracted, solution, response_draft)
                state.mark_processed(email_id)
                logger.info("✓ Successfully processed email: %s", email_id)
                processed += 1
                continue

            # Step 3: RAG retrieval or Product Catalog
            logger.info("Retrieving context...")
            email_type = extracted.get("email_type", "Other").lower()
            
            if "sales" in email_type or "product" in email_type:
                logger.info("Loading product catalog for sales/product inquiry...")
                try:
                    import json
                    with open("data/product_catalog.json", "r", encoding="utf-8") as f:
                        catalog_data = json.load(f)
                    
                    catalog_text = "CODESYS PRODUCT CATALOG:\n\n"
                    for p in catalog_data:
                        # Truncate description slightly to easily fit inside LLM context window
                        desc = p['desc'][:200] + "..." if len(p['desc']) > 200 else p['desc']
                        catalog_text += f"Product: {p['name']}\nPrice: {p['price']}\nLink: {p['link']}\nBasic/Starter: {p['is_basic']}\nDescription: {desc}\n\n"
                    
                    context_text = catalog_text
                except Exception as e:
                    logger.warning("Could not load product catalog: %s", e)
                    context_text = "Product catalog not found."
            else:
                logger.info("Searching knowledge base for technical context...")
                query = f"{extracted.get('requirement', '')} {extracted.get('product', '')}"
                chunks = retriever.search(query, top_k=config["chroma"].get("max_results", 5))
                context_text = "\n\n".join(chunks) if chunks else "No relevant documentation found."
                logger.info("Retrieved %d documentation chunk(s)", len(chunks))

            # Step 4: Generate solution
            logger.info("Generating solution recommendation...")
            solution = ollama.generate_solution(extracted, context_text)

            # Step 5: Update Excel
            logger.info("Updating tracking spreadsheet...")
            excel.append_row(email, extracted, solution)

            # Step 6: Generate response email draft
            logger.info("Generating response email draft...")
            response_draft = composer.generate(email, extracted, solution)

            # Print draft to console
            logger.info("Response Draft:\n%s", response_draft)

            # Step 7: Send the email
            logger.info("Sending response email...")
            subject = getattr(email, "subject", "Support Inquiry")
            if not subject.lower().startswith("re:"):
                subject = f"Re: {subject}"
            sender.send_email(getattr(email, "sender", ""), subject, response_draft)

            # Step 8: Save to DB and mark processed
            db.save(email_id, email, extracted, solution, response_draft)
            state.mark_processed(email_id)

            logger.info("✓ Successfully processed email: %s", email_id)
            processed += 1

        except Exception as exc:
            logger.error("✗ Failed to process email %s: %s", email_id, exc, exc_info=True)
            state.mark_failed(email_id, str(exc))
            failed += 1

    # -----------------------------------------------------------------------
    # Summary
    # -----------------------------------------------------------------------
    logger.info("=" * 60)
    logger.info(
        "Pipeline complete — Processed: %d | Skipped: %d | Failed: %d",
        processed, skipped, failed,
    )
    logger.info("Results saved to: %s", config["output"]["excel_path"])
    logger.info("=" * 60)


if __name__ == "__main__":
    run_pipeline()
