# app.py
# This is the Flask backend for the dynamic question paper generator with PDF parsing.

from flask import Flask, render_template, request, redirect, url_for
import random
import fitz  # PyMuPDF for PDF parsing
import io
import re

app = Flask(__name__)

# The QUESTION_BANK is now completely empty. It will only be populated
# by questions found in the uploaded PDF.
QUESTION_BANK = {}
ALL_QUESTIONS = []

def parse_pdf_for_questions(pdf_file):
    """
    Parses a PDF file to extract questions, marks, and COs based on a general pattern.
    
    This function uses a simple regular expression to find questions and their details.
    The pattern looks for a number followed by text (the question), then marks, and
    finally the CO. This logic is a great starting point, but may need to be
    refined to handle different PDF formats.
    """
    global QUESTION_BANK
    global ALL_QUESTIONS
    QUESTION_BANK = {
        "Q1": [], "Q2": [], "Q3": [], "Q4": [], "Q5": [], "Q6": []
    }
    ALL_QUESTIONS = []
    
    try:
        doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        
        # A more general regular expression to find questions, marks, and COs.
        # This regex looks for:
        # - A question number (e.g., "1.")
        # - The question text (non-greedy match until marks)
        # - Marks (a number)
        # - The CO (e.g., "CO 1")
        # The re.DOTALL flag allows '.' to match newlines.
        
        # This is a simplified pattern that might need adjustment for other PDFs.
        pattern = re.compile(r'(\d+)\.\s*(.*?)\s*(\d+)\s*(CO\s*\d+)', re.DOTALL)
        matches = pattern.finditer(text)
        
        for match in matches:
            q_num = match.group(1).strip()
            q_text = match.group(2).strip()
            q_marks = int(match.group(3).strip())
            q_co = match.group(4).strip()
            
            ALL_QUESTIONS.append({
                "text": q_text,
                "marks": q_marks,
                "co": q_co,
            })
            
        # The logic below groups questions into the "Q1", "Q2", etc. structure.
        # This part still needs to be manually defined to fit your paper's structure.
        if len(ALL_QUESTIONS) >= 2:
            QUESTION_BANK["Q1"] = [ALL_QUESTIONS[0]]
            QUESTION_BANK["Q2"] = [ALL_QUESTIONS[1]]
        if len(ALL_QUESTIONS) >= 4:
            QUESTION_BANK["Q3"] = [ALL_QUESTIONS[2]]
            QUESTION_BANK["Q4"] = [ALL_QUESTIONS[3]]
        if len(ALL_QUESTIONS) >= 5:
            QUESTION_BANK["Q5"] = [ALL_QUESTIONS[4]]
        if len(ALL_QUESTIONS) >= 6:
            QUESTION_BANK["Q6"] = [ALL_QUESTIONS[5]]
            
        print("Question Bank populated dynamically from PDF.")
        print(f"Found {len(ALL_QUESTIONS)} questions.")

    except Exception as e:
        print(f"Error parsing PDF: {e}")
        QUESTION_BANK = {}
        ALL_QUESTIONS = []

def generate_paper():
    """Generates a structured question paper from the global QUESTION_BANK."""
    generated_questions = {}
    
    # Logic to select questions based on your paper structure.
    # This logic assumes the parsed questions are already structured.
    # 1. Handle the "OR" logic for Q1 and Q2.
    if "Q1" in QUESTION_BANK and "Q2" in QUESTION_BANK:
        q1_or_q2_choice = random.choice(["Q1", "Q2"])
        generated_questions["1"] = QUESTION_BANK[q1_or_q2_choice]
    elif "Q1" in QUESTION_BANK:
        generated_questions["1"] = QUESTION_BANK["Q1"]
    elif "Q2" in QUESTION_BANK:
        generated_questions["1"] = QUESTION_BANK["Q2"]
    
    # 2. Handle the "OR" logic for Q3 and Q4.
    if "Q3" in QUESTION_BANK and "Q4" in QUESTION_BANK:
        q3_or_q4_choice = random.choice(["Q3", "Q4"])
        generated_questions["2"] = QUESTION_BANK[q3_or_q4_choice]
    elif "Q3" in QUESTION_BANK:
        generated_questions["2"] = QUESTION_BANK["Q3"]
    elif "Q4" in QUESTION_BANK:
        generated_questions["2"] = QUESTION_BANK["Q4"]
        
    # 3. Add the remaining mandatory questions (Q5 and Q6) to the paper.
    if "Q5" in QUESTION_BANK:
        generated_questions["3"] = QUESTION_BANK["Q5"]
    if "Q6" in QUESTION_BANK:
        generated_questions["4"] = QUESTION_BANK["Q6"]
    
    total_marks = 0
    for q_list in generated_questions.values():
        for sub_q in q_list:
            total_marks += sub_q.get("marks", 0)
            
    return generated_questions, total_marks

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate_paper', methods=['POST'])
def generate_paper_route():
    if 'question_bank_file' not in request.files:
        return redirect(url_for('index'))
    
    file = request.files['question_bank_file']
    
    if file.filename == '':
        return redirect(url_for('index'))
    
    if file:
        parse_pdf_for_questions(file)
        
        if not any(QUESTION_BANK.values()):
            return render_template('error.html', message="Failed to parse the PDF. Please check the file format.")
            
        generated_questions, total_marks = generate_paper()
        return render_template('paper.html', questions=generated_questions, total_marks=total_marks)
    
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
