import os
from flask import Flask, render_template_string, request, session
from dotenv import load_dotenv
from google import genai
import markdown
from markupsafe import Markup, escape
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "socialgenius_secret_key_12345")

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <!-- Meta Pixel Code -->
<script>
!function(f,b,e,v,n,t,s)
{if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};
if(!f._fbq)f._fbq=n;
n.push=n;
n.loaded=!0;
n.version='2.0';
n.queue=[];
t=b.createElement(e);
t.async=!0;
t.src=v;
s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)
}(window,document,'script',
'https://connect.facebook.net/en_US/fbevents.js');

fbq('init', '1093966789738958');
fbq('track', 'PageView');
</script>
<!-- End Meta Pixel Code -->
    <title>Social Genius AI - High-Converting Meta Ads Generator</title>
    <script src="https://cdn.tailwindcss.com"></script>

<style>
    .campaign-result h1,
    .campaign-result h2,
    .campaign-result h3 {
        color: #60a5fa;
        font-weight: bold;
        margin-top: 18px;
        margin-bottom: 8px;
    }

    .campaign-result p {
        margin-bottom: 12px;
        line-height: 1.7;
    }

    .campaign-result ul,
    .campaign-result ol {
        margin: 10px 0 15px 24px;
        list-style: disc;
    }

    .campaign-result strong {
        color: #34d399;
    }
</style>
</head>
<body class="bg-gray-900 text-white min-h-screen flex flex-col items-center py-10 px-4">

    <div class="max-w-2xl w-full bg-gray-800 p-8 rounded-xl shadow-2xl border border-gray-700">
        <div class="flex justify-between items-center mb-6 border-b border-gray-700 pb-4">
            <div>
                <h1 class="text-2xl font-bold text-blue-400">⚡ Social Genius AI</h1>
                <p class="text-xs text-gray-400">Generate winning Meta Ads in seconds</p>
            </div>
            <a href="https://buy.polar.sh/polar_cl_YpV6u8JUIos2AuE1IsWsmw0sEBkAzsSjx7UWv0C95oc" target="_blank" class="bg-green-500 hover:bg-green-600 text-black font-bold py-2 px-4 rounded-lg shadow-md transition text-sm">
                Get Lifetime Access ($19)
            </a>
        </div>

        {% if usage_count is defined and not paywall %}
        <div class="mb-4 bg-gray-700 p-3 rounded-lg text-center text-sm">
            Free Trial Usage: <span class="font-bold text-blue-400">{{ usage_count }}/3</span> free generations used
        </div>
        {% endif %}

        {% if paywall %}
        <div class="bg-gradient-to-r from-yellow-500 to-amber-600 p-6 rounded-xl text-center text-black shadow-lg mb-6">
            <h2 class="text-2xl font-black mb-2">🔒 Free Trial Limit Reached!</h2>
            <p class="font-medium mb-4">You've experienced the power of Social Genius AI. Unlock unlimited lifetime ad generations for a one-time payment.</p>
            <a href="https://buy.polar.sh/polar_cl_YpV6u8JUIos2AuE1IsWsmw0sEBkAzsSjx7UWv0C95oc" target="_blank" class="inline-block bg-black hover:bg-gray-900 text-white font-bold py-3 px-6 rounded-lg text-lg shadow-xl transition transform hover:scale-105">
                👉 Upgrade to Lifetime Access for $19
            </a>
        </div>
        {% endif %}

        <form method="POST" class="space-y-4">
            <div>
                <label class="block text-sm font-medium text-gray-300">Product / Service Name</label>
                <input type="text" name="product_name" required placeholder="e.g. EcoGlow Solar Lamp" class="w-full mt-1 p-3 bg-gray-700 rounded-lg border border-gray-600 focus:outline-none focus:border-blue-500 text-white">
            </div>

            <div>
                <label class="block text-sm font-medium text-gray-300">Target Audience</label>
                <input type="text" name="target_audience" required placeholder="e.g. Homeowners, outdoor lovers" class="w-full mt-1 p-3 bg-gray-700 rounded-lg border border-gray-600 focus:outline-none focus:border-blue-500 text-white">
            </div>
            <div>
    <label class="block text-sm font-medium text-gray-300">Target Location</label>
    <input type="text" name="target_location" required
    placeholder="e.g. India, West Bengal, USA"
    class="w-full mt-1 p-3 bg-gray-700 rounded-lg border border-gray-600 focus:outline-none focus:border-blue-500 text-white">
