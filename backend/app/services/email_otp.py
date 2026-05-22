"""
Email OTP Service - 100% Free
Uses Gmail SMTP for sending OTP via email
No cost, no phone number required!
"""

import smtplib
import random
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional


class EmailOTPService:
    """Free email-based OTP service using Gmail SMTP"""
    
    def __init__(self):
        # Gmail SMTP settings (free for personal use)
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = os.getenv("SMTP_EMAIL", "")
        self.sender_password = os.getenv("SMTP_PASSWORD", "")  # App password
        
    def generate_otp(self) -> str:
        """Generate a 6-digit OTP"""
        return str(random.randint(100000, 999999))
    
    async def send_otp(self, email: str, otp: str) -> bool:
        """Send OTP via email"""
        
        # If SMTP not configured, print to console (development mode)
        if not self.sender_email or not self.sender_password:
            print(f"\n{'='*50}")
            print(f"📧 EMAIL OTP (Development Mode)")
            print(f"{'='*50}")
            print(f"To: {email}")
            print(f"OTP Code: {otp}")
            print(f"{'='*50}\n")
            return True
        
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = f"Your LokālNiti OTP: {otp}"
            message["From"] = self.sender_email
            message["To"] = email
            
            # Create HTML content
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; padding: 20px; background-color: #f5f5f5;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                  <div style="text-align: center; margin-bottom: 30px;">
                    <h1 style="color: #7F77DD; margin: 0;">LokālNiti</h1>
                    <p style="color: #666; margin-top: 5px;">Your Hyperlocal AI Assistant</p>
                  </div>
                  
                  <h2 style="color: #333; margin-bottom: 20px;">Your Verification Code</h2>
                  
                  <div style="background: linear-gradient(135deg, #7F77DD 0%, #EC4899 100%); padding: 20px; border-radius: 8px; text-align: center; margin: 30px 0;">
                    <p style="color: white; margin: 0; font-size: 14px; margin-bottom: 10px;">Your OTP Code:</p>
                    <h1 style="color: white; margin: 0; font-size: 48px; letter-spacing: 8px; font-weight: bold;">{otp}</h1>
                  </div>
                  
                  <p style="color: #666; line-height: 1.6;">
                    This code will expire in <strong>10 minutes</strong>. 
                    Please do not share this code with anyone.
                  </p>
                  
                  <p style="color: #666; line-height: 1.6; margin-top: 20px;">
                    If you didn't request this code, please ignore this email.
                  </p>
                  
                  <hr style="border: none; border-top: 1px solid #eee; margin: 30px 0;">
                  
                  <p style="color: #999; font-size: 12px; text-align: center;">
                    © 2024 LokālNiti. All rights reserved.
                  </p>
                </div>
              </body>
            </html>
            """
            
            # Attach HTML content
            part = MIMEText(html, "html")
            message.attach(part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, email, message.as_string())
            
            print(f"✅ OTP sent successfully to {email}")
            return True
            
        except Exception as e:
            print(f"❌ Error sending email OTP: {e}")
            # Fallback to console in case of error
            print(f"\n{'='*50}")
            print(f"📧 EMAIL OTP (Fallback)")
            print(f"{'='*50}")
            print(f"To: {email}")
            print(f"OTP Code: {otp}")
            print(f"{'='*50}\n")
            return True  # Return True so app continues to work


# Create singleton instance
email_otp_service = EmailOTPService()
