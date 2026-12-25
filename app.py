import os
from flask import Flask, render_template_string, request, session, jsonify
from polar.v2026_10.webhooks import (
    PolarWebhookUnknownTypeError,
    PolarWebhookVerificationError,
    validate_event,
)
from dotenv import load_dotenv
from google import genai
import markdown
from markupsafe import Markup, escape
from polar.v2026_10.webhooks import (
    PolarWebhookUnknownTypeError,
    PolarWebhookVerificationError,
    validate_event,
)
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
            <form action="/download-pdf" method="POST" class="mt-6">
    <textarea name="campaign_text" class="hidden">{{ result }}</textarea>
    <button type="submit" class="bg-green-600 hover:bg-green-700 text-white font-bold py-3 px-6 rounded-lg shadow-lg">
        📄 Download Campaign as PDF
    </button>
</form>
        </div>
        {% endif %}
    </div>
{% if ad_generated %}
<script>
    if (typeof fbq === 'function') {
        fbq('trackCustom', 'AdGenerated');
    }
</script>
{% endif %}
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
    ad_generated = False

    if request.method == "POST":
        if paywall:
            return render_template_string(
                HTML_TEMPLATE,
                paywall=True,
                usage_count=session["usage_count"]
            )

        product_name = request.form.get("product_name")
        target_audience = request.form.get("target_audience")
        target_location = request.form.get("target_location")
        benefit = request.form.get("benefit")

        prompt = f"""
You are a senior Meta Ads strategist and performance marketing expert.

Create a professional, practical and conversion-focused Meta Ads campaign using ONLY the information supplied below.

BUSINESS DETAILS:
- Product/Service: {product_name}
- Target Audience: {target_audience}
- Target Location: {target_location}
- Main Benefit/Offer: {benefit}

CAMPAIGN REQUIREMENTS:

1. Campaign Objective
Recommend the most suitable Meta Ads objective and explain why.

2. Three Powerful Ad Hooks
Create three different attention-grabbing hooks.

3. Primary Ad Copy
Write persuasive copy using the AIDA framework:
Attention, Interest, Desire and Action.

4. Headlines
Provide three short, compelling headlines.

5. Description and CTA
Recommend the best CTA button and explain why.

6. Audience Targeting
Suggest relevant age range, location, demographics, interests and behaviours.

7. Creative Strategy
Provide two different image/video concepts.

8. AI Image Generation Prompts
Write two detailed, realistic prompts suitable for advertising creatives.
Do not include text overlays in the image.

9. Campaign Testing Strategy
Suggest a practical A/B testing plan and key performance metrics.

10. Missing Information
List any important information that could improve campaign performance.

IMPORTANT RULES:
- Never invent product features, testimonials, discounts or guarantees.
- Do not promise guaranteed sales or results.
- Do not assume a budget that was not provided.
- Use only the specified target location.
- Keep recommendations relevant to the supplied business and audience.
- Keep all claims realistic and verifiable.
- Use professional, clear and persuasive language.
- Format the output with clear headings and bullet points.
"""

        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )

            result = response.text
            ad_generated = True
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
        ad_generated=ad_generated,
        paywall=paywall,
        usage_count=session.get("usage_count", 0)
    )


@app.route("/download-pdf", methods=["POST"])

def download_pdf():
    from io import BytesIO
    from flask import send_file
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import simpleSplit
    from reportlab.lib import colors
    import re

    campaign_text = request.form.get("campaign_text", "")
    if not campaign_text.strip():
        return "No campaign content to download", 400

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    left = 50
    right = width - 50
    y = height - 65
    page_number = 1

    def draw_header():
        pdf.setFillColor(colors.HexColor("#173B65"))
        pdf.setFont("Helvetica-Bold", 17)
        pdf.drawString(left, height - 40, "SOCIAL GENIUS AI")
        pdf.setFillColor(colors.HexColor("#64748B"))
        pdf.setFont("Helvetica", 9)
        pdf.drawString(left, height - 55, "META AD CAMPAIGN REPORT")
        pdf.setStrokeColor(colors.HexColor("#CBD5E1"))
        pdf.line(left, height - 65, right, height - 65)

    def draw_footer(number):
        pdf.setStrokeColor(colors.HexColor("#CBD5E1"))
        pdf.line(left, 40, right, 40)
        pdf.setFillColor(colors.HexColor("#64748B"))
        pdf.setFont("Helvetica", 8)
        pdf.drawString(left, 27, "Generated by Social Genius AI")
        pdf.drawRightString(right, 27, f"Page {number}")

    draw_header()
    y = height - 95

    for paragraph in campaign_text.splitlines():
        line = paragraph.strip()

        if not line:
            y -= 7
            continue

        heading = line.startswith("#")
        if heading:
            line = re.sub(r"^#+\s*", "", line)

        line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
        line = re.sub(r"\*(.*?)\*", r"\1", line)
        line = re.sub(r"__(.*?)__", r"\1", line)
        line = re.sub(r"~~(.*?)~~", r"\1", line)

        bullet = line.startswith(("* ", "- ", "+ "))
        if bullet:
            line = "• " + line[2:]

        if heading:
            y -= 8
            font = "Helvetica-Bold"
            font_size = 12
            color = colors.HexColor("#1769AA")
        else:
            font = "Helvetica"
            font_size = 9.5
            color = colors.HexColor("#263445")

        lines = simpleSplit(line, font, font_size, right - left)

        for wrapped_line in lines or [""]:
            if y < 65:
                draw_footer(page_number)
                pdf.showPage()
                page_number += 1
                draw_header()
                y = height - 95

            pdf.setFont(font, font_size)
            pdf.setFillColor(color)
            pdf.drawString(left, y, wrapped_line)
            y -= 16 if heading else 14

    draw_footer(page_number)

    pdf.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="Social_Genius_AI_Campaign.pdf",
        mimetype="application/pdf"
    )
@app.route("/api/webhooks", methods=["POST"])
def polar_webhook():
    try:
        event = validate_event(
            request.get_data(),
            dict(request.headers),
            os.environ["POLAR_WEBHOOK_SECRET"]
        )

    except PolarWebhookVerificationError:
        return "", 403

    except PolarWebhookUnknownTypeError:
        return "", 202

    if event.type == "order.paid":
        print("Polar payment successfully received:", event.data.id)

    return "", 202
if __name__ == "__main__":
    app.run(debug=True)