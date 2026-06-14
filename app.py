import os
import requests
from flask import Flask, jsonify, request

app = Flask(__name__)
HEADERS = {"User-Agent": "Mozilla/5.0"}

# TinyURL free API (no key, returns short link as plain text)
TINYURL_API = "https://tinyurl.com/api-create.php?url={}"

@app.route('/shorten', methods=['GET'])
def shorten():
    url = request.args.get('url', '').strip()
    if not url:
        return jsonify({
            "error": "URL parameter required, e.g., /shorten?url=https://example.com",
            "credit": "@HYPERMX7"
        }), 400

    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url

    try:
        resp = requests.get(TINYURL_API.format(url), headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            short_url = resp.text.strip()  # plain text short link
            if short_url and short_url.startswith("http"):
                return jsonify({
                    "original_url": url,
                    "short_url": short_url,
                    "source": "TinyURL (free)",
                    "credit": "@HYPERMX7"
                })
            else:
                return jsonify({
                    "error": "TinyURL returned invalid response",
                    "credit": "@HYPERMX7"
                }), 502
        else:
            # Fallback to is.gd if TinyURL fails
            try:
                resp2 = requests.get(f"https://is.gd/create.php?format=simple&url={url}", timeout=5)
                if resp2.status_code == 200 and resp2.text.strip().startswith("http"):
                    return jsonify({
                        "original_url": url,
                        "short_url": resp2.text.strip(),
                        "source": "is.gd (fallback)",
                        "credit": "@HYPERMX7"
                    })
            except Exception:
                pass
            return jsonify({
                "error": f"Shortener APIs returned status {resp.status_code}",
                "credit": "@HYPERMX7"
            }), 502
    except requests.exceptions.Timeout:
        return jsonify({
            "error": "Shortener API timeout",
            "credit": "@HYPERMX7"
        }), 504
    except Exception as e:
        return jsonify({
            "error": f"Request failed: {str(e)}",
            "credit": "@HYPERMX7"
        }), 500

@app.route('/')
def home():
    return jsonify({
        "app": "URL Shortener API (TinyURL + is.gd)",
        "credit": "@HYPERMX7",
        "usage": "/shorten?url=https://example.com"
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)