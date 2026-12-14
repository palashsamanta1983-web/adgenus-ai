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
    </body>
    </html>
"""