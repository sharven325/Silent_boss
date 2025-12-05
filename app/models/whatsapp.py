from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

# ============ INCOMING WEBHOOK MODELS ============

class WhatsAppProfile(BaseModel):
    """WhatsApp user profile"""
    name: str


class WhatsAppContact(BaseModel):
    """WhatsApp contact information"""
    profile: WhatsAppProfile
    wa_id: str  # WhatsApp ID (phone number)


class WhatsAppTextMessage(BaseModel):
    """Text message content"""
    body: str  # Message text


class WhatsAppMessage(BaseModel):
    """Individual WhatsApp message"""
    from_: str = Field(..., alias="from")  # Sender's WhatsApp ID
    id: str  # Message ID
    timestamp: str  # Unix timestamp
    type: str  # "text", "image", "audio", etc.
    text: Optional[WhatsAppTextMessage] = None


class WhatsAppMessageValue(BaseModel):
    """Value object containing messages and metadata"""
    messaging_product: str  # Should be "whatsapp"
    metadata: Dict[str, Any]  # Contains display_phone_number, phone_number_id
    contacts: Optional[List[WhatsAppContact]] = None
    messages: Optional[List[WhatsAppMessage]] = None
    statuses: Optional[List[Dict[str, Any]]] = None  # For message status updates


class WhatsAppChange(BaseModel):
    """Change object in webhook"""
    value: WhatsAppMessageValue
    field: str  # Should be "messages"


class WhatsAppEntry(BaseModel):
    """Entry object in webhook"""
    id: str  # WhatsApp Business Account ID
    changes: List[WhatsAppChange]


class WhatsAppWebhookPayload(BaseModel):
    """Complete webhook payload from Meta"""
    object: str  # Should be "whatsapp_business_account"
    entry: List[WhatsAppEntry]


# ============ OUTGOING MESSAGE MODELS ============

class WhatsAppOutgoingText(BaseModel):
    """Text message to send"""
    body: str
    preview_url: bool = False


class WhatsAppOutgoingMessage(BaseModel):
    """Message to send via WhatsApp API"""
    messaging_product: str = "whatsapp"
    recipient_type: str = "individual"
    to: str  # Recipient's WhatsApp ID
    type: str = "text"
    text: WhatsAppOutgoingText


class WhatsAppSendMessageResponse(BaseModel):
    """Response from WhatsApp send message API"""
    messaging_product: str
    contacts: List[Dict[str, str]]
    messages: List[Dict[str, str]]
