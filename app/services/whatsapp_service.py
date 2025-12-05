from typing import Optional, Dict, Any
import httpx
from app.config import settings
from app.models.whatsapp import (
    WhatsAppOutgoingMessage,
    WhatsAppOutgoingText,
    WhatsAppSendMessageResponse,
    WhatsAppWebhookPayload,
    WhatsAppMessage
)
from app.utils.logger import logger


class WhatsAppService:
    """Service for WhatsApp Business API operations"""

    def __init__(self):
        self.access_token = settings.WHATSAPP_ACCESS_TOKEN
        self.phone_number_id = settings.WHATSAPP_PHONE_NUMBER_ID
        self.send_message_url = settings.whatsapp_send_message_url
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

    async def send_text_message(
        self,
        recipient_id: str,
        message_text: str
    ) -> WhatsAppSendMessageResponse:
        """
        Send a text message via WhatsApp Business API

        Args:
            recipient_id: WhatsApp ID (phone number) of recipient
            message_text: Text message to send

        Returns:
            WhatsAppSendMessageResponse with message details
        """
        try:
            # Construct message payload
            message = WhatsAppOutgoingMessage(
                to=recipient_id,
                text=WhatsAppOutgoingText(body=message_text)
            )

            # Send POST request to WhatsApp API
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.send_message_url,
                    headers=self.headers,
                    json=message.model_dump(),
                    timeout=10.0
                )

            # Check response status
            if response.status_code != 200:
                logger.error(f"WhatsApp API error: {response.status_code} - {response.text}")
                raise Exception(f"Failed to send message: {response.text}")

            # Parse response
            response_data = response.json()
            logger.info(f"Message sent to {recipient_id}: {response_data}")

            return WhatsAppSendMessageResponse(**response_data)

        except httpx.TimeoutException:
            logger.error("WhatsApp API request timeout")
            raise Exception("Request to WhatsApp API timed out")
        except Exception as e:
            logger.error(f"Error sending WhatsApp message: {e}")
            raise

    def extract_message_data(
        self,
        webhook_payload: WhatsAppWebhookPayload
    ) -> Optional[Dict[str, Any]]:
        """
        Extract relevant message data from webhook payload

        Args:
            webhook_payload: Parsed webhook payload from Meta

        Returns:
            Dict with message details or None if no message found
        """
        try:
            # Navigate webhook structure
            if not webhook_payload.entry:
                logger.warning("No entries in webhook payload")
                return None

            entry = webhook_payload.entry[0]
            if not entry.changes:
                logger.warning("No changes in webhook entry")
                return None

            change = entry.changes[0]
            if change.field != "messages":
                logger.info(f"Ignoring non-message change: {change.field}")
                return None

            value = change.value

            # Extract messages
            if not value.messages or len(value.messages) == 0:
                # This might be a status update
                if value.statuses:
                    logger.info("Received message status update (not processing)")
                return None

            message = value.messages[0]

            # Only process text messages for now
            if message.type != "text":
                logger.info(f"Ignoring non-text message type: {message.type}")
                return None

            if not message.text:
                logger.warning("Text message has no text body")
                return None

            # Extract contact info
            contact_name = "Unknown"
            if value.contacts and len(value.contacts) > 0:
                contact_name = value.contacts[0].profile.name

            # Return structured data
            return {
                "message_id": message.id,
                "from_id": message.from_,  # WhatsApp ID (phone number)
                "from_name": contact_name,
                "message_text": message.text.body,
                "timestamp": message.timestamp,
                "phone_number_id": value.metadata.get("phone_number_id")
            }

        except Exception as e:
            logger.error(f"Error extracting message data: {e}")
            return None

    async def mark_message_as_read(self, message_id: str) -> bool:
        """
        Mark a message as read (optional, improves UX)

        Args:
            message_id: WhatsApp message ID

        Returns:
            True if successful, False otherwise
        """
        try:
            payload = {
                "messaging_product": "whatsapp",
                "status": "read",
                "message_id": message_id
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.send_message_url,
                    headers=self.headers,
                    json=payload,
                    timeout=5.0
                )

            if response.status_code == 200:
                logger.info(f"Marked message {message_id} as read")
                return True
            else:
                logger.warning(f"Failed to mark message as read: {response.text}")
                return False

        except Exception as e:
            logger.error(f"Error marking message as read: {e}")
            return False
