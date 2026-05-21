import requests
from django.conf import settings

class TelerivetSMSService:
    def __init__(self):
        self.api_key = settings.TELERIVET_API_KEY
        self.project_id = settings.TELERIVET_PROJECT_ID
        self.phone_id = getattr(settings, 'TELERIVET_PHONE_ID', None)
    
    def format_number(self, number):
        """Format Tanzanian phone number to international format"""
        number = str(number).strip().replace(' ', '').replace('-', '')
        if number.startswith('0'):
            return '+255' + number[1:]
        elif number.startswith('255'):
            return '+' + number
        elif not number.startswith('+'):
            return '+255' + number
        return number
    
    def send_sms(self, to_number, message):
        """Send SMS using Telerivet REST API"""
        try:
            formatted_number = self.format_number(to_number)
            
            url = f'https://api.telerivet.com/v1/projects/{self.project_id}/messages/send'
            
            data = {
                'to_number': formatted_number,
                'content': message,
            }
            
            # Only include phone_id if it exists
            if self.phone_id:
                data['phone_id'] = self.phone_id
            
            response = requests.post(url, auth=(self.api_key, ''), data=data)
            
            if response.status_code == 200:
                result = response.json()
                return {'success': True, 'message_id': result.get('id')}
            else:
                return {'success': False, 'error': response.text}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}