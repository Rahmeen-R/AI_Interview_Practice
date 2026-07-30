# Importing required modules from Flask
from flask import Flask, render_template, request

# Importing Google Generative AI client
from google import genai

# For loading environment variables securely
import os
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

# Initializing the Gemini API client with key from environment
Client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
# Creating the Flask application
app = Flask(__name__)

# Function to generate interview question + answer using Gemini
def generate_question(role, qtype):
    # Prompt sent to the AI model
    prompt = f"""Generate interview questions with answers according to job role and question type. You are an AI interview practice tool.
    Role: {role}
    Question type: {qtype}
    Format your response EXACTLY like this:
    Question: <your question here>
    Answer: <your detailed answer here>"""

    # Sending the prompt to Gemini model
    response = Client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    # Extracting the text response and cleaning markdown
    text = response.text.replace("**", "").replace("*", "")

    question = ""
    answer = ""

    # Find the position of Question: and Answer: markers (case-insensitive)
    q_idx = text.lower().find("question:")
    a_idx = text.lower().find("answer:")

    # Extract everything between "Question:" and "Answer:" as the question
    # Extract everything after "Answer:" as the answer (multi-line supported)
    if q_idx != -1 and a_idx != -1 and a_idx > q_idx:
        question = text[q_idx + len("question:"):a_idx].strip()
        answer = text[a_idx + len("answer:"):].strip()
    elif a_idx != -1:
        answer = text[a_idx + len("answer:"):].strip()
    else:
        # Fallback if Gemini didn't follow the format
        answer = text.strip()

    return question, answer


# Route for GET request → loads the page initially
@app.route("/", methods=['GET'])
def home():
    # Passing empty question/answer on first load
    return render_template("index.html", question="", answer="")


# Route for POST request → triggered when form is submitted
@app.route("/", methods=['POST'])
def submit():
    # Getting selected role and question type from form
    role = request.form.get("role")
    qtype = request.form.get("qtype")

    # Calling the AI generator function
    question, answer = generate_question(role, qtype)

    # Rendering the page again with generated Q/A
    return render_template("index.html", question=question, answer=answer)


# Running the Flask app in debug mode
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
