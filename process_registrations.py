#!/usr/bin/env python3
"""
Process new client registrations
Creates sub-agents and sends welcome messages
"""

import json
import subprocess
import requests
import os

REGISTRATIONS_FILE = "/Users/geowmai/.openclaw/workspace/client-onboarding/pending_registrations.json"
GATEWAY_URL = "http://localhost:18789"
MESSAGE_TEMPLATE = {
    "welcome": """Hi {name}! 👋

Welcome to GEO Securities! 你既專屬 AI 助手已經整好喇！

我既功能：
- 查詢股票市場資訊
- 保險產品資料 (AXA, Manulife, etc.)
- 解答日常問題

點樣用我：
1. 直接問我問題
2. 例如：「AXA 危疾保險有咩plan？」
3. 例如：「今日恒生指數點？」

有咩可以幫到你？🦞""",
    
    "guideline": """📖 GEO AI 助手用戶指南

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
- 「我想預約聽日既會議」

有咩問我就問喇！🦞"""
}

def load_registrations():
    """Load registrations from file"""
    try:
        with open(REGISTRATIONS_FILE, 'r') as f:
            return json.load(f)
    except:
        return []

def save_registrations(data):
    """Save registrations to file"""
    with open(REGISTRATIONS_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def create_sub_agent(client_name, client_phone):
    """Create sub-agent via OpenClaw"""
    # This would call sessions_spawn API
    # For now, return the planned command
    agent_id = client_phone.replace("+", "").replace(" ", "").lower()
    
    # Command to create sub-agent (to be run by Katrina)
    command = f"""sessions_spawn(
        task="You are an AI assistant for {client_name} (Phone: {client_phone}). 
        Your role is to help with:
        - Stock market information and analysis
        - Insurance product queries (using insurance-rag MCP tools)
        - General questions
        
        Be professional, helpful, and respond in Chinese (Cantonese) or English.",
        taskName="{agent_id}-agent",
        runtime="subagent",
        context="isolated",
        cleanup="keep"
    )"""
    
    return {
        "agent_id": agent_id,
        "command": command,
        "status": "ready"
    }

def send_whatsapp_message(phone, message):
    """Send WhatsApp message via OpenClaw"""
    # This would be handled by Katrina using the message tool
    return {
        "phone": phone,
        "message": message,
        "status": "ready_to_send"
    }

def process_registrations():
    """Process all pending registrations"""
    registrations = load_registrations()
    processed = []
    
    for reg in registrations:
        if reg.get('status') == 'pending':
            name = reg.get('name', 'Client')
            phone = reg.get('phone', '')
            email = reg.get('email', '')
            
            # Create sub-agent
            agent = create_sub_agent(name, phone)
            
            # Prepare welcome message
            welcome_msg = MESSAGE_TEMPLATE['welcome'].format(name=name)
            
            # Prepare guideline message
            guideline_msg = MESSAGE_TEMPLATE['guideline'].format(name=name)
            
            # Mark as processed
            reg['status'] = 'processed'
            reg['agent'] = agent
            reg['welcome_message'] = welcome_msg
            reg['guideline_message'] = guideline_msg
            
            print(f"✅ Processed: {name} ({phone})")
            print(f"   - Agent ID: {agent['agent_id']}")
            print(f"   - Welcome: ✅")
            print(f"   - Guideline: ✅")
        
        processed.append(reg)
    
    save_registrations(processed)
    return processed

if __name__ == '__main__':
    print("Processing registrations...")
    result = process_registrations()
    print(f"\nTotal: {len(result)} registrations")
