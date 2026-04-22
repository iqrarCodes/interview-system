from flask import Blueprint, request, jsonify
from config.db import get_db
import os, time, json
from werkzeug.utils import secure_filename
from groq import Groq
from dotenv import load_dotenv

# NEW real confidence imports
from ai.face_analysis import analyze_face_confidence
from ai.voice_analysis import analyze_voice_confidence
from ai.nlp_analysis import analyze_text_confidence
from ai.emotion_analysis import analyze_emotion

load_dotenv()
interview = Blueprint("interview", __name__)

UPLOAD_FOLDER = "uploads/videos"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize Groq client
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable not set")
groq_client = Groq(api_key=GROQ_API_KEY)

# ================= SAVE FIELD =================
@interview.route("/save-field", methods=["POST"])
def save_field():
    data = request.json or {}
    user_id = data.get("user_id")
    field = data.get("field")
    if not user_id or not field:
        return jsonify({"message": "Missing user_id or field"}), 400
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            "INSERT INTO user_preferences (user_id, field) VALUES (%s, %s)",
            (user_id, field)
        )
        db.commit()
        return jsonify({"message": "Field saved"})
    except Exception as e:
        db.rollback()
        return jsonify({"message": "Error saving field", "error": str(e)}), 500
    finally:
        cursor.close()
        db.close()

# ================= WEAK TOPICS =================
def get_weak_topics(user_id):
    if not user_id:
        return []
    db = get_db()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT topic, AVG(score) as avg_score
            FROM user_activity
            WHERE user_id = %s
            GROUP BY topic
        """, (user_id,))
        results = cursor.fetchall()
        return [r['topic'] for r in results if r['avg_score'] < 60]
    except Exception as e:
        print("Weak topic error:", e)
        return []
    finally:
        cursor.close()
        db.close()

# ================= FIRST QUESTION =================
@interview.route("/first-question", methods=["POST"])
def first_question():
    data = request.json or {}
    field = data.get("field", "web development")
    user_id = data.get("user_id")
    
    weak_topics = get_weak_topics(user_id)
    weakness_text = ""
    if weak_topics:
        weakness_text = f"The candidate previously struggled with: {', '.join(weak_topics)}. Focus on these areas."
    
    prompt = f"""
You are an AI technical interviewer for a {field} position.
{weakness_text}
Generate the very first interview question for the candidate. 
The question should be open-ended, relevant to {field}, and not too trivial.
Output only the question text (no extra words).
"""
    try:
        response = groq_client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=[{"role": "system", "content": "You are a technical interviewer."},
                      {"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=150
        )
        question = response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Groq error: {e}")
        question = f"What is your experience with {field} and what projects have you worked on?"
    return jsonify({"question": question})

# ================= NEXT QUESTION =================
@interview.route("/next-question", methods=["POST"])
def next_question():
    data = request.json or {}
    field = data.get("field", "web development")
    previous_question = data.get("previous_question", "")
    previous_answer = data.get("previous_answer", "")
    history = data.get("history", [])
    
    prompt = f"""
You are an AI interviewer for a {field} position.
The candidate just answered:
Question: {previous_question}
Answer: {previous_answer}

Previous conversation:
{json.dumps(history, indent=2)}

