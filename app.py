from flask import Flask, request, jsonify
from pytesseract import pytesseract
from pdfminer.high_level import extract_text
from io import BytesIO
from PIL import Image 
from openai import OpenAI

app = Flask(__name__)
client = OpenAI(api_key="",)
# Path to Tesseract executable
pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

@app.route('/')
def home():
    return """
    <!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Medical App</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@700&family=Lato:wght@900&display=swap" rel="stylesheet">
    <style>
        body {
            margin: 0;
            padding: 0;
            height: 100vh;
            background-image: url('https://www.gethow.org/wp-content/uploads/2016/12/medical.jpg');
            background-size: cover;
            background-position: center;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        #container {
            display: flex;
            justify-content: center;
            align-items: center;
            width: 80%;
            height:500px;
            max-width: 1200px;
            background-color: rgba(255, 255, 255, 0.8);
            border-radius: 10px;
            overflow: hidden;
        }
        #left-section {
            padding: 20px;
            justify-content: center;
            align-items: center;
            width:40%;
        }
        #left-section img {
            max-width: 100%;
            max-height: 100%;
        }
        #left-section .text-overlay {
            position: absolute;
            color: white;
            text-align: center;
            font-size: 38px;
        }
        #right-section {
            flex: 1;
            padding: 20px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }
        #file-input {
            margin-bottom: 10px;
        }
        #upload-btn {
            padding: 10px 20px;
            background-color: #007bff;
            color: #fff;
            cursor: pointer;
            border: none;
            border-radius: 5px;
        }
        h1{
            font-size: 36px;
            font-weight: bold;
            color:black; /* Default color */
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2); /* Shadow effect */
            transition: text-shadow 0.3s ease; /* Smooth transition on hover */
        }
        h1:hover {
            text-shadow: 4px 4px 6px rgba(0, 0, 0, 0.3); /* Stronger shadow on hover */
        }
        .button {
            padding: 12px 24px;
            background-color: #4CAF50; /* Green */
            color: white;
            border: none;
            border-radius: 25px; /* Adjust the border radius as needed */
            cursor: pointer;
            transition: background-color 0.3s ease;
        }
        .button1 {
            padding: 10px 20px;
            background-color: grey;
            color: white;
            border: none;
            border-radius: 10px; /* Adjust the border radius as needed */
            cursor: pointer;
            transition: background-color 0.6s ease;
            
        }
        .button:hover {
            background-color: #0056b3; /* Darker shade of the original color on hover */
        }
        label{
            font-size: 35px;
        }
    </style>
    </head>
    <body>
        <div id="container">
        <div id="left-section">
       <h1>Patient Discharge Summarizer</h1>
       <img src="https://www.gethow.org/wp-content/uploads/2016/12/medical.jpg" alt="Image">
       <br>
       <div class="txt">
       <h3>Summarize your medical discharge report with ease and get the important points</h3>
        </div>
        </div>
        <div id="right-section">
        <form action="/extract_text1" method="post" enctype="multipart/form-data">
            <label for="files">Choose an image or PDF file:</label><br>
            <br>
            <br>
            <input type="file" id="files" name="files" accept="image/*,.pdf" multiple><br><br>
            <center><input type="submit" class="button" value="Get Summarized Report"></center>
        </form>
        </div>
        </div>
    </body>
    </html>
    """


@app.route('/extract_text1', methods=['POST'])
def extract_text1():
    prompt = "From the above text,Extract the patient name ,extract health issue and give in simple understandable term not in medical terms, extract age of the patient ,extract gender of the patient ,extract the exact date of appointment and also the next follow up data . Make it simpler as much as possible.Do not add anything on your own,if no detail leave blank .Provide the output like 'Patient Name:value,Age:value,Gender:value,Diagnosis:value,Treatment:value,Admitted Date:value,Follow-up date:value' "
    files = request.files.getlist('files')

    results = []
    sty=[]
    for file in files:
        if file.filename.endswith('.pdf'):
            try:
                with BytesIO(file.read()) as file_stream:
                    pdf_text = extract_text(file_stream)
                report = pdf_text
            except Exception as e:
                return "ok"
        else:
            try:
                image_text = pytesseract.image_to_string(Image.open(file))
                report = image_text
            except Exception as e:
                return jsonify({'message': 'Error processing image:', 'error': str(e)}), 500
        
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": report + prompt}]
            )
            results.append(response.choices[0].message.content)
        except Exception as e:
            return jsonify({'message': 'Error summarizing text:', 'error': str(e)}), 500

    # Constructing the HTML for the table
    sty.append(results[len(results)-1])
    table_content="""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Styled Table</title>
    <style>
        table {
            border-collapse: collapse;
            width: 80%;
            margin: 20px auto;
            border: 1px solid #007bff; /* Blue border */
        }

        th, td {
            border: 1px solid #007bff; /* Blue border */
            padding: 8px;
            text-align: left;
        }

        th {
            background-color: #007bff; /* Blue background */
            color: white; /* White text */
        }

        tr:nth-child(even) {
            background-color: #f2f2f2; /* Light gray background for even rows */
        }

        tr:hover {
            background-color: #cce5ff; /* Light blue background on hover */
        }

        td[colspan="2"] {
            text-align: center;
            font-weight: bold;
        }
        h1{
            font-size: 36px;
            font-weight: bold;
            color:black; /* Default color */
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2); /* Shadow effect */
            transition: text-shadow 0.3s ease; /* Smooth transition on hover */
        }
        h1:hover {
            text-shadow: 4px 4px 6px rgba(0, 0, 0, 0.3); /* Stronger shadow on hover */
        }
    </style>
    </head>
    <body>
    <center><h1>Your Summarized Discharge Report:</h1><center>"""
    table_content += "<table border='1'>"
    table_content += "<tr><th>Attribute</th><th>Value</th></tr>"
    for result in sty:
        # Splitting the content into key-value pairs
        key_value_pairs = result.split("\n")
        for pair in key_value_pairs:
            key, value = pair.split(":")
            table_content += f"<tr><td>{key.strip()}</td><td>{value.strip()}</td></tr>"
    table_content += "</table>"

    table_content+= """</body>
</html>"""
    print(table_content)

    return table_content

if __name__ == '__main__':
    app.run(debug=True)

