"""
Contact Form Router
Handle contact form submissions
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from services.email_service import email_service

router = APIRouter(prefix="/api/contact", tags=["Contact"])


class ContactFormRequest(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str


@router.post("/submit")
async def submit_contact_form(form_data: ContactFormRequest):
    """
    Handle contact form submission
    Sends email to admin
    """
    try:
        # Send email to admin
        success = await email_service.send_contact_form_email(
            name=form_data.name,
            email=form_data.email,
            subject=form_data.subject,
            message=form_data.message
        )
        
        if success:
            return {
                "success": True,
                "message": "Thank you for your message! We'll get back to you soon."
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to send email")
            
    except Exception as e:
        print(f"❌ Contact form error: {e}")
        raise HTTPException(status_code=500, detail="Failed to process contact form")