</div>

            <div>
                <label class="block text-sm font-medium text-gray-300">Main Benefit / Offer</label>
                <input type="text" name="benefit" required placeholder="e.g. Save $50/mo on electric bills" class="w-full mt-1 p-3 bg-gray-700 rounded-lg border border-gray-600 focus:outline-none focus:border-blue-500 text-white">
            </div>

            <button type="submit" {% if paywall %}disabled{% endif %} class="w-full {% if paywall %}bg-gray-600 cursor-not-allowed{% else %}bg-blue-600 hover:bg-blue-700{% endif %} text-white font-bold py-3 px-4 rounded-lg shadow-lg transition duration-200">
                {% if paywall %}Trial Expired - Please Upgrade Above{% else %}✨ Generate Meta Ad Campaign{% endif %}
            </button>
        </form>

        {% if result %}
        <div class="mt-8 p-6 bg-gray-900 rounded-xl border border-gray-700">
            <h2 class="text-xl font-bold mb-4 text-green-400">🔥 Your Generated Ad Campaign:</h2>
            <div class="text-gray-200 whitespace-pre-wrap leading-relaxed">{{ result_html }}</div>
        </div>
        {% endif %}
    </div>

</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    if "usage_count" not in session:
        session["usage_count"] = 0

    paywall = session["usage_count"] >= 3
    result = None
    result_html = None
    if request.method == "POST":
        if paywall:
            return render_template_string(HTML_TEMPLATE, paywall=True, usage_count=session["usage_count"])

        product_name = request.form.get("product_name")
        target_audience = request.form.get("target_audience")
        target_location = request.form.get("target_location")
        benefit = request.form.get("benefit")

        prompt = f"""
You are a senior Meta Ads strategist and performance copywriter.

Create a professional, practical and product-specific Meta Ads campaign using ONLY the information supplied below.

BUSINESS INFORMATION:
- Product / Service: {product_name}
- Target Audience: {target_audience}
- Main Benefit / Offer: {benefit}

IMPORTANT RULES:
1. Never invent product features, prices, discounts, guarantees, statistics or customer results.
2. Never assume a country, city or geographic market. Use only locations explicitly provided.
3. Make all ad copy relevant to the supplied product and audience.
4. Avoid generic AI-generated language and exaggerated promises.
5. If information is missing, clearly mention what needs confirmation.
6. Keep the copy natural, persuasive and suitable for Meta advertising policies.

GENERATE THESE SECTIONS:

1. Three unique scroll-stopping hooks.
2. Primary Ad Text using the AIDA framework:
   - Attention
   - Interest
   - Desire
   - Action
3. Two short and compelling headlines.
4. Best recommended CTA button with a reason.
5. Audience targeting:
   - Relevant age range, if appropriate
   - Job titles or demographics, if relevant
   - Relevant interests and behaviours
   - Geographic location only if supplied
6. One professional image/video creative concept.
7. One detailed AI image-generation prompt.
8. Three suggestions to improve campaign performance.
9. A short list of missing information, if any, that would improve this campaign.

Make the final output clear, specific, actionable and ready for review before launching.
""" Create a complete, high-converting Meta ad campaign for:
- Product Name: {product_name}
- Target Audience: {target_audience}
- Target Location: {target_location}
- Main Benefit / Offer: {benefit}
Important Rules:
- Never invent discounts, prices, guarantees, savings, or free offers.
- Use only facts and offers provided by the user.
- If information is missing, do not make assumptions.
- Make all advertising claims realistic and verifiable.
- Keep audience targeting relevant to the user's specified market.
Use only the specified target location. Do not suggest other countries.
Recommend a realistic age range, such as 25-45, where appropriate.
Never mix age ranges with percentages.

Provide:
1. 3 Scroll-Stopping Hooks
2. Primary Text (using AIDA framework: Attention, Interest, Desire, Action)
3. 2 Headlines (short & punchy)
4. Recommended Call-to-Action (CTA) Button
5. Detailed Audience Targeting Suggestions (Interests & Demographics)
6. 1 Image/Video Creative Concept & Prompt
"""
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            result = response.text
            result_html = Markup(
    markdown.markdown(
        escape(result),
        extensions=["extra", "sane_lists"]
    )
)
            session["usage_count"] += 1
            if session["usage_count"] >= 3:
                paywall = True
        except Exception as e:
            result = f"Error generating ad: {str(e)}"
            result_html = escape(result)
    return render_template_string(
        HTML_TEMPLATE,
        result=result,
        result_html=result_html,
        paywall=paywall,
        usage_count=session.get("usage_count", 0)
    )

if __name__ == "__main__":
    app.run(debug=True)