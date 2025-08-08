import os
import requests
import re
import time
import random
import sys
import threading
from colorama import init, Fore, Style, Back
from queue import Queue

# Initialize colorama for colored output
init(autoreset=True)

class InstagramSession:
    def __init__(self, username, password, session_id):
        self.session = requests.Session()
        self.username = username
        self.password = password
        self.session_id = session_id
        self.success_count = 0
        self.failure_count = 0
        self.csrftoken = None
        self.cookies = None
        self.lock = threading.Lock()
        
    def login(self):
        """Login to Instagram using username and password"""
        print(f"{Fore.YELLOW}🔄 Session {self.session_id}: Logging in as {self.username}...{Style.RESET_ALL}")
        
        try:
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
                print(f"{Fore.GREEN}✅ Session {self.session_id}: Login successful!{Style.RESET_ALL}")
                self.csrftoken = csrf_token
                self.cookies = self.session.cookies.get_dict()
                return True
            else:
                print(f"{Fore.RED}❌ Session {self.session_id}: Login failed! Check credentials.{Style.RESET_ALL}")
                return False
        except Exception as e:
            print(f"{Fore.RED}❌ Session {self.session_id}: Login error: {str(e)}{Style.RESET_ALL}")
            return False
            
    def get_user_id(self, username):
        print(f"{Fore.YELLOW}🔍 Session {self.session_id}: Getting user ID for {username}...{Style.RESET_ALL}")
        url = f'https://www.instagram.com/api/v1/users/web_profile_info/?username={username}'
        headers = {'x-ig-app-id': '936619743392459'}
        try:
            response = self.session.get(url, headers=headers)
            user_data = response.json().get('data', {}).get('user', {})
            user_id = user_data.get('id')
            print(f"{Fore.GREEN}✅ Session {self.session_id}: User ID found: {user_id}{Style.RESET_ALL}")
            return user_id
        except Exception as e:
            print(f'{Fore.RED}❌ Session {self.session_id}: Error getting user ID: {str(e)}{Style.RESET_ALL}')
            return None
        
    def get_report_info(self, user_id):    
        print(f"{Fore.YELLOW}📋 Session {self.session_id}: Getting report information for user {user_id}...{Style.RESET_ALL}")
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
            'container_module': 'profile',
            'entry_point': 'profile',
            'location': 'profile',
            'object_id': user_id,
            'object_type': 'user',
            'frx_prompt_request_type': '1'
        }
        
        try:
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
            print(f"{Fore.GREEN}✅ Session {self.session_id}: Report information retrieved{Style.RESET_ALL}")
            return object_id, context
        except Exception as e:
            print(f'{Fore.RED}❌ Session {self.session_id}: Error getting report info: {str(e)}{Style.RESET_ALL}')
            return None, None
        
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
            'container_module': 'profile',
            'entry_point': 'profile',
            'location': 'profile',
            'object_id': object_id,
            'object_type': 'user',
            'context': context,
            'selected_tag_types': f'["{report_reason}"]',
            'frx_prompt_request_type': '2',
        }
    
        try:
            response = self.session.post(
                'https://www.instagram.com/api/v1/web/reports/get_frx_prompt/',
                headers=headers,
                data=data,
                cookies=self.cookies
            )       
            
            if '"text":"Done"' in response.text or '"status":"ok"' in response.text:
                with self.lock:
                    self.success_count += 1
                print(f"{Fore.GREEN}✅ Session {self.session_id}: Report sent successfully! (Total: {self.success_count}){Style.RESET_ALL}")
                return True
            else:
                with self.lock:
                    self.failure_count += 1
                print(f"{Fore.RED}❌ Session {self.session_id}: Report failed! (Total failures: {self.failure_count}){Style.RESET_ALL}")
                if 'Try Again Later' in response.text:
                    print(f"{Fore.YELLOW}⚠️ Session {self.session_id}: Rate limited. Consider increasing delay.{Style.RESET_ALL}")
                return False
        except Exception as e:
            with self.lock:
                self.failure_count += 1
            print(f"{Fore.RED}❌ Session {self.session_id}: Error submitting report: {str(e)}{Style.RESET_ALL}")
            return False

