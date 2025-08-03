import os
import requests
import re
import time
import random
import sys
from colorama import init, Fore, Style, Back
# Initialize colorama for colored output
init(autoreset=True)
class InstagramReporter:
    def __init__(self):
        self.session = requests.Session()
        self.success_count = 0
        self.failure_count = 0
        
        # Display welcome banner
        self.display_banner()
        
        # Get login credentials
        self.username = input(f"{Fore.CYAN}Enter Instagram username: {Style.RESET_ALL}")
        # Using "armaanpapa" as default password
        self.password = input(f"{Fore.CYAN}Enter Instagram password (default: armaanpapa): {Style.RESET_ALL}") or "armaanpapa"
        
        # Login to Instagram
        self.login()
        
    def display_banner(self):
        banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   ██████╗ ███████╗████████╗██████╗  █████╗  ██████╗███████╗  ║
║   ██╔══██╗██╔════╝╚══██╔══╝██╔══██╗██╔══██╗██╔════╝██╔════╝  ║
║   ██████╔╝█████╗     ██║   ██████╔╝███████║██║     █████╗    ║
║   ██╔══██╗██╔══╝     ██║   ██╔══██╗██╔══██║██║     ██╔══╝    ║
║   ██║  ██║███████╗   ██║   ██║  ██║██║  ██║╚██████╗███████╗  ║
║   ╚═╝  ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚══════╝  ║
║                                                              ║
║                   Instagram Story Reporter                  ║
║                         by armaan                           ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(f"{Fore.MAGENTA}{banner}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}{'='*60}{Style.RESET_ALL}")
        
    def login(self):
        """Login to Instagram using username and password"""
        print(f"{Fore.YELLOW}🔄 Attempting to login...{Style.RESET_ALL}")
        
        # Get initial page to get CSRF token
        response = self.session.get("https://www.instagram.com/")
        csrf_token = re.search(r'"csrf_token":"(.*?)"', response.text).group(1)
        
        # Prepare login data
        login_data = {
            'username': self.username,
            'enc_password': f'#PWD_INSTAGRAM_BROWSER:0:{int(time.time())}:{self.password}',
            'queryParams': {},
            'optIntoOneTap': 'false',
            'stopDeletion': 'false',
            'trustedDevice': 'false',
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'X-CSRFToken': csrf_token,
            'X-Requested-With': 'XMLHttpRequest',
            'Referer': 'https://www.instagram.com/',
        }
        
        # Send login request
        response = self.session.post(
            "https://www.instagram.com/accounts/login/ajax/",
            headers=headers,
            data=login_data
        )
        
        if response.json().get('authenticated'):
            print(f"{Fore.GREEN}✅ Login successful!{Style.RESET_ALL}")
            self.csrftoken = csrf_token
            self.cookies = self.session.cookies.get_dict()
        else:
            print(f"{Fore.RED}❌ Login failed! Check your credentials.{Style.RESET_ALL}")
            sys.exit(1)
            
    def get_user_id(self, username):
        print(f"{Fore.YELLOW}🔍 Getting user ID for {username}...{Style.RESET_ALL}")
        url = f'https://www.instagram.com/api/v1/users/web_profile_info/?username={username}'
        headers = {'x-ig-app-id': '936619743392459'}
        try:
            response = self.session.get(url, headers=headers)
            user_data = response.json().get('data', {}).get('user', {})
            user_id = user_data.get('id')
            print(f"{Fore.GREEN}✅ User ID found: {user_id}{Style.RESET_ALL}")
            return user_id
        except:
            print(f'{Fore.RED}❌ Invalid username{Style.RESET_ALL}')
            sys.exit(1)
        
    def get_story_id(self, user_id):
        print(f"{Fore.YELLOW}📷 Fetching story information...{Style.RESET_ALL}")
        headers = {
            'accept-language': 'en-US,en;q=0.9',
            'User-Agent': 'Mozilla/5.0 (Linux; Android 12; X) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36',
            'x-asbd-id': str(random.randint(30000, 79999)),
            'x-csrftoken': self.csrftoken,
            'x-ig-app-id': str(random.randint(1000,3337)),
            'x-ig-www-claim': 'hmac.AR1qzeEVPBuPPsJxBMlPlU19lLRm0LG3bSnly_p3mz0aRW2P',
            'x-instagram-ajax': str(random.randint(100, 3939)),
            'x-requested-with': 'XMLHttpRequest'
        }    	
        
        data = {
            'fb_api_req_friendly_name': 'PolarisStoriesV3ReelPageGalleryQuery',
            'variables': f'{{"initial_reel_id":"{user_id}","reel_ids":["{user_id}","65467266760"],"first":1}}',
            'server_timestamps': 'true',
            'doc_id': '8481088891928753'
        }
        
        response = self.session.post(
            'https://www.instagram.com/graphql/query',
            cookies=self.cookies,
            headers=headers,
            data=data
        ).text   
        
        if 'organic_tracking_token' in response:
            pattern = r'"pk":"(\d{19})"'
            match = re.search(pattern, response)
            if match:
                story_id = match.group(1)
                print(f"{Fore.GREEN}✅ Story ID found: {story_id}{Style.RESET_ALL}")
                return story_id
        print(f'{Fore.RED}❌ No stories found or account is private{Style.RESET_ALL}')
        sys.exit(1)
        
    def get_report_info(self, object_id):    
        print(f"{Fore.YELLOW}📋 Getting report information...{Style.RESET_ALL}")
        headers = {
            'accept-language': 'en-US,en;q=0.9',
            'User-Agent': 'Mozilla/5.0 (Linux; Android 12; X) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36',
            'x-asbd-id': str(random.randint(30000, 79999)),
            'x-csrftoken': self.csrftoken,
            'x-ig-app-id': str(random.randint(1000,3337)),
            'x-ig-www-claim': 'hmac.AR1qzeEVPBuPPsJxBMlPlU19lLRm0LG3bSnly_p3mz0aRW2P',
            'x-instagram-ajax': str(random.randint(100, 3939)),
            'x-requested-with': 'XMLHttpRequest'
        }
        
        data = {
            'container_module': 'StoriesPage',
            'entry_point': '1',
            'location': '4',
            'object_id': object_id,
            'object_type': '1',
            'frx_prompt_request_type': '1'
        }
        
        response = self.session.post(
            'https://www.instagram.com/api/v1/web/reports/get_frx_prompt/',
            headers=headers,
            data=data,
            cookies=self.cookies
        )    
        
        response_json = response.json()
        report_info = response_json.get('response', {}).get('report_info', {})
        context = response_json.get('response', {}).get('context', {})
        object_id = report_info.get("object_id", "").strip('"')       
        print(f"{Fore.GREEN}✅ Report information retrieved{Style.RESET_ALL}")
        return object_id, context
        
    def submit_report(self, object_id, context, report_reason='ig_i_dont_like_it_v3'):
        headers = {
            'accept-language': 'en-US,en;q=0.9',
            'User-Agent': 'Mozilla/5.0 (Linux; Android 12; X) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36',
            'x-asbd-id': str(random.randint(30000, 79999)),
            'x-csrftoken': self.csrftoken,
            'x-ig-app-id': str(random.randint(1000,3337)),
            'x-ig-www-claim': 'hmac.AR1qzeEVPBuPPsJxBMlPlU19lLRm0LG3bSnly_p3mz0aRW2P',
            'x-instagram-ajax': str(random.randint(100, 3939)),
            'x-requested-with': 'XMLHttpRequest'
        }
        
        data = {
            'container_module': 'StoriesPage',
            'entry_point': '1',
            'location': '4',
            'object_id': object_id,
            'object_type': '1',
            'context': context,
            'selected_tag_types': f'["{report_reason}"]',
            'frx_prompt_request_type': '2',
        }
    
        response = self.session.post(
            'https://www.instagram.com/api/v1/web/reports/get_frx_prompt/',
            headers=headers,
            data=data,
            cookies=self.cookies
        )       
        
        if '"text":"Done"' in response.text:
            self.success_count += 1
            print(f"{Fore.GREEN}✅ Report sent successfully! (Total: {self.success_count}){Style.RESET_ALL}")
        else:
            self.failure_count += 1
            print(f"{Fore.RED}❌ Report failed! (Total failures: {self.failure_count}){Style.RESET_ALL}")
            if 'Try Again Later' in response.text:
                print(f"{Fore.YELLOW}⚠️ Rate limited. Consider increasing delay.{Style.RESET_ALL}")
        
    def start_reporting(self):
        target_username = input(f'\n{Fore.CYAN}Enter username to report: {Style.RESET_ALL}')
        
        user_id = self.get_user_id(target_username)
        story_id = self.get_story_id(user_id)
        object_id, context = self.get_report_info(story_id)
        
        # Get report parameters
        try:
            num_reports = int(input(f'{Fore.CYAN}Enter number of reports to send: {Style.RESET_ALL}'))
        except ValueError:
            print(f"{Fore.YELLOW}Invalid input. Using default: 5 reports{Style.RESET_ALL}")
            num_reports = 5
            
        try:
            delay = float(input(f'{Fore.CYAN}Enter delay between reports in seconds (default: 2): {Style.RESET_ALL}') or "2")
        except ValueError:
            print(f"{Fore.YELLOW}Invalid input. Using default: 2 seconds{Style.RESET_ALL}")
            delay = 2
        
        # Report reason options
        print(f"\n{Fore.CYAN}📝 Select report reason:{Style.RESET_ALL}")
        print(f"{Fore.WHITE}1. I don't like this{Style.RESET_ALL}")
        print(f"{Fore.WHITE}2. Harassment/Bullying{Style.RESET_ALL}")
        print(f"{Fore.WHITE}3. Suicide/Self-harm{Style.RESET_ALL}")
        print(f"{Fore.WHITE}4. Violence/Hate{Style.RESET_ALL}")
        print(f"{Fore.WHITE}5. Sale/Promotion{Style.RESET_ALL}")
        print(f"{Fore.WHITE}6. Nudity/Sexual{Style.RESET_ALL}")
        print(f"{Fore.WHITE}7. Scam/Spam{Style.RESET_ALL}")
        print(f"{Fore.WHITE}8. False Information{Style.RESET_ALL}")
        
        reason_choice = input(f"{Fore.CYAN}Enter your choice (1-8): {Style.RESET_ALL}")
        
        report_reasons = {
            '1': 'ig_i_dont_like_it_v3',
            '2': 'adult_content-threat_to_share_nude_images-u18-yes',
            '3': 'suicide_or_self_harm_concern-suicide_or_self_injury',
            '4': 'violent_hateful_or_disturbing-violence',
            '5': 'selling_or_promoting_restricted_items-drugs-high-risk',
            '6': 'adult_content-nudity_or_sexual_activity',
            '7': 'misleading_annoying_or_scam-fraud_or_scam',
            '8': 'misleading_annoying_or_scam-false_information-health'
        }
        
        report_reason = report_reasons.get(reason_choice, 'ig_i_dont_like_it_v3')
        
        print(f"\n{Fore.GREEN}🚀 Starting mass reporting...{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Sending {num_reports} reports with {delay}s delay between each{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Report reason: {report_reason}{Style.RESET_ALL}\n")
        
        for i in range(num_reports):
            print(f"{Fore.YELLOW}📤 Sending report {i+1}/{num_reports}...{Style.RESET_ALL}")
            self.submit_report(object_id, context, report_reason)
            if i < num_reports - 1:
                time.sleep(delay)
                
        print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}🏁 Mass reporting completed!{Style.RESET_ALL}")
        print(f"{Fore.GREEN}✅ Successful reports: {self.success_count}{Style.RESET_ALL}")
        print(f"{Fore.RED}❌ Failed reports: {self.failure_count}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
if __name__ == "__main__":
    reporter = InstagramReporter()
    reporter.start_reporting()