import requests
import time

class CookieStorage:

    def __init__(self):
        self.current_cookies = {}

    def retrieve_cookies(self, proxy):
        try:
            response = requests.get("http://127.0.0.1:5002/solve-captcha?url=https://cyberbackgroundchecks.com&proxy=http://" + proxy)
            get_result_id = response.json()['result_id']

            try:
                while True:
                    response = requests.get(f"http://127.0.0.1:5002/get-result/{get_result_id}")
                    if response.status_code == 200:
                        get_response = response.json()

                        self.current_cookies["__cf_bm"] = get_response["__cf_bm"]
                        self.current_cookies["cf_clearance"] = get_response["cf_clearance"]
                        break
                    time.sleep(1)
            except Exception as e:
                print(e)
        except Exception:
            pass