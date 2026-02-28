from flask import Flask, render_template, request, send_file, jsonify
import os
from PyPDF2 import PdfMerger
import tempfile

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Create uploads folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    """Render the main page with PDF upload form"""
    return render_template('index.html')

@app.route('/merge', methods=['POST'])
def merge_pdfs():
    """Handle PDF merge request"""
    try:
        # Check if files are in the request
        if 'pdf1' not in request.files or 'pdf2' not in request.files:
            return jsonify({'error': 'Two PDF files are required'}), 400
        
        pdf1 = request.files['pdf1']
        pdf2 = request.files['pdf2']
        
        # Validate file selection
        if pdf1.filename == '' or pdf2.filename == '':
            return jsonify({'error': 'Please select both PDF files'}), 400
        
        # Validate file extensions
        if not (pdf1.filename.lower().endswith('.pdf') and pdf2.filename.lower().endswith('.pdf')):
            return jsonify({'error': 'Both files must be PDF files'}), 400
        
        # Save uploaded files temporarily
        pdf1_path = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_pdf1.pdf')
        pdf2_path = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_pdf2.pdf')
        
        pdf1.save(pdf1_path)
        pdf2.save(pdf2_path)
        
        # Merge PDFs
        merger = PdfMerger()
        merger.append(pdf1_path)
        merger.append(pdf2_path)
        
        # Save merged PDF
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], 'merged.pdf')
        merger.write(output_path)
        merger.close()
        
        # Clean up temporary files
        os.remove(pdf1_path)
        os.remove(pdf2_path)
        
        # Send the merged PDF to user
        return send_file(
            output_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='merged_document.pdf'
        )
    
    except Exception as e:
        return jsonify({'error': f'Error merging PDFs: {str(e)}'}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'OK'}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
