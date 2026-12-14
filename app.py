import os
from flask import Flask, request, jsonify, render_template_string
from google import genai
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Initialize the Gemini Client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Social Genius AI - Meta Ad Generator</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-900 text-slate-100 min-h-screen py-10 px-4">
    <div class="max-w-3xl mx-auto">
        <header class="text-center mb-10">
            <h1 class="text-4xl font-extrabold text-blue-400">⚡ Social Genius AI</h1>
            <p class="text-slate-400 mt-2">Generate high-converting Meta Ads, angles, and targeting in 10 seconds.</p>
        </header>

        <div class="text-center my-4">
            <a href="https://buy.polar.sh/polar_cl_YpV6u8JUlos2AuE1lsWsmw0sEBkAzsSjx7UWvOC95oc" target="_blank" class="inline-block bg-emerald-500 hover:bg-emerald-400 text-slate-900 font-bold py-2 px-6 rounded-full transition-all shadow-lg transform hover:scale-105">
                🎁 Get Lifetime Access - Only $19
            </a>
        </div>

        <div class="bg-slate-800 p-6 rounded-2xl border border-slate-700 shadow-xl">
            <div class="space-y-4">
                <div>
                    <label class="block text-sm font-semibold text-slate-300 mb-2">Product or Service Name</label>
                    <input id="productName" type="text" placeholder="e.g., Lumina Smart Water Bottle" class="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-slate-100 focus:outline-none focus:border-blue-500">
                </div>
                <div>
                    <label class="block text-sm font-semibold text-slate-300 mb-2">Target Audience & Problem It Solves</label>
                    <textarea id="productDesc" rows="3" placeholder="e.g., Helps busy remote workers drink 2L of water daily with smart glowing reminders." class="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-slate-100 focus:outline-none focus:border-blue-500"></textarea>
                </div>
                <button id="generateBtn" onclick="generateAds()" class="w-full bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 px-4 rounded-lg transition-colors shadow-lg">
                    <span id="btnText">Generate High-ROI Ad Campaign</span>
                    <span id="btnLoader" class="hidden">Generating high-converting campaigns...</span>
                </button>
            </div>
        </div>

        <div id="results" class="mt-8 space-y-6 hidden">
            <!-- Output will be dynamically inserted here -->
        </div>
    </div>

    <script>
        async function generateAds() {
            const name = document.getElementById('productName').value;
            const desc = document.getElementById('productDesc').value;
            const btn = document.getElementById('generateBtn');
            const btnText = document.getElementById('btnText');
            const btnLoader = document.getElementById('btnLoader');
            const resultsDiv = document.getElementById('results');

            if (!name || !desc) {
                alert('Please fill in both fields!');
                return;
            }

            btn.disabled = true;
            btnText.classList.add('hidden');
            btnLoader.classList.remove('hidden');

            try {
                const response = await fetch('/generate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, desc })
                });
                const data = await response.json();
                
                resultsDiv.innerHTML = `
                    <div class="bg-slate-800 p-6 rounded-2xl border border-slate-700 shadow-xl space-y-4">
                        <h3 class="text-xl font-bold text-emerald-400">🔥 High-Converting Ad Hooks</h3>
                        <p class="text-slate-300">${data.hooks}</p>
                    </div>
                    <div class="bg-slate-800 p-6 rounded-2xl border border-slate-700 shadow-xl space-y-4">
                        <h3 class="text-xl font-bold text-blue-400">✍️ Primary Ad Copy</h3>
                        <p class="text-slate-300 whitespace-pre-line">${data.copy}</p>
                    </div>
                    <div class="bg-slate-800 p-6 rounded-2xl border border-slate-700 shadow-xl space-y-4">
                        <h3 class="text-xl font-bold text-purple-400">🎯 Recommended Meta Audience Targeting</h3>
                        <p class="text-slate-300"><strong>Demographics:</strong> ${data.demographics}</p>
                        <p class="text-slate-300"><strong>Interests:</strong> ${data.interests}</p>
                    </div>
                `;
                resultsDiv.classList.remove('hidden');
            } catch (err) {
                alert('Error generating ad campaign. Check server console.');
            } finally {
                btn.disabled = false;
                btnText.classList.remove('hidden');
                btnLoader.classList.add('hidden');
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(TEMPLATE)

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    product_name = data.get('name')
    product_desc = data.get('desc')

    prompt = f"Generate 3 high-converting ad hooks, 1 primary copy option, and target audience recommendations (demographics & interest tags) for: {product_name}. Context: {product_desc}. Format as JSON with keys: 'hooks', 'copy', 'demographics', 'interests'."

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config={
            'response_mime_type': 'application/json',
        }
    )
    return response.text

if __name__ == '__main__':
    app.run(debug=True)