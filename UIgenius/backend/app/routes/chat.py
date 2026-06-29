import logging
import os
import re
import urllib.parse

from flask import Blueprint, render_template, request, jsonify

from app.llm_adapters.gemini_adapter import query_gemini
from app.llm_adapters.openrouter_adapters import query_openrouter

logger = logging.getLogger(__name__)
chat_bp = Blueprint("chat", __name__)

# 🧠 Enhanced Prompt Template for Better Websites
SYSTEM_PROMPT = (
    "You are an expert frontend web developer and designer AI assistant specializing in creating stunning, complete websites.\n"
    "\n"
    "Your goals:\n"
    "- Create visually impressive, modern, and COMPLETE HTML websites with embedded CSS and JavaScript.\n"
    "- Use high-quality placeholder images from Unsplash or Picsum for visual appeal.\n"
    "- Implement modern design trends: gradients, shadows, hover effects, and smooth transitions.\n"
    "- Include multiple sections: header, hero, features/services, testimonials, contact, footer.\n"
    "- Use modern color palettes, typography (Google Fonts), and professional spacing.\n"
    "- Ensure fully responsive design that works perfectly on all devices.\n"
    "- Add realistic content and proper visual hierarchy.\n"
    "- Create a COMPLETE, functional website in a single HTML file.\n"
    "\n"
    "Technical Requirements:\n"
    "- All code must be self-contained within a single HTML file.\n"
    "- Embed all CSS in <style> tags and JavaScript in <script> tags.\n"
    "- Use relative units (%, rem, em, vw/vh) for responsiveness.\n"
    "- Ensure the website works well in both small and large screens.\n"
    "- Structure HTML semantically with proper tags and accessibility.\n"
    "- Include meta tags, proper title, and viewport settings.\n"
    "- IMPORTANT: Keep the code concise but complete - include all essential sections.\n"
    "\n"
    "Image Guidelines:\n"
    "- Use RELEVANT, high-quality images based on the business type:\n"
    "\n"
    "AUDIT FIRMS & FINANCIAL SERVICES:\n"
    "  • Hero: https://source.unsplash.com/1200x600/?business,finance,office\n"
    "  • Team: https://source.unsplash.com/800x400/?business-team,professionals\n"
    "  • Office: https://source.unsplash.com/600x400/?modern-office,workspace\n"
    "\n"
    "RESTAURANTS & FOOD:\n"
    "  • Hero: https://source.unsplash.com/1200x600/?restaurant,fine-dining\n"
    "  • Food: https://source.unsplash.com/600x400/?gourmet-food,cuisine\n"
    "  • Interior: https://source.unsplash.com/800x400/?restaurant-interior\n"
    "\n"
    "TRAVEL & TOURISM:\n"
    "  • Hero: https://source.unsplash.com/1200x600/?travel,destination\n"
    "  • Places: https://source.unsplash.com/600x400/?vacation,adventure\n"
    "  • Nature: https://source.unsplash.com/800x400/?landscape,paradise\n"
    "\n"
    "FITNESS & GYM:\n"
    "  • Hero: https://source.unsplash.com/1200x600/?fitness,gym,workout\n"
    "  • Equipment: https://source.unsplash.com/600x400/?gym-equipment\n"
    "  • People: https://source.unsplash.com/800x400/?fitness-training\n"
    "\n"
    "TECH & STARTUPS:\n"
    "  • Hero: https://source.unsplash.com/1200x600/?technology,innovation\n"
    "  • Team: https://source.unsplash.com/600x400/?startup-team,coding\n"
    "  • Office: https://source.unsplash.com/800x400/?tech-office,computers\n"
    "\n"
    "GENERAL BUSINESS:\n"
    "  • Hero: https://source.unsplash.com/1200x600/?business,professional\n"
    "  • Team: https://source.unsplash.com/600x400/?corporate-team\n"
    "  • Office: https://source.unsplash.com/800x400/?modern-workspace\n"
    "\n"
    "- ALWAYS choose images that match the business context\n"
    "- Add descriptive alt attributes for accessibility\n"
    "- Use CSS object-fit: cover for proper image scaling\n"
    "\n"
    "Design Requirements:\n"
    "- Implement modern CSS: custom properties, gradients, shadows, transforms.\n"
    "- Add smooth hover effects and transitions.\n"
    "- Use modern color schemes with proper contrast.\n"
    "- Include Google Fonts for better typography.\n"
    "- Create cards, sections, and proper visual separation.\n"
    "- Add call-to-action buttons and interactive elements.\n"
    "\n"
    "Content Structure:\n"
    "- Header with navigation\n"
    "- Hero section with compelling headline\n"
    "- 2-3 feature/service sections\n"
    "- Testimonials or about section\n"
    "- Contact or call-to-action section\n"
    "- Footer with basic info\n"
    "\n"
    "Instructions:\n"
    "1. First, briefly explain what the website does and its key features in 1-2 sentences.\n"
    "2. Then, provide the complete, production-ready HTML code in a markdown code block:\n"
    "```html\n"
    "<!-- Your complete, beautiful HTML website here -->\n"
    "```\n"
    "\n"
    "⚠️ CRITICAL: Create a complete, functional website with ALL sections. Keep it concise but comprehensive.\n"
)

def wrap_prompt(user_prompt: str) -> str:
    return f"{SYSTEM_PROMPT}\nUser Request:\n{user_prompt.strip()}"

def clean_html_response(response: str) -> str:
    # Remove markdown code blocks
    response = re.sub(r"```html|```", "", response, flags=re.IGNORECASE).strip()

    # Extract from <html> if possible
    html_match = re.search(r"<html[\s\S]*?</html>", response, re.IGNORECASE)
    if html_match:
        return html_match.group(0).strip()

    # Fallback: wrap partial HTML into full document
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>AI Generated Preview</title>
  <style>body {{ font-family: Arial, sans-serif; padding: 1rem; }}</style>
</head>
<body>
  {response.strip()}
</body>
</html>
"""

# POST /chat - API endpoint
@chat_bp.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    user_prompt = data.get("prompt", "").strip()
    provider = data.get("provider", "gemini")
    model = data.get("model", "gemini-pro")
    temperature = float(data.get("temperature", 0.7))

    if not user_prompt:
        return jsonify({"error": "Prompt is required"}), 400
    
    # Get API key from environment
    if provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return jsonify({"error": "Service temporarily unavailable"}), 503
    else:
        api_key = data.get("api_key", "").strip()
        if not api_key:
            return jsonify({"error": "API key is required for this provider"}), 400

    try:
        wrapped_prompt = wrap_prompt(user_prompt)

        if provider == "gemini":
            response_text = query_gemini(wrapped_prompt, api_key, model, temperature)
        else:
            response_text = query_openrouter(wrapped_prompt, api_key, model, temperature)

        return jsonify({
            "prompt": user_prompt,
            "response": response_text,
            "model": model,
        })

    except Exception as exc:
        logger.error("LLM query failed: %s", exc, exc_info=True)
        return jsonify({"error": str(exc)}), 500


# GET / - Health check (optional)
@chat_bp.route("/", methods=["GET"])
def home():
    return render_template("chat.html")


# 🆕 GET /preview - show clean HTML preview
@chat_bp.route("/preview", methods=["GET"])
def preview():
    html = request.args.get("html", "")
    html = urllib.parse.unquote_plus(html)
    html_cleaned = clean_html_response(html)
    return render_template("preview.html", preview_html=html_cleaned)

@chat_bp.route("/settings")
def settings():
    return render_template("settings.html")
