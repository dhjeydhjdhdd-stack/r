from bs4 import BeautifulSoup
import tls_client
import json
import re, logging
import os
import random
from store import CookieStorage
from concurrent.futures import ThreadPoolExecutor, as_completed

class CyberBackgroundChecks:
    
    def __init__(self) -> None:
        self.current_cookies = {}
        self.current_session = tls_client.Session(
            client_identifier="chrome124",
            random_tls_extension_order=True
        )

        self.headers = {
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'accept-language': 'en-US,en;q=0.9',
            'priority': 'u=0, i',
            'sec-ch-ua': '"Not-A.Brand";v="99", "Chromium";v="124"',
            'sec-ch-ua-arch': '"x86"',
            'sec-ch-ua-bitness': '"64"',
            'sec-ch-ua-full-version': '"124.0.6367.118"',
            'sec-ch-ua-full-version-list': '"Not-A.Brand";v="99.0.0.0", "Chromium";v="124.0.6367.118"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-model': '""',
            'sec-ch-ua-platform': '"Linux"',
            'sec-ch-ua-platform-version': '"6.8.11"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'none',
            'sec-fetch-user': '?1',
            'upgrade-insecure-requests': '1',
            'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        }

        self.cookie_storage = CookieStorage()
        self.proxies = self.load_proxies()
        self.current_proxy = random.choice(self.proxies)

    def load_proxies(self):
        with open("proxies.txt", "r") as f:
            return [line.strip() for line in f if line.strip()]

    def update_cookies(self):
        self.cookie_storage.retrieve_cookies(self.current_proxy)
        self.current_cookies["__cf_bm"] = self.cookie_storage.current_cookies.get("__cf_bm", "")
        self.current_cookies["cf_clearance"] = self.cookie_storage.current_cookies.get("cf_clearance", "")

    def get_house_value(self, data_url):
        try:
            get_response = self.current_session.get(
                data_url, headers=self.headers, cookies=self.current_cookies, proxy="http://" + self.current_proxy
            ).text

            return "$" + get_response.split("Estimated Value")[1].split("$")[1].split("</strong")[0]
        except Exception:
            return "$0"
    
    def check_email(self, email):
        try:
            get_response = self.current_session.get(
                "https://www.cyberbackgroundchecks.com/email/" + email.replace("@", "_."), 
                headers=self.headers, 
                cookies=self.current_cookies,
                proxy="http://" + self.current_proxy
            ).text


            logging.info(get_response)

            if "Just a moment..." in get_response or "Sorry, you have been blocked" in get_response:
                print(f"[!] {email} - Cloudflare blocked access; Switching proxy...")
                self.current_proxy = self.get_new_proxy()
                self.update_cookies()
                return self.check_email(email)
            elif "You are being rate limited" in get_response:
                print(f"[!] {email} - IP is rate limited")
                self.current_proxy = self.get_new_proxy()
                self.update_cookies()
                return self.check_email(email)
            else:
                script_tags = BeautifulSoup(get_response, 'html.parser').find_all('script', type='application/ld+json')
                
                try:
                    get_json = json.loads(script_tags[0].string)
                    if isinstance(get_json, list) and get_json[0].get("name") is not None:
                        get_name = get_json[0].get("name")
                        get_number = get_json[0].get("telephone") if get_json and get_json[0].get("telephone") else "N/A"
                        get_address = get_json[0].get("address")[0].get("streetAddress")
                        get_age = get_response.split("<span class=\"age\">")[1].split("</span>")[0]
                        get_more_details = get_json[0].get("@id")

                        house_value = self.get_house_value(get_more_details)
                        
                        if isinstance(get_number, list):
                            get_number = get_json[0].get("telephone")[0]
                        
                            email_domains = {
                                'gmail.com': 'gmail',
                                'outlook.com': 'outlook',
                                'yahoo.com': 'yahoo',
                                'live.com': 'live',
                                'hotmail.com': 'hotmail',
                                'mail.com': 'mail',
                                'aol.com': 'aol'
                            }

                            email_domain = email.split('@')[-1]

                            if email_domain in email_domains:
                                domain_name = email_domains[email_domain]
                                file_path = f"doxes/{domain_name}.txt"
                            else:
                                file_path = "doxed.txt"
                            
                            format_line = f"{email} | {get_name} | {get_number} | {get_address} | {get_age} | {house_value}"
                            print("[+] " + format_line)
                            with open(file_path, "a+") as writer:
                                writer.write(format_line + "\n")
                    else:
                        print(f"[-] {email} is not doxable")
                except Exception:
                    pass
        except Exception:
            pass

    def get_new_proxy(self):
        """Select a new proxy from the list."""
        return random.choice(self.proxies)

def extract_email(input_string):
    email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
    emails = re.findall(email_pattern, input_string)
    if emails:
        return emails[0]
    else:
        return None

def main():
    instance = CyberBackgroundChecks()
    instance.update_cookies()

    with open("emails.txt", "r") as reader:
        read_emails = reader.readlines()

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(instance.check_email, extract_email(email.strip())): email.strip() for email in read_emails if extract_email(email.strip())}

        for future in as_completed(futures):
            email = futures[future]
            try:
                future.result()
            except Exception as e:
                print(f"Error processing {email}: {e}")

if __name__ == "__main__":
    instance = CyberBackgroundChecks()
    instance.update_cookies()
    main()
