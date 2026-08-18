#!/usr/bin/env python3
"""
GEO Client Onboarding Server
Handles form submissions and creates sub-agents for new clients
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.parse
import subprocess
import requests
import os
from datetime import datetime

# Configuration
GATEWAY_URL = "http://localhost:18789"
API_TOKEN = os.environ.get("OPENCLAW_TOKEN", "")  # Set your token
ALLOWLIST_SCRIPT = "/Users/geowmai/.openclaw/workspace/client-onboarding/add_allowlist.py"

def add_to_whatsapp_allowlist(phone_number):
    """Add phone number to WhatsApp allowlist and restart gateway"""
    try:
        # Run the script to add to allowlist
        result = subprocess.run(
            ["python3", ALLOWLIST_SCRIPT, phone_number],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Restart gateway to apply changes
            subprocess.run(["openclaw", "gateway", "restart"], capture_output=True)
            return {"success": True, "message": "Added to allowlist and restarted gateway"}
        else:
            return {"success": False, "error": result.stderr}
    except Exception as e:
        return {"success": False, "error": str(e)}

def create_sub_agent(client_name, client_phone, client_email):
    """Create a new sub-agent for the client"""
    
    task_prompt = f"""You are an AI assistant for {client_name}. Your role is to help with:
- Stock market information and analysis
- Insurance product queries (using insurance-rag MCP tools)
- General questions

Be professional, helpful, and respond in Chinese (Cantonese) or English based on user's preference."""

    # This would call OpenClaw's sessions_spawn API
    # For now, return the planned payload
    return {
        "client_name": client_name,
        "client_phone": client_phone,
        "client_email": client_email,
        "status": "ready_to_create"
    }

def send_welcome_message(phone, name):
    """Send welcome message to new client via WhatsApp"""
    
    message = f"""Hi {name}! 👋

Welcome to GEO Securities! 你既專屬 AI 助手已經整好喇！

我既功能：
- 查詢股票市場資訊
- 保險產品資料 (AXA, Manulife, etc.)
- 解答日常問題

點樣用我：
1. 直接問我問題
2. 例如：「AXA 危疾保險有咩plan？」
3. 例如：「今日恒生指數點？」

有咩可以幫到你？🦞"""

    return {
        "phone": phone,
        "message": message,
        "status": "ready_to_send"
    }

def send_user_guideline(phone, name):
    """Send user guidelines to client"""
    
    guideline = f"""📖 GEO AI 助手用戶指南

你好 {name}！以下係 Katrina 既使用教學：

━━━━━━━━━━━━━━━━━━━━━━

🤖 關於我
- 我係 GEO Securities 既 AI 助手
- 可以幫你查詢股票、保險、解答問題

━━━━━━━━━━━━━━━━━━━━━━

💻 使用既 LLM 模型
- MiniMax M2.5 (預設)
- 支援中文、英文、廣東話

━━━━━━━━━━━━━━━━━━━━━━

📋 我可以幫到你既嘢：

1. 📈 股票市場分析
   - 恆生指數走勢
   - 美股、A股分析
   - 個別股票推薦

2. 🛡️ 保險產品查詢
   - AXA 危疾、醫療
   - Manulife 儲蓄計劃
   - 保費比較

3. 📅 預約服務
   - 預約會議
   - 查詢分行

4. 💬 日常問題
   - 公司資料
   - 產品資訊

━━━━━━━━━━━━━━━━━━━━━━

💡 例子：
- 「今日恆生指數點？」
- 「AXA 康采幾多錢？」
- 「，我想預約聽日既會議」

有咩問我就問喇！🦞"""

    return {
        "phone": phone,
        "message": guideline,
        "status": "ready_to_send"
    }


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/register':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                
                # Extract form data
                name = data.get('name', '')
                phone = data.get('phone', '')
                email = data.get('email', '')
                has_computer = data.get('has_computer', 'no')
                computer_type = data.get('computer_type', [])
                
                # Save registration to file for Katrina to process
                registration_data = {
                    "name": name,
                    "phone": phone,
                    "email": email,
                    "has_computer": has_computer,
                    "computer_type": computer_type
                }
                save_registration(registration_data)
                
                # Auto-add to WhatsApp allowlist
                allowlist_result = add_to_whatsapp_allowlist(phone)
                registration_data["allowlist_added"] = allowlist_result.get("success", False)
                
                # Generate messages
                welcome_msg = send_welcome_message(phone, name)
                guideline_msg = send_user_guideline(phone, name)
                
                response = {
                    "success": True,
                    "message": "Registration successful!",
                    "data": {
                        "client": registration_data,
                        "welcome": welcome_msg,
                        "guideline": guideline_msg
                    }
                }
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
                
            except Exception as e:
                response = {"success": False, "error": str(e)}
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
        else:
            self.send_response(404)
            self.end_headers()


REGISTRATIONS_FILE = "/Users/geowmai/.openclaw/workspace/client-onboarding/pending_registrations.json"

def load_registrations():
    """Load existing registrations"""
    try:
        with open(REGISTRATIONS_FILE, 'r') as f:
            return json.load(f)
    except:
        return []

def save_registration(data):
    """Save registration to file for Katrina to process"""
    registrations = load_registrations()
    registrations.append({
        **data,
        "timestamp": str(datetime.now()),
        "status": "pending"
    })
    with open(REGISTRATIONS_FILE, 'w') as f:
        json.dump(registrations, f, indent=2)
    return registrations

def run_server(port=8081):
    server = HTTPServer(('0.0.0.0', port), Handler)
    print(f"GEO Client Onboarding Server running on port {port}")
    print(f"Registrations will be saved to: {REGISTRATIONS_FILE}")
    server.serve_forever()


if __name__ == '__main__':
    run_server()
