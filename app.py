import os
import time
import re
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import docx2txt
import PyPDF2

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}
MAX_TEXT_LENGTH = 10000  # Limit extracted text length

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file_with_timestamp(base_name, file):
    ext = file.filename.rsplit('.', 1)[1].lower()
    timestamp = int(time.time())
    filename = secure_filename(f"{base_name}_{timestamp}.{ext}")
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    app.logger.info(f"Saved file: {filename}")
    return filepath

def find_latest_file(base_name):
    files = []
    for ext in ALLOWED_EXTENSIONS:
        for f in os.listdir(app.config['UPLOAD_FOLDER']):
            if f.startswith(base_name + "_") and f.endswith(ext):
                files.append(f)
    if not files:
        return None
    files = sorted(files, key=lambda f: os.path.getmtime(os.path.join(app.config['UPLOAD_FOLDER'], f)), reverse=True)
    latest_file = os.path.join(app.config['UPLOAD_FOLDER'], files[0])
    app.logger.info(f"Latest file for {base_name}: {files[0]}")
    return latest_file

def extract_text(file_path):
    ext = file_path.rsplit('.', 1)[1].lower()
    text = ""
    try:
        if ext == 'pdf':
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + " "
        elif ext == 'docx':
            text = docx2txt.process(file_path)
        elif ext == 'txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
    except Exception as e:
        app.logger.error(f"Error extracting text from {file_path}: {e}")
        return ""

    if len(text) > MAX_TEXT_LENGTH:
        text = text[:MAX_TEXT_LENGTH]

    return text.lower()

def clean_and_tokenize(text):
    text = text.lower()
    text = re.sub(r'[^a-z\s]', '', text)
    words = text.split()
    return set(words)

def calculate_relevance(jd_text, resume_text):
    jd_words = clean_and_tokenize(jd_text)
    resume_words = clean_and_tokenize(resume_text)
    common_words = jd_words.intersection(resume_words)
    missing_words = jd_words - resume_words

    if not jd_words:
        return 0, [], []

    score = len(common_words) / len(jd_words)
    return round(score * 100, 2), sorted(common_words), sorted(missing_words)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload_jd', methods=['POST'])
def upload_jd():
    if 'jdFile' not in request.files:
        return jsonify({'error': 'No Job Description file part'}), 400

    file = request.files['jdFile']
    if file.filename == '':
        return jsonify({'error': 'No selected Job Description file'}), 400

    if file and allowed_file(file.filename):
        save_file_with_timestamp('job_description', file)
        return jsonify({'message': 'Job Description uploaded successfully'}), 200

    return jsonify({'error': 'Job Description file type not allowed'}), 400

@app.route('/upload_resume', methods=['POST'])
def upload_resume():
    if 'resumeFile' not in request.files:
        return jsonify({'error': 'No Resume file part'}), 400

    file = request.files['resumeFile']
    if file.filename == '':
        return jsonify({'error': 'No selected Resume file'}), 400

    if file and allowed_file(file.filename):
        save_file_with_timestamp('resume', file)
        return jsonify({'message': 'Resume uploaded successfully'}), 200

    return jsonify({'error': 'Resume file type not allowed'}), 400

@app.route('/compare', methods=['POST'])
def compare():
    jd_path = find_latest_file('job_description')
    resume_path = find_latest_file('resume')

    if not jd_path or not resume_path:
        return jsonify({'error': 'Please upload both Job Description and Resume first.'}), 400

    jd_text = extract_text(jd_path)
    resume_text = extract_text(resume_path)

    score, common_words, missing_words = calculate_relevance(jd_text, resume_text)

    return jsonify({
        'relevance_score': score,
        'message': f'The resume matches {score}% of the job description keywords.',
        'common_keywords': common_words[:20],
        'missing_keywords': missing_words[:20]
    })

if __name__ == '__main__':
    app.run(debug=True)
