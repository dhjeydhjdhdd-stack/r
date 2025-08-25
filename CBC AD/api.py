from flask import Flask, jsonify, request
from seleniumbase import Driver
import threading
import uuid

app = Flask(__name__)

results = {}

def solve_captcha(result_id, url, captcha_proxy=None, max_retries=5):
    retry_count = 0

    while retry_count < max_retries:
        try:
            if captcha_proxy:
                driver = Driver(uc=True, agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36", headless2=False, proxy = captcha_proxy, extension_dir="solver")

            driver.uc_open_with_reconnect(url, 4)
            driver.wait_for_text_not_visible("needs to review the security", timeout=14)
            
            cookies = driver.get_cookies()
            if cookies == []:
                results[result_id] = {
                    "__cf_bm": None,
                    "cf_clearance": None
                }
                retry_count += 1
                print(f"No cookies found. Retrying {retry_count}/{max_retries}...")
            else:
                cf_clearance = cookies[0]['value']
                cf_bm = cookies[1]['value']

                results[result_id] = {
                    "__cf_bm": cf_bm,
                    "cf_clearance": cf_clearance
                }
                break
        except Exception as e:
            results[result_id] = {"error": str(e)}
            retry_count += 1
            print(f"Error encountered: {str(e)}. Retrying {retry_count}/{max_retries}...")

        finally:
            driver.quit()
        
        if retry_count >= max_retries:
            print("Max retries reached. Exiting.")

@app.route('/solve-captcha', methods=['GET'])
def api_solve_captcha():
    result_id = str(uuid.uuid4())
    url = request.args.get("url")
    captcha_proxy = request.args.get("proxy")

    if not url:
        return jsonify({"error": "URL parameter is required."}), 400

    thread = threading.Thread(target=solve_captcha, args=(result_id, url, captcha_proxy))
    thread.start()

    return jsonify({"message": "CAPTCHA solving in progress.", "result_id": result_id}), 202

@app.route('/get-result/<result_id>', methods=['GET'])
def get_result(result_id):
    if result_id in results:
        result = results[result_id]
        del results[result_id]
        return jsonify(result), 200
    else:
        return jsonify({"error": "Result not found or still processing."}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5002)
