from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import PlainTextResponse
from app.config import settings
from app.models.whatsapp import WhatsAppWebhookPayload
from app.services.whatsapp_service import WhatsAppService
from app.services.rag_service import RAGService
from app.utils.logger import logger

router = APIRouter()


@router.get("/whatsapp/webhook")
async def verify_webhook(
    request: Request,
    hub_mode: str = Query(..., alias="hub.mode"),
    hub_verify_token: str = Query(..., alias="hub.verify_token"),
    hub_challenge: str = Query(..., alias="hub.challenge")
):
    """
    Webhook verification endpoint (GET)

    Meta sends a GET request to verify the webhook URL.
    Must respond with hub.challenge if verify token matches.
    """
    logger.info("Received webhook verification request")
    logger.info(f"Mode: {hub_mode}, Token: {hub_verify_token[:10]}...")

    # Verify the token
    if hub_mode == "subscribe" and hub_verify_token == settings.WHATSAPP_VERIFY_TOKEN:
        logger.info("Webhook verification successful")
        # MUST return the challenge as plain text
        return PlainTextResponse(content=hub_challenge, status_code=200)
    else:
        logger.error("Webhook verification failed: invalid token")
        raise HTTPException(status_code=403, detail="Verification failed")


@router.post("/whatsapp/webhook")
async def receive_message(request: Request):
    """
    Webhook endpoint to receive messages (POST)

    Meta sends POST requests when:
    - User sends a message
    - Message status changes (delivered, read, etc.)
    """
    try:
        # Parse webhook payload
        body = await request.json()
        logger.info(f"Received webhook POST: {body}")

        # Validate and parse payload
        try:
            webhook_payload = WhatsAppWebhookPayload(**body)
        except Exception as e:
            logger.error(f"Invalid webhook payload: {e}")
            # Still return 200 to acknowledge receipt
            return {"status": "ok"}

        # Initialize services
        whatsapp_service = WhatsAppService()

        # Extract message data
        message_data = whatsapp_service.extract_message_data(webhook_payload)

        if not message_data:
            # No message to process (might be status update)
            logger.info("No message to process in webhook")
            return {"status": "ok"}

        # Log received message
        logger.info(f"Processing message from {message_data['from_name']} ({message_data['from_id']}): {message_data['message_text']}")

        # Mark message as read (optional)
        await whatsapp_service.mark_message_as_read(message_data['message_id'])

        # Process message with RAG service
        rag_service = RAGService()
        rag_result = rag_service.query(
            query=message_data['message_text'],
            top_k=settings.TOP_K_RESULTS
        )

        # Send RAG answer back to user
        response_text = rag_result['answer']

        await whatsapp_service.send_text_message(
            recipient_id=message_data['from_id'],
            message_text=response_text
        )

        logger.info(f"Sent response to {message_data['from_id']}")

        # MUST return 200 OK within 5 seconds
        return {"status": "ok"}

    except Exception as e:
        logger.error(f"Error processing webhook: {e}", exc_info=True)
        # ALWAYS return 200 even on error to prevent Meta from retrying
        return {"status": "error", "message": str(e)}
