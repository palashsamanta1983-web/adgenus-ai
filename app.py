import os
from flask import Flask, render_template_string, 
request, session
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "socialgenius_secret_key_12345")

# Initialize Gemini Client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Social Genius AI - Meta Ad Copy Generator</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: #f4f6f8;
            margin: 0;
            padding: 20px;
            display: flex;
            justify-content: center;
        }
        .container {
            background: #ffffff;
            max-width: 650px;
            width: 100%;
            border-radius: 12px;
            padding: 30px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            box-sizing: border-box;
        }
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #eef0f2;
            padding-bottom: 15px;
            margin-bottom: 20px;
            flex-wrap: wrap;
            gap: 10px;
        }
        .logo {
            font-size: 22px;
            font-weight: 700;
            color: #1a1a1a;
            margin: 0;
        }
        .btn-upgrade {
            background-color: #28a745;
            color: #ffffff !important;
            padding: 10px 18px;
            border-radius: 6px;
            text-decoration: none;
            font-weight: 600;
            font-size: 14px;
            display: inline-block;
        }
        label {
            display: block;
            font-weight: 600;
            margin-bottom: 6px;
            color: #333333;
            font-size: 14px;
        }
        input[type="text"], textarea {
            width: 100%;
            padding: 12px;
            border: 1px solid #ccd0d5;
            border-radius: 6px;
            box-sizing: border-box;
            font-size: 14px;
            margin-bottom: 16px;
        }
        button {
            width: 100%;
            background-color: #0066cc;
            color: #ffffff;
            border: none;
            padding: 14px;
            border-radius: 6px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
        }
        button:hover {
            background-color: #0052a3;
        }
        .counter {
            color: #666;
            font-size: 13px;
            text-align: center;
            margin-top: 10px;
        }
        .paywall-box {
            background-color: #fff3cd;
            border: 2px solid #ffeeba;
            color: #856404;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            text-align: center;
        }
        .result-box {
            margin-top: 25px;
            padding: 20px;
            background: #f8f9fa;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            white-space: pre-wrap;
            font-size: 14px;
            line-height: 1.6;
            color: #2d3748;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1 class="logo">⚡ Social Genius AI</h1>
            <a href="https://buy.polar.sh/polar_cl_YpV6u8JUlos2AuE1lsWsmw0sEBkAzsSjx7UWvOC95oc" target="_blank" class="btn-upgrade">
                Get Lifetime Access ($19)
            </a>
        </div>

        <p style="color: #555; font-size: 14px; margin-top: 0; margin-bottom: 20px;">
            Generate high-converting Meta Ad hooks, primary copy, and targeting ideas with Gemini AI.
        </p>

        {% if limit_reached %}
        <div class="paywall-box">
            <h3 style="margin: 0 0 10px 0;">🔒 Free Trial Limit Reached</h3>
            <p style="margin: 0 0 15px 0;">You have used your 3 free generations! Upgrade to Lifetime Unlimited Access to generate unlimited ad copy and targeting angles.</p>
            <a href="https://buy.polar.sh/polar_cl_YpV6u8JUlos2AuE1lsWsmw0sEBkAzsSjx7UWvOC95oc" target="_blank" class="btn-upgrade" style="font-size: 16px; padding: 12px 24px;">
                Unlock Unlimited Access for $19 →
            </a>
        </div>
        {% else %}
        <form method="POST">
            <label for="product">What product or service are you advertising?</label>
            <input type="text" id="product" name="product" placeholder="e.g., Wireless noise-canceling headphones" required>

            <label for="audience">Who is your target audience?</label>
            <textarea id="audience" name="audience" rows="3" placeholder="e.g., Remote workers, commuters, and frequent travelers aged 22-45" required></textarea>

            <button type="submit">Generate Ad Campaign</button>
            <p class="counter">Free trial uses remaining: <strong>{{ remaining }} / 3</strong></p>
        </form>
        {% endif %}

        {% if result %}
        <div class="result-box">
            <h3 style="margin-top: 0;">🎯 Your Generated Ad Campaign</h3>
            {{ result }}
        </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    if 'generations_used' not in session:
        session['generations_used'] = 0

    result = None
    limit_reached = False

    if request.method == 'POST':
        if session['generations_used'] >= 3:
            limit_reached = True
        else:
            product = request.form.get('product', '')
            audience = request.form.get('audience', '')

            prompt = f"""
            You are a world-class direct response Meta Ads copywriter.
            Create high-converting ad hooks, primary copy, targeting suggestions, and image prompts for:
            Product: {product}
            Target Audience: {audience}

            Provide:
            1. 3 Scroll-Stopping Hooks
            2. High-Converting Primary Text (Story / Problem-Agitation-Solution)
            3. 2 Headlines & Call to Action (CTA)
            4. Detailed Meta Ad Audience Targeting Recommendations (Interests, Demographics)
            5. Creative / Image Ideas for the ad
            """

            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            result = response.text
            session['generations_used'] += 1

    remaining = max(0, 3 - session.get('generations_used', 0))
    if session.get('generations_used', 0) >= 3:
        limit_reached = True

    return render_template_string(
        HTML_TEMPLATE,
        result=result,
        remaining=remaining,
        limit_reached=limit_reached
    )

if _name_ == '_main_':
    app.run(debug=True)