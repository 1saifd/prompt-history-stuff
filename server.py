from flask import Blueprint, Flask, request, jsonify
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_sqlalchemy import SQLAlchemy
import ollama
import logging

# Create blueprint without a prefix
auth_bp = Blueprint("auth_bp", __name__)

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'your_jwt_secret_key'
CORS(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')

# Initialize the database once at import time
with app.app_context():
    db.create_all()

# Configure logging
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

# Configure proper CORS to allow credentials
CORS(
    app,
    resources={r"/*": {"origins": "http://localhost:3000"}},
    allow_headers=["Content-Type", "Authorization", "Accept"],
    supports_credentials=True
)

# Authentication routes
@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['first_name', 'last_name', 'email', 'username', 'password']
    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400
    
    # Check if user already exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({"error": "Username already exists"}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"error": "Email already exists"}), 400

    # Create new user
    hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    new_user = User(
        first_name=data['first_name'],
        last_name=data['last_name'],
        email=data['email'],
        username=data['username'],
        password=hashed_password
    )
    
    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({"message": "User created successfully"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@auth_bp.route('/signin', methods=['POST'])
def signin():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    user = User.query.filter_by(username=username).first()
    
    # Debug log
    if not user:
        print(f"User not found: {username}")
        return jsonify({"error": "Invalid credentials"}), 401
        
    if user and bcrypt.check_password_hash(user.password, password):
        access_token = create_access_token(identity={'username': user.username, 'first_name': user.first_name})
        return jsonify(access_token=access_token), 200
    else:
        print(f"Password check failed for user: {username}")
        return jsonify({"error": "Invalid credentials"}), 401

@app.route('/protected', methods=['GET'])
@jwt_required()
def protected():
    current_user = get_jwt_identity()
    return jsonify(logged_in_as=current_user), 200

def format_to_bullets(text, aspect):
    format_prompt = f"""Convert this text into 3-5 clear bullet points for {aspect}:\n\n{text}

Please format exactly like this example, using bullet points (•):

• First important point goes here\n
• Second important point goes here\n
• Third important point goes here\n

Do not add any headers, titles, or additional text."""

    response = ollama.chat(
        model="structured-analysis-assistant:latest",
        messages=[
            {"role": "user", "content": format_prompt},
        ],
    )
    return response["message"]["content"]

def extract_use_case_info(text):
    prompt = f"""Analyze this concept and extract use case diagram information in JSON format:
    {text}
    
    Return ONLY a valid JSON object with no explanations before or after, exactly in this format:
    {{
        "actors": ["Actor1", "Actor2"],
        "use_cases": ["Use Case 1", "Use Case 2"],
        "relationships": [
            {{"actor": "Actor1", "use_cases": ["Use Case 1"]}}
        ]
    }}"""

    response = ollama.chat(
        model="llama3.2:latest",
        messages=[
            {"role": "user", "content": prompt},
        ],
    )
    
    content = response["message"]["content"]
    
    # Try to extract JSON from the response if it's not pure JSON
    if not content.strip().startswith('{'):
        import re
        json_match = re.search(r'({[\s\S]*})', content)
        if json_match:
            content = json_match.group(1)
    
    return content


@app.route('/api/use-case-diagram', methods=['POST'])
def generate_use_case():
    try:
        data = request.get_json()
        user_prompt = data.get('prompt')
        
        if not user_prompt:
            return jsonify({"error": "No prompt provided"}), 400

        use_case_data = extract_use_case_info(user_prompt)
        
        # Try to validate it's proper JSON
        import json
        try:
            # Just to validate it's proper JSON
            json.loads(use_case_data)
            return jsonify({"diagram_data": use_case_data})
        except json.JSONDecodeError as e:
            # If not valid JSON, create a simple default structure
            default_data = {
                "actors": ["User"],
                "use_cases": ["Main Function"],
                "relationships": [{"actor": "User", "use_cases": ["Main Function"]}]
            }
            return jsonify({"diagram_data": json.dumps(default_data), 
                          "error": "Could not generate valid diagram data"})
    
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_prompt = data.get('prompt')
        
        if not user_prompt:
            return jsonify({"error": "No prompt provided"}), 400
            
        logger.debug(f"Received prompt: {user_prompt}")

        prompts = {
            "risks": f"What are the potential risks and security concerns for this application concept: {user_prompt}",
            "use_cases": f"What are the main use cases and applications for this concept: {user_prompt}",
            "recommendations": f"What are the key recommendations for implementing this concept: {user_prompt}",
            "stakeholders": f"Who are the key stakeholders for this proposed solution: {user_prompt}",
        }
    
        responses = {}

        for aspect, prompt in prompts.items():
            # Get initial response
            initial_response = ollama.chat(
                model="llama3.2:latest",
                messages=[
                    {"role": "user", "content": prompt},
                ],
            )
            # Format the response into bullet points
            formatted_response = format_to_bullets(initial_response["message"]["content"], aspect)
            responses[aspect] = formatted_response

        return jsonify(responses)
    
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/suggested-questions', methods=['POST'])
def suggest_questions():
    try:
        data = request.get_json()
        user_prompt = data.get('prompt')
        
        if not user_prompt:
            return jsonify({"error": "No prompt provided"}), 400
        
        prompt = f"""Based on this concept description, generate 5 important questions a user might want to ask:
        {user_prompt}
        
        Return ONLY a valid JSON array of question strings with no explanations before or after, exactly like this:
        ["Question 1?", "Question 2?", "Question 3?", "Question 4?", "Question 5?"]
        
        Make sure each question is specific, insightful, and directly related to understanding or implementing the concept.
        """

        response = ollama.chat(
            model="llama3.2:latest",
            messages=[
                {"role": "user", "content": prompt},
            ],
        )
        
        content = response["message"]["content"]
        
        # Try to extract JSON from the response if it's not pure JSON
        if not content.strip().startswith('['):
            import re
            json_match = re.search(r'(\[[\s\S]*\])', content)
            if json_match:
                content = json_match.group(1)
        
        # Try to validate it's proper JSON
        import json
        try:
            questions = json.loads(content)
            return jsonify({"suggested_questions": questions})
        except json.JSONDecodeError as e:
            # If not valid JSON, create a default set of questions
            default_questions = [
                "What are the main benefits of this concept?",
                "How can this be implemented technically?",
                "What resources are needed for this project?",
                "What are the potential challenges?",
                "How can progress be measured?"
            ]
            return jsonify({"suggested_questions": default_questions,
                          "error": "Could not generate valid questions"})
    
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/answer-question', methods=['POST'])
def answer_question():
    try:
        data = request.get_json()
        concept = data.get('concept')  # Original concept description
        question = data.get('question')  # Selected or custom question
        
        if not concept or not question:
            return jsonify({"error": "Both concept and question must be provided"}), 400
        
        prompt = f"""Based on this concept:
        {concept}
        
        Please answer this question thoroughly but concisely:
        {question}
        
        Provide a well-structured, informative response with key points and practical insights.
        """

        response = ollama.chat(
            model="llama3.2:latest",
            messages=[
                {"role": "user", "content": prompt},
            ],
        )
        
        answer = response["message"]["content"]
        return jsonify({"answer": answer})
    
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

app.register_blueprint(auth_bp)
if __name__ == '__main__':
    app.run(debug=True, port=5001)