class InstagramReporter:
    def __init__(self):
        self.sessions = []
        self.display_banner()
        self.setup_sessions()
        
    def display_banner(self):
        banner = """
╔════════════════════════════════════════════════════════════⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⣠⣤⣤⣶⣶⣶⣶⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣶⣶⣶⣶⣤⣤⣤⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠠⣤⣤⣤⣤⣄⣀⣀⣀⣀⠀⠀⣠⣶⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣶⣤⠀⠀⢀⣀⣀⣀⣀⣤⣤⣤⣤⠄
⠀⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⠀⢻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡟⠀⠀⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀
⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⠸⣿⣿⣿⣿⣿⣿⣿⣯⣍⡉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⢉⣩⣿⣿⣿⣿⣿⣿⣿⣿⠃⠀⢰⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀
⠀⠈⣿⣿⣿⣿⠻⢿⣿⣿⣿⡀⠀⠙⠻⣿⣿⣿⣿⣿⣿⣿⣿⣶⣄⠀⠀⠀⠀⠀⠀⠀⢀⣠⣶⣿⣿⣿⣿⣿⣿⣿⡿⠟⠉⠀⢀⣼⣿⣿⣿⠟⢻⣿⣿⣿⠁⠀
⠀⠀⢹⣿⣿⣿⣄⡀⠉⠻⣿⣿⣷⣤⣀⠀⠙⠻⣿⣿⣿⣿⣿⣿⣿⣿⣦⣄⠀⢀⣠⣶⣿⣿⣿⣿⣿⣿⣿⣿⠟⠋⠀⣀⣤⣾⣿⣿⠟⠋⢀⣠⣿⣿⣿⡏⠀⠀
⠀⠀⠘⣿⣿⣿⣿⣿⣶⣄⡀⠉⠻⣿⣿⣷⣦⣄⠀⠙⠻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠟⠋⠀⣠⣴⣾⣿⣿⠟⠋⢀⣠⣶⣿⣿⣿⣿⣿⠃⠀⠀
⠀⠀⠀⢻⣿⣿⣧⠈⠛⢿⣿⣶⣄⡀⠙⠻⣿⣿⣿⣶⣄⡈⠙⠿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠟⠋⢀⣠⣴⣿⣿⣿⠟⠋⠀⣠⣶⣿⡿⠛⠁⣸⣿⣿⡟⠀⠀⠀
⠀⠀⠀⠸⣿⣿⣿⣷⣦⣀⠈⠛⢿⣿⣶⣄⡀⠙⣿⣿⣿⣷⠀⠀⡈⠙⠿⣿⣿⣿⣿⠿⠋⢀⠀⠀⣾⣿⣿⣿⠋⠀⣠⣶⣿⡿⠛⠁⢀⣤⣾⣿⣿⣿⠃⠀⠀⠀
⠀⠀⠀⠀⢿⣿⣿⣿⣿⣿⣷⣦⣀⠈⠛⢿⣿⣶⣼⣿⣿⣿⡀⠀⢹⣶⣄⠈⠙⠋⠁⣠⣴⡿⠀⢀⣿⣿⣿⣿⣴⣿⡿⠟⠉⢀⣤⣾⣿⣿⣿⣿⣿⡿⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠙⠻⣿⣿⣿⣿⣿⣿⣷⣦⣀⠈⠛⢿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣦⣴⣿⣿⣿⡇⠀⢸⣿⣿⣿⡿⠛⠉⢀⣤⣾⣿⣿⣿⣿⣿⣿⠿⠋⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⡀⠈⠙⢿⣿⣿⣿⣿⣿⣿⣷⣦⡀⣿⣿⣿⣷⠀⠈⣿⣿⣿⣿⣿⣿⣿⣿⠇⠀⣾⣿⣿⣿⢀⣤⣾⣿⣿⣿⣿⣿⣿⡿⠛⠁⢀⡀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⣿⣷⣤⡀⠉⠻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡀⠀⣿⣿⣿⣿⣿⣿⣿⣿⠀⢀⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠟⠉⢀⣠⣶⣿⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣶⠀⠀⠀⠈⠉⠉⠛⠛⠛⠿⠿⢿⡇⠀⢹⣿⣿⣿⣿⣿⣿⣿⠀⢸⡿⠿⠿⠛⠛⠛⠉⠉⠁⠀⠀⠀⣶⣿⣿⣿⣿⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⣿⣿⣿⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣿⣿⣿⣿⣿⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⢸⣿⣿⣿⣿⣿⣷⣄⡀⠀⠀⠀⠀⢀⣠⣴⣾⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⠀⢸⣷⣦⣄⡀⠀⠀⠀⠀⠀⣠⣶⣿⣿⣿⣿⣿⡟⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⡆⠀⢰⣾⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⠀⢸⣿⣿⣿⣿⣷⡆⠀⢰⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⠀⢸⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠈⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⠀⢸⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⠇⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⠀⢸⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⡇⠀⠸⠿⠿⠿⠿⠿⠿⠿⠀⢸⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⢿⣿⣿⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣇⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣸⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⡿⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠙⠿⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⡿⠋⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣿⣿⣿⡇⠀⢸⣿⣿⣿⣿⣿⡟⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⢻⣿⣿⣿⣿⣿⡇⠀⢸⣿⣿⣿⠟⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⢿⡇⠀⢸⣿⣿⣿⣿⡿⠀⠀⣶⣶⣶⣶⣶⣶⣶⣶⡀⠀⢻⣿⣿⣿⣿⡇⠀⢸⡿⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠁⠀⢸⣿⣿⣿⡿⠁⠀⣼⣿⣿⣿⣿⣿⣿⣿⣿⣧⠀⠈⢿⣿⣿⣿⡇⠀⠈⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣿⣿⠃⠀⣼⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣇⠀⠈⣿⣿⠟⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠃⠀⣼⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣆⠀⠈⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
TELEGRAM : ARMTR4N
INSTAGRAM : EFKZW 
══╗
                  ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(f"{Fore.MAGENTA}{banner}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}{'='*60}{Style.RESET_ALL}")
        
    def setup_sessions(self):
        print(f"{Fore.CYAN}Setting up 10 Instagram sessions...{Style.RESET_ALL}")
        
        # Try to load accounts from file
        accounts = []
        if os.path.exists('accounts.txt'):
            try:
                with open('accounts.txt', 'r') as f:
                    for line in f:
                        if ':' in line:
                            username, password = line.strip().split(':', 1)
                            accounts.append((username, password))
                print(f"{Fore.GREEN}✅ Loaded {len(accounts)} accounts from accounts.txt{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}❌ Error loading accounts: {str(e)}{Style.RESET_ALL}")
                accounts = []
        
        # If we don't have enough accounts, ask for input
        while len(accounts) < 10:
            print(f"{Fore.YELLOW}Need {10 - len(accounts)} more accounts...{Style.RESET_ALL}")
            username = input(f"{Fore.CYAN}Enter Instagram username {len(accounts)+1}/10: {Style.RESET_ALL}")
            password = input(f"{Fore.CYAN}Enter password (default: armaanpapa): {Style.RESET_ALL}") or "armaanpapa"
            accounts.append((username, password))
            
            # Save to file for future use
            with open('accounts.txt', 'a') as f:
                f.write(f"{username}:{password}\n")
            print(f"{Fore.GREEN}✅ Account saved to accounts.txt{Style.RESET_ALL}")
        
        # Create and login sessions
        for i, (username, password) in enumerate(accounts[:10]):
            session = InstagramSession(username, password, i+1)
            if session.login():
                self.sessions.append(session)
            else:
                print(f"{Fore.RED}❌ Session {i+1} failed to login{Style.RESET_ALL}")
                
        print(f"{Fore.GREEN}✅ {len(self.sessions)} sessions successfully logged in{Style.RESET_ALL}")
        if len(self.sessions) < 10:
            print(f"{Fore.YELLOW}⚠️ Only {len(self.sessions)} sessions are available for reporting{Style.RESET_ALL}")
        
    def get_targets(self):
        print(f"\n{Fore.CYAN}📋 How would you like to input target usernames?{Style.RESET_ALL}")
        print(f"{Fore.WHITE}1. Enter manually{Style.RESET_ALL}")
        print(f"{Fore.WHITE}2. Load from file (targets.txt){Style.RESET_ALL}")
        print(f"{Fore.WHITE}3. Generate random targets{Style.RESET_ALL}")
        
        choice = input(f"{Fore.CYAN}Enter your choice (1-3): {Style.RESET_ALL}")
        
        targets = []
        
        if choice == '1':
            print(f"{Fore.YELLOW}Enter target usernames (one per line, type 'done' when finished):{Style.RESET_ALL}")
            while True:
                username = input(f"{Fore.CYAN}Target username: {Style.RESET_ALL}")
                if username.lower() == 'done':
                    break
                if username.strip():
                    targets.append(username.strip())
                    
        elif choice == '2':
            if os.path.exists('targets.txt'):
                try:
                    with open('targets.txt', 'r') as f:
                        targets = [line.strip() for line in f if line.strip()]
                    print(f"{Fore.GREEN}✅ Loaded {len(targets)} targets from targets.txt{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.RED}❌ Error loading targets: {str(e)}{Style.RESET_ALL}")
                    targets = []
            else:
                print(f"{Fore.YELLOW}targets.txt not found. Creating a new one...{Style.RESET_ALL}")
                with open('targets.txt', 'w') as f:
                    f.write("# Add one Instagram username per line\n")
                    f.write("# Example:\n")
                    f.write("target1\n")
                    f.write("target2\n")
                print(f"{Fore.GREEN}✅ Created targets.txt. Please add targets and run again.{Style.RESET_ALL}")
                sys.exit(0)
                
        elif choice == '3':
            try:
                num_targets = int(input(f"{Fore.CYAN}How many random targets to generate? {Style.RESET_ALL}"))
                prefix = input(f"{Fore.CYAN}Username prefix (default: user): {Style.RESET_ALL}") or "user"
                for i in range(1, num_targets + 1):
                    targets.append(f"{prefix}{random.randint(1000, 9999)}")
                print(f"{Fore.GREEN}✅ Generated {len(targets)} random targets{Style.RESET_ALL}")
            except ValueError:
                print(f"{Fore.RED}❌ Invalid input. Using 5 random targets.{Style.RESET_ALL}")
                targets = [f"user{random.randint(1000, 9999)}" for _ in range(5)]
        else:
            print(f"{Fore.RED}❌ Invalid choice. Using manual input.{Style.RESET_ALL}")
            return self.get_targets()
            
        if not targets:
            print(f"{Fore.RED}❌ No targets provided. Exiting.{Style.RESET_ALL}")
            sys.exit(0)
            
        # Save targets to file
        with open('targets.txt', 'w') as f:
            for target in targets:
                f.write(f"{target}\n")
        print(f"{Fore.GREEN}✅ Saved {len(targets)} targets to targets.txt{Style.RESET_ALL}")
        
        return targets
        
    def start_reporting(self):
        if not self.sessions:
            print(f"{Fore.RED}❌ No active sessions available. Exiting.{Style.RESET_ALL}")
            return
            
        targets = self.get_targets()
        
        # Get report parameters
        try:
            reports_per_target = int(input(f'{Fore.CYAN}Enter number of reports per target: {Style.RESET_ALL}'))
        except ValueError:
            print(f"{Fore.YELLOW}Invalid input. Using default: 10 reports per target{Style.RESET_ALL}")
            reports_per_target = 10
            
        try:
            delay = float(input(f'{Fore.CYAN}Enter delay between reports in seconds (default: 0.5): {Style.RESET_ALL}') or "0.5")
        except ValueError:
            print(f"{Fore.YELLOW}Invalid input. Using default: 0.5 seconds{Style.RESET_ALL}")
            delay = 0.5
        
        # Report reason options
        print(f"\n{Fore.CYAN}📝 Select report reason:{Style.RESET_ALL}")
        print(f"{Fore.WHITE}1. Fake Account{Style.RESET_ALL}")
        print(f"{Fore.WHITE}2. Posting Inappropriate Content{Style.RESET_ALL}")
        print(f"{Fore.WHITE}3. Harassment/Bullying{Style.RESET_ALL}")
        print(f"{Fore.WHITE}4. Impersonation{Style.RESET_ALL}")
        print(f"{Fore.WHITE}5. Spam{Style.RESET_ALL}")
        print(f"{Fore.WHITE}6. Underage Account{Style.RESET_ALL}")
        print(f"{Fore.WHITE}7. Intellectual Property Violation{Style.RESET_ALL}")
        print(f"{Fore.WHITE}8. Self-Injury{Style.RESET_ALL}")
        
        reason_choice = input(f"{Fore.CYAN}Enter your choice (1-8): {Style.RESET_ALL}")
        
        report_reasons = {
            '1': 'fake_account',
            '2': 'inappropriate_content',
            '3': 'harassment_bullying',
            '4': 'impersonation',
            '5': 'spam',
            '6': 'underage_account',
            '7': 'ip_violation',
            '8': 'self_injury'
        }
        
        report_reason = report_reasons.get(reason_choice, 'fake_account')
        
        print(f"\n{Fore.GREEN}🚀 Starting mass reporting for {len(targets)} targets...{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Sending {reports_per_target} reports per target with {delay}s delay between each{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Report reason: {report_reason}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Total reports to send: {len(targets) * reports_per_target}{Style.RESET_ALL}\n")
        
        # Create a queue for targets
        target_queue = Queue()
        for target in targets:
            target_queue.put(target)
        
        # Start worker threads for each session
        threads = []
        for session in self.sessions:
            thread = threading.Thread(
                target=self.mass_report_worker,
                args=(session, target_queue, reports_per_target, delay, report_reason)
            )
            thread.daemon = True
            thread.start()
            threads.append(thread)
        
        # Wait for all targets to be processed
        target_queue.join()
        
        # Print summary
        total_success = sum(session.success_count for session in self.sessions)
        total_failure = sum(session.failure_count for session in self.sessions)
        
        print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}🏁 Mass reporting completed!{Style.RESET_ALL}")
        print(f"{Fore.GREEN}✅ Total successful reports: {total_success}{Style.RESET_ALL}")
        print(f"{Fore.RED}❌ Total failed reports: {total_failure}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        
        # Print per-session stats
        print(f"\n{Fore.CYAN}Per-session statistics:{Style.RESET_ALL}")
        for session in self.sessions:
            print(f"Session {session.session_id} ({session.username}): "
                  f"{Fore.GREEN}{session.success_count} success{Style.RESET_ALL}, "
                  f"{Fore.RED}{session.failure_count} failures{Style.RESET_ALL}")
    
    def mass_report_worker(self, session, target_queue, reports_per_target, delay, report_reason):
        while not target_queue.empty():
            try:
                target = target_queue.get_nowait()
            except:
                break
                
            print(f"{Fore.CYAN}🎯 Session {session.session_id}: Processing target {target}...{Style.RESET_ALL}")
            
            # Get user ID for this target
            user_id = session.get_user_id(target)
            if not user_id:
                target_queue.task_done()
                continue
                
            # Send multiple reports for this target
            for i in range(reports_per_target):
                print(f"{Fore.YELLOW}📤 Session {session.session_id}: Sending report {i+1}/{reports_per_target} for {target}...{Style.RESET_ALL}")
                
                # Get report info for this session
                object_id, context = session.get_report_info(user_id)
                if not object_id or not context:
                    continue
                    
                # Submit report
                session.submit_report(object_id, context, report_reason)
                
                # Delay before next report
                if i < reports_per_target - 1:
                    time.sleep(delay)
            
            # Mark target as processed
            target_queue.task_done()
            
            # Small delay before next target
            time.sleep(delay * 2)

if __name__ == "__main__":
    reporter = InstagramReporter()
    reporter.start_reporting()