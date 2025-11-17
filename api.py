from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import logging

# Setup
logging.basicConfig(level=logging.INFO)
app = Flask(__name__)
CORS(app)

# Initialize LLM
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
llm = None

if GROQ_API_KEY:
    try:
        from langchain_groq import ChatGroq
        llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model="llama-3.1-8b-instant",
            temperature=0.3
        )
        logging.info("✅ LLM initialized successfully")
    except ImportError:
        logging.warning("❌ langchain-groq not available")

def get_bot_response(user_message):
    """Get response without FAISS"""
    user_message_lower = user_message.lower()
    
    # Pre-defined responses
    responses = {
        "greeting": "Hey there! 👋 I'm Tara, your SLCI assistant. How can I help?",
        "services": "We offer:\n• ESI & EPF Compliance\n• Labour Law Compliances\n• HR Solutions\n• Payroll Services\n• Staffing",
        "contact": "📞 Call: +91 9999329153 or 011-41609501\n✉️ Email: contact@slci.in",
        "appointment": "📅 Book an appointment by calling +91 9999329153 or emailing contact@slci.in.",
        "hours": "🕒 Office Hours: Monday–Saturday, 9:30 AM – 6:30 PM.",
        "location": "📍 Address: 83, DSIDC Complex, Okhla Industrial Area Phase 1, New Delhi - 110020.",
        "founder": "👔 Founded by Mr. S.K. Sharma — 38+ years of experience in compliance & HR law.",
        "motto": "💼 Our Motto: 'Do Business, Not HR.'",
        "staffing": "🤝 Staffing services include recruitment, verification, and third-party manpower.",
        "industries": "🏭 We serve manufacturing, logistics, IT, healthcare, and retail industries.",
        "experience": "📚 Over 38 years of domain experience in law, compliance & HR services.",
        "policy": "🔐 **Privacy Policy**\n\n• Data We Collect: Only necessary client & compliance details\n• How We Use It: For representation, billing & communication\n• Sharing: Never sold. Shared only with consent\n• Security: Protected under confidentiality measures"
    }
    
    # Keyword mapping
    keyword_triggers = {
        "hello": "greeting", "hi": "greeting", "hey": "greeting",
        "service": "services", "what do you do": "services",
        "contact": "contact", "email": "contact", "phone": "contact", "call": "contact",
        "appointment": "appointment", "book": "appointment", "meeting": "appointment",
        "hour": "hours", "time": "hours", "open": "hours", "close": "hours",
        "location": "location", "address": "location", "where": "location",
        "founder": "founder", "owner": "founder", "started": "founder",
        "motto": "motto", "slogan": "motto", "tagline": "motto",
        "staff": "staffing", "recruitment": "staffing", "hiring": "staffing",
        "industry": "industries", "sector": "industries", "client": "industries",
        "experience": "experience", "year": "experience", "since": "experience",
        "policy": "policy", "privacy": "policy", "data": "policy", "confidential": "policy"
    }
    
    # Check for keywords
    for keyword, response_key in keyword_triggers.items():
        if keyword in user_message_lower:
            return responses.get(response_key, "I'm here to help with SLCI services!")
    
    # If LLM available, use it for complex queries
    if llm:
        try:
            prompt = f"""You are Tara, a helpful AI assistant for SLCI (Staffing & Labour Compliance India). 
            Keep responses brief and professional.

            User Question: {user_message}

            Answer:"""
            response = llm.invoke(prompt)
            return response.content
        except Exception as e:
            logging.error(f"LLM error: {e}")
    
    # Default response
    return "I'm Tara from SLCI! I can help with:\n• Services information\n• Contact details\n• Office hours\n• Location\n• Appointments\nWhat would you like to know?"

# Routes
@app.route('/')
def home():
    return jsonify({
        "message": "SLCI Chatbot API - Deployed on Vercel! 🚀",
        "status": "active",
        "llm_available": llm is not None,
        "faiss": "disabled",
        "endpoints": {
            "chat": "POST /chat",
            "health": "GET /health"
        }
    })

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "llm": "available" if llm else "unavailable"
    })

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        user_message = data.get("message", "").strip()
        session_id = data.get("session_id", "default-session")
        
        if not user_message:
            return jsonify({"error": "Message is required"}), 400
        
        # Get bot response
        bot_response = get_bot_response(user_message)
        
        return jsonify({
            "reply": bot_response,
            "session_id": session_id,
            "status": "success"
        })
        
    except Exception as e:
        logging.error(f"Chat error: {e}")
        return jsonify({
            "error": "Internal server error",
            "reply": "Sorry, I'm experiencing technical issues. Please try again."
        }), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)