Now generate the next relevant follow‑up question based on the candidate's answer.
- Ask for clarification, deeper technical details, or practical examples.
- Do NOT repeat previous questions.
- Keep the question concise (max 25 words).
Output only the question text.
"""
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": "You are a technical interviewer."},
                      {"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=150
        )
        next_q = response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Groq error: {e}")
        next_q = f"Can you elaborate on your experience with {field}?"
    return jsonify({"question": next_q})

# ================= UPLOAD VIDEO =================
@interview.route("/upload-video", methods=["POST"])
def upload_video():
    if "video" not in request.files:
        return jsonify({"message": "No video uploaded"}), 400
    video = request.files["video"]
    filename = f"{int(time.time())}.webm"
    filename = secure_filename(filename)
    path = os.path.join(UPLOAD_FOLDER, filename)
    video.save(path)
    return jsonify({"message": "Uploaded", "video_path": path})

# ================= ANALYZE (REAL CONFIDENCE SCORES) =================
@interview.route("/analyze", methods=["POST"])
def analyze():
    data = request.json or {}
    text = data.get("text", "")
    video_path = data.get("video_path", "")
    user_id = data.get("user_id")
    question = data.get("question", "")
    
    print(f"🔍 Analyzing video: {video_path}")
    print(f"📝 Answer text: {text[:100]}...")
    
    try:
        # Real confidence scores from the new modules
        face_conf = analyze_face_confidence(video_path)    # 0-100
        voice_conf = analyze_voice_confidence(video_path)  # 0-100
        text_conf = analyze_text_confidence(text)          # 0-100 (Groq LLM)
        emotion = analyze_emotion(video_path)              # happy/neutral/sad/angry

        # Final confidence formula (30% face, 30% voice, 40% text)
        final_confidence = int((face_conf * 0.3) + (voice_conf * 0.3) + (text_conf * 0.4))
        
        # Penalty for very low face or voice
        if face_conf < 40:
            final_confidence -= 10
        if voice_conf < 40:
            final_confidence -= 10
        final_confidence = max(0, min(100, final_confidence))
        
        # For backward compatibility, also provide an overall "score"
        overall_score = final_confidence

        # Save user activity
        topic = extract_topic(question)
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO user_activity (user_id, question, score, topic)
            VALUES (%s, %s, %s, %s)
        """, (user_id, question, overall_score, topic))
        db.commit()
        cursor.close()
        db.close()
        
        return jsonify({
            "voice": voice_conf,
            "face": face_conf,
            "emotion": emotion,
            "answer": text_conf,
            "score": overall_score,
            "confidence": final_confidence
        })
    except Exception as e:
        print(f"Analysis error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Analysis failed"}), 500

# ================= AI FEEDBACK (LLM-generated) =================
@interview.route("/ai-feedback", methods=["POST"])
def ai_feedback():
    data = request.json or {}
    conversation = data.get("conversation_history", [])
    scores = data.get("scores", {})
    field = data.get("field", "technology")
    
    if not conversation:
        return jsonify({"feedback": "No conversation data provided."})
    
    transcript = "\n".join([
        f"Q: {item['question']}\nA: {item['answer']}"
        for item in conversation
    ])
    
    prompt = f"""
You are an expert technical interviewer for {field} roles.
Based on the candidate's answers below, provide a **detailed, constructive, and personalized feedback**.
Include specific strengths, areas for improvement, and actionable advice.

**Analysis Scores (0-100):**
- Voice clarity & confidence: {scores.get('voice', 0)}
- Eye contact & smile: {scores.get('face', 0)}
- Answer quality (LLM‑scored): {scores.get('answer', 0)}
- Overall score: {scores.get('score', 0)}
- Confidence metric: {scores.get('confidence', 0)}
- Dominant emotion: {scores.get('emotion', 'neutral')}

**Candidate's answers:**
{transcript}

Write a feedback paragraph (3-5 sentences) that is encouraging but honest. Mention one specific strength from the answers, one specific weakness, and a concrete suggestion for improvement. Keep tone professional and supportive.
"""
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a helpful interview coach."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=300
        )
        feedback = response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Groq feedback error: {e}")
        feedback = generate_fallback_feedback(scores.get('score', 0), scores.get('confidence', 0), scores.get('emotion', 'neutral'))
    
    return jsonify({"feedback": feedback})

def generate_fallback_feedback(score, confidence, emotion):
    if score >= 80:
        msg = "Excellent performance! "
    elif score >= 60:
        msg = "Good job, but there's room for improvement. "
    else:
        msg = "Needs significant practice. "
    if confidence < 60:
        msg += "Work on speaking with more confidence and maintaining eye contact. "
    if emotion == "sad":
        msg += "Try to smile more – it improves engagement."
    return msg

def extract_topic(question):
    q = question.lower()
    if "react" in q: return "react"
    if "api" in q: return "api"
    if "css" in q: return "css"
    if "sql" in q: return "database"
    if "ml" in q or "machine" in q: return "ml"
    if "data" in q: return "data"
    if "security" in q: return "security"
    return "general"