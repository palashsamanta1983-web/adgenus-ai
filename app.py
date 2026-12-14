import os
import json
from flask import Flask, request, jsonify, render_template_string
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Initialize Google GenAI client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AdGenius AI - Meta Ad Generator</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-900 text-slate-100 min-h-screen py-10 px-4">

  <div class="max-w-3xl mx-auto">
    <header class="text-center mb-10">
      <h1 class="text-4xl font-extrabold text-blue-400">⚡ AdGenius AI</h1>
      <p class="text-slate-400 mt-2">Generate high-converting Meta Ads, angles, and targeting in 10 seconds.</p>
    </header>
    <div class="text-center my-4">
  <a href="https://buy.polar.sh/polar_cl_YpV6u8JUlos2AuE1lsWsmw0sEBkAzsSjx7UWvOC95oc" target="_blank" class="inline-block bg-emerald-500 hover:bg-emerald-400 text-slate-900 font-bold py-2 px-6 rounded-full transition-all shadow-lg transform hover:scale-105">
    🎁 Get Lifetime Access - Only $19
  </a>
</div>


    <div class="bg-slate-800 p-6 rounded-2xl border border-slate-700 shadow-xl mb-8">
      <div class="space-y-4">
        <div>
          <label class="block text-sm font-semibold mb-1">Product or Service Name</label>
          <input id="productName" type="text" placeholder="e.g., Lumina Smart Water Bottle" class="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-blue-500">
        </div>
        <div>
          <label class="block text-sm font-semibold mb-1">Target Audience & Problem It Solves</label>
          <textarea id="productDesc" rows="3" placeholder="e.g., Helps busy remote workers drink 2L of water daily with smart glowing reminders." class="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-blue-500"></textarea>
        </div>
        <button id="generateBtn" onclick="generateAds()" class="w-full bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 rounded-lg transition-colors flex justify-center items-center">
          <span id="btnText">Generate High-ROI Ad Campaign</span>
          <span id="btnLoader" class="hidden">Generating...</span>
        </button>
      </div>
    </div>

    <div id="results" class="space-y-6 hidden">
      <!-- Generated Campaigns injected here -->
    </div>
  </div>

  <script>
    async function generateAds() {
      const name = document.getElementById('productName').value.trim();
      const desc = document.getElementById('productDesc').value.trim();
      if (!name || !desc) {
        alert("Please enter product details.");
        return;
      }

      document.getElementById('btnText').classList.add('hidden');
      document.getElementById('btnLoader').classList.remove('hidden');
      document.getElementById('results').classList.add('hidden');

      try {
        const response = await fetch('/api/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ product_name: name, description: desc })
        });
        const data = await response.json();

        if (data.error) {
          alert("Error: " + data.error);
          return;
        }

        const container = document.getElementById('results');
        container.innerHTML = 
          <div class="bg-slate-800 border border-slate-700 p-6 rounded-xl">
            <h3 class="text-lg font-bold text-blue-400 mb-2">🎯 Recommended Meta Audience Targeting</h3>
            <p class="text-sm text-slate-300"><strong>Demographics:</strong> ${data.targeting.demographics}</p>
            <p class="text-sm text-slate-300 mt-1"><strong>Interests:</strong> ${data.targeting.interests.join(', ')}</p>
          </div>
        ;

        data.variations.forEach((v, idx) => {
          container.innerHTML += `
            <div class="bg-slate-800 border border-slate-700 p-6 rounded-xl">
<span class="inline-block bg-blue-900/60 text-blue-300 text-xs px-2.5 py-1 rounded font-semibold mb-3">Angle ${idx + 1}: ${v.angle}</span>
              <p class="text-sm font-semibold text-slate-400">Scroll-Stopping Hook:</p>
              <p class="font-bold text-white mb-3">"${v.hook}"</p>
              <p class="text-sm font-semibold text-slate-400">Primary Ad Copy:</p>
              <p class="text-slate-200 whitespace-pre-line mb-3">${v.body}</p>
              <p class="text-sm font-semibold text-slate-400">Call to Action:</p>
              <p class="text-emerald-400 font-semibold mb-3">${v.cta}</p>
              <div class="bg-slate-900/70 p-3 rounded-lg border border-slate-800">
                <p class="text-xs font-semibold text-slate-400 mb-1">🖼️ AI Creative / Image Prompt:</p>
                <p class="text-xs text-slate-300 font-mono">${v.image_prompt}</p>
              </div>
            </div>
          `;
        });

        container.classList.remove('hidden');
      } catch (err) {
        alert("Failed to connect to backend: " + err.message);
      } finally {
        document.getElementById('btnText').classList.remove('hidden');
        document.getElementById('btnLoader').classList.add('hidden');
      }
    }
  </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json() or {}
    name = data.get("product_name")
    desc = data.get("description")

    if not name or not desc:
        return jsonify({"error": "Missing product_name or description"}), 400

    prompt = f"""
    You are a world-class Direct Response Copywriter and Meta Ads specialist.
    Create a high-performing Meta Ad campaign for:
    Product: {name}
    Description: {desc}

    Return a valid JSON object matching this schema:
    {{
      "targeting": {{
        "demographics": "Target age, gender, locations",
        "interests": ["Meta Interest 1", "Meta Interest 2", "Meta Interest 3"]
      }},
      "variations": [
        {{
          "angle": "e.g., Pain-point, Social Proof, or Urgency",
          "hook": "First 3-second visual or text hook",
          "body": "Persuasive primary copy",
          "cta": "Recommended CTA button",
          "image_prompt": "Photorealistic prompt for an AI image generator to make the ad creative"
        }}
      ]
    }}
    Provide 3 distinct ad angle variations.
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        return jsonify(json.loads(response.text))
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)