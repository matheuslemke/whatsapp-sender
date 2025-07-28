import pywhatkit
import pandas as pd
from datetime import datetime, timedelta
import time
import logging
from typing import List, Dict, Union
import re
import webbrowser
import sys
import platform
import os
from pathlib import Path

class WhatsAppSender:
    def __init__(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            filename='whatsapp_sender.log'
        )
        self.logger = logging.getLogger(__name__)
        
    def check_environment(self) -> None:
        if platform.system() == 'Darwin':
            print("\nIMPORTANT: Please ensure you're using WhatsApp Web in Chrome browser, not the macOS app!")
            print("Follow these steps:")
            print("1. Open Chrome browser")
            print("2. Go to web.whatsapp.com")
            print("3. Log in by scanning the QR code")
            print("4. Keep Chrome and WhatsApp Web open while running this script\n")
            
            response = input("Would you like to open WhatsApp Web in Chrome now? (y/n): ")
            if response.lower() == 'y':
                webbrowser.get('chrome').open('https://web.whatsapp.com')
                print("Please log in to WhatsApp Web and press Enter when ready...")
                input()

    def validate_phone_number(self, phone: Union[str, int]) -> str:
        try:
            phone = str(phone)
            phone = re.sub(r'\D', '', phone)
            
            if not phone.startswith('+'):
                phone = '+' + phone
                
            if len(phone) < 11:
                raise ValueError(f"Invalid phone number length: {phone}")
                
            return phone
            
        except Exception as e:
            raise ValueError(f"Invalid phone number format: {phone}. Error: {str(e)}")

    def validate_image_path(self, image_path: str) -> str:
        """
        Validate if the image file exists and is accessible
        """
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")
        return str(path.absolute())

    def send_message(
        self,
        phone: str,
        message: str,
        image_path: str = None,
        caption: str = None
    ) -> None:
        """
        Send a message with optional image to a single recipient
        """
        current_time = datetime.now()
        
        try:
            if image_path:
                # Validate and get absolute path of image
                image_path = self.validate_image_path(image_path)
                
                # Send image with caption
                pywhatkit.sendwhats_image(
                    phone,
                    image_path,
                    caption or message,
                    wait_time=20
                )
            else:
                # Send text message only
                pywhatkit.sendwhatmsg(
                    phone,
                    message,
                    current_time.hour,
                    current_time.minute + 1
                )
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error sending message to {phone}: {str(e)}")
            raise

    def schedule_messages(
        self,
        recipients: List[Dict[str, Union[str, str]]],
        message: str,
        image_path: str = None,
        caption: str = None,
        delay_between_messages: int = 60
    ) -> None:
        """
        Schedule messages for multiple recipients
        """
        self.check_environment()
        
        for recipient in recipients:
            try:
                name = recipient['name']
                phone = self.validate_phone_number(recipient['phone'])
                
                print(f"Preparing to send message to {name} ({phone})")
                
                # Personalize message and caption if needed
                personalized_message = message.replace("{name}", name)
                personalized_caption = caption.replace("{name}", name) if caption else None
                
                # Send message
                self.send_message(
                    phone,
                    personalized_message,
                    image_path,
                    personalized_caption
                )
                
                self.logger.info(f"Message sent to {name} ({phone})")
                print(f"✓ Message sent to {name}")
                
                # Add delay before next message
                if delay_between_messages > 0:
                    time.sleep(delay_between_messages)
                
            except Exception as e:
                error_msg = f"Error sending message to {name}: {str(e)}"
                print(f"✗ {error_msg}")
                self.logger.error(error_msg)
                continue

    def load_recipients_from_csv(self, filepath: str) -> List[Dict[str, Union[str, str]]]:
        try:
            df = pd.read_csv(filepath, dtype={'phone': str})
            required_columns = ['name', 'phone']
            
            if not all(col in df.columns for col in required_columns):
                raise ValueError(f"CSV must contain columns: {required_columns}")
            
            df['phone'] = df['phone'].astype(str)
            return df.to_dict('records')
            
        except Exception as e:
            error_msg = f"Error loading CSV file: {str(e)}"
            print(f"✗ {error_msg}")
            self.logger.error(error_msg)
            raise

def main():
    sender = WhatsAppSender()
    
    try:
        print("Loading recipients from CSV...")
        recipients = sender.load_recipients_from_csv('recipients-v2.csv')
        print(f"✓ Loaded {len(recipients)} recipients")
        
        # Example with image
        message = """Hello {name}!
        Check out this image!"""
        
        image_path = "image.jpg"  # Replace with your image path
        caption = """🌿Nosso Chá de Panela está chegando🌿

*Confirme sua presença pelo site até 20/02:* https://bit.ly/cm-chadepanela

🎁 Lista de Presentes:
• Online: https://bit.ly/cm-listahavan
• Disponível em qualquer Havan (use o código da imagem).
• Traga o presente fisicamente para as brincadeiras!

🌳 O que levar:
• Toalha de piquenique ou cadeira de praia.

Te esperamos! 🧡

Cinthia & Matheus"""
        
        print("\nStarting to send messages...")
        sender.schedule_messages(
            recipients,
            message,
            image_path=image_path,
            caption=caption,
            delay_between_messages=10
        )
        
    except Exception as e:
        print(f"\n✗ An error occurred: {str(e)}")
        logging.error(f"Main execution error: {str(e)}")

if __name__ == "__main__":
    main()
