import os
from flask import Flask, request, jsonify
import requests
import json
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)  # CORS এনাবল করুন

# হেডার্স ডিকশনারি
karar_droms = {
    "accept": "*/*",
    "accept-language": "ar-EG,ar;q=0.9,en-US;q=0.8,en;q=0.7",
    "sec-ch-prefers-color-scheme": "dark",
    "sec-ch-ua": "\"Chromium\";v=\"139\", \"Not;A=Brand\";v=\"99\"",
    "sec-ch-ua-full-version-list": "\"Chromium\";v=\"139.0.7339.0\", \"Not;A=Brand\";v=\"99.0.0.0\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-model": "\"\"",
    "sec-ch-ua-platform": "\"Linux\"",
    "sec-ch-ua-platform-version": "\"\"",
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "x-asbd-id": "359341",
    "x-ig-app-id": "936619743392459",
    "x-ig-www-claim": "0",
    "x-requested-with": "XMLHttpRequest",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
}

def karar(d, *keys, default=None):
    """সেফ ডিকশনারি এক্সেস"""
    cur = d
    for k in keys:
        if cur is None:
            return default
        if isinstance(cur, dict) and k in cur:
            cur = cur[k]
        else:
            return default
    return cur

def get_instagram_profile(username):
    """ইনস্টাগ্রাম প্রোফাইল তথ্য সংগ্রহ"""
    url = f"https://www.instagram.com/api/v1/users/web_profile_info/?username={username}"
    
    try:
        resp = requests.get(url, headers=karar_droms, timeout=10)
        
        if resp.status_code != 200:
            return {
                "ok": False,
                "error": f"HTTP Error {resp.status_code}",
                "status_code": resp.status_code
            }
            
        data = resp.json()
        
    except requests.exceptions.Timeout:
        return {"ok": False, "error": "Request timeout"}
    except requests.exceptions.RequestException as e:
        return {"ok": False, "error": f"Network error: {str(e)}"}
    except json.JSONDecodeError:
        return {"ok": False, "error": "Invalid JSON response"}

    if data.get("status") != "ok" or "data" not in data or "user" not in data["data"]:
        return {
            "ok": False,
            "error": "User not found or invalid response",
            "raw_response": data if app.debug else None
        }

    u = data["data"]["user"]
    
    info = {
        "ok": True,
        "username": karar(u, "username"),
        "full_name": karar(u, "full_name"),
        "id": karar(u, "id"),
        "biography": karar(u, "biography"),
        "external_url": karar(u, "external_url"),
        "followers": karar(u, "edge_followed_by", "count"),
        "following": karar(u, "edge_follow", "count"),
        "is_private": karar(u, "is_private"),
        "is_verified": karar(u, "is_verified"),
        "profile_pic_url": karar(u, "profile_pic_url"),
        "profile_pic_url_hd": karar(u, "profile_pic_url_hd"),
        "media_count": karar(u, "edge_owner_to_timeline_media", "count"),
        "highlights_count": karar(u, "highlight_reel_count"),
        "has_clips": karar(u, "has_clips"),
        "timestamp": datetime.now().isoformat(),
        "platform": "Instagram API",
        "requested_username": username
    }
    
    return info

@app.route('/')
def home():
    """হোমপেজ"""
    return jsonify({
        "message": "Instagram Profile API",
        "version": "1.0.0",
        "author": "sojibsite",
        "endpoints": {
            "get_profile": "/api/username/<username>",
            "get_profile_query": "/api/profile?username=USERNAME",
            "health_check": "/health"
        },
        "telegram": "@sojibsite"
    })

@app.route('/health')
def health_check():
    """হেলথ চেক এন্ডপয়েন্ট"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Instagram API Service"
    })

@app.route('/api/username/<username>')
def get_profile_by_path(username):
    """পাথ প্যারামিটার দিয়ে প্রোফাইল তথ্য"""
    if not username or username.strip() == "":
        return jsonify({
            "ok": False,
            "error": "Username is required",
            "example": "/api/username/instagram"
        }), 400
    
    result = get_instagram_profile(username.strip())
    return jsonify(result)

@app.route('/api/profile')
def get_profile_by_query():
    """ক্যোয়ারি প্যারামিটার দিয়ে প্রোফাইল তথ্য"""
    username = request.args.get('username')
    
    if not username or username.strip() == "":
        return jsonify({
            "ok": False,
            "error": "Username is required",
            "example": "/api/profile?username=instagram"
        }), 400
    
    result = get_instagram_profile(username.strip())
    return jsonify(result)

@app.errorhandler(404)
def not_found(error):
    """404 এরর হ্যান্ডলার"""
    return jsonify({
        "ok": False,
        "error": "Endpoint not found",
        "available_endpoints": [
            "/",
            "/health",
            "/api/username/<username>",
            "/api/profile?username=USERNAME"
        ]
    }), 404

@app.errorhandler(500)
def server_error(error):
    """500 এরর হ্যান্ডলার"""
    return jsonify({
        "ok": False,
        "error": "Internal server error",
        "message": "Please try again later"
    }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)