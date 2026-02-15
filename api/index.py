"""
NOSIKE Web API for Vercel
Simple web interface to trigger and monitor video creation
"""

from flask import Flask, jsonify, request, render_template_string
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from utils.analytics import get_stats_data
from core.brain import generate_idea, generate_script
import json

app = Flask(__name__)

# Simple HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NOSIKE - TikTok Automation</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
        }

        .header {
            text-align: center;
            color: white;
            margin-bottom: 40px;
        }

        .header h1 {
            font-size: 3rem;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }

        .header p {
            font-size: 1.2rem;
            opacity: 0.9;
        }

        .card {
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }

        .card h2 {
            color: #667eea;
            margin-bottom: 20px;
            font-size: 1.8rem;
        }

        .niches {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }

        .niche-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 15px;
            text-align: center;
            cursor: pointer;
            transition: transform 0.2s;
        }

        .niche-card:hover {
            transform: translateY(-5px);
        }

        .niche-card h3 {
            font-size: 1.3rem;
            margin-bottom: 8px;
        }

        .niche-card p {
            font-size: 0.9rem;
            opacity: 0.9;
        }

        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 10px;
            font-size: 1.1rem;
            cursor: pointer;
            transition: transform 0.2s;
            width: 100%;
            margin-top: 10px;
        }

        .btn:hover {
            transform: scale(1.05);
        }

        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .status {
            background: #f0f4ff;
            padding: 20px;
            border-radius: 10px;
            margin-top: 20px;
            display: none;
        }

        .status.active {
            display: block;
        }

        .status.success {
            background: #d4edda;
            color: #155724;
        }

        .status.error {
            background: #f8d7da;
            color: #721c24;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }

        .stat-item {
            background: #f0f4ff;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }

        .stat-value {
            font-size: 2rem;
            font-weight: bold;
            color: #667eea;
        }

        .stat-label {
            color: #666;
            margin-top: 5px;
        }

        .content-list {
            margin-top: 20px;
        }

        .content-item {
            background: #f9f9f9;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 10px;
            border-left: 4px solid #667eea;
        }

        .emoji {
            font-size: 1.5rem;
            margin-right: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>⚡ NOSIKE</h1>
            <p>Your Silent TikTok Content Machine</p>
        </div>

        <div class="card">
            <h2>🎯 Available Niches</h2>
            <div class="niches">
                <div class="niche-card" onclick="selectNiche('bible_stories')">
                    <h3>📖 Bible Stories</h3>
                    <p>Inspiring Biblical narratives</p>
                </div>
                <div class="niche-card" onclick="selectNiche('motivation')">
                    <h3>💪 Motivation</h3>
                    <p>Success & mindset content</p>
                </div>
                <div class="niche-card" onclick="selectNiche('finance')">
                    <h3>💰 Finance</h3>
                    <p>Money tips & wealth building</p>
                </div>
                <div class="niche-card" onclick="selectNiche('reddit_stories')">
                    <h3>📱 Reddit Stories</h3>
                    <p>Drama & wild stories</p>
                </div>
                <div class="niche-card" onclick="selectNiche('fashion')">
                    <h3>👗 Fashion</h3>
                    <p>Style tips & outfit ideas</p>
                </div>
            </div>

            <div style="margin-top: 30px;">
                <label style="display: block; margin-bottom: 10px; font-weight: bold;">Selected Niche: <span id="selectedNiche">None</span></label>
                <button class="btn" id="generateBtn" onclick="generateIdea()" disabled>
                    🎬 Generate Video Idea
                </button>
            </div>

            <div id="status" class="status"></div>
        </div>

        <div class="card">
            <h2>📊 Quick Stats</h2>
            <div class="stats-grid">
                <div class="stat-item">
                    <div class="stat-value">5</div>
                    <div class="stat-label">Niches</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">50</div>
                    <div class="stat-label">Content Hooks</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">Ready</div>
                    <div class="stat-label">Status</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>🚀 Features</h2>
            <div class="content-list">
                <div class="content-item">
                    <span class="emoji">🧠</span>
                    <strong>AI-Powered Content:</strong> Claude AI generates engaging scripts
                </div>
                <div class="content-item">
                    <span class="emoji">🎙️</span>
                    <strong>Natural Voiceovers:</strong> Azure text-to-speech
                </div>
                <div class="content-item">
                    <span class="emoji">🎨</span>
                    <strong>Auto Visuals:</strong> Pexels stock footage
                </div>
                <div class="content-item">
                    <span class="emoji">📤</span>
                    <strong>Auto Publishing:</strong> Direct to TikTok
                </div>
                <div class="content-item">
                    <span class="emoji">📈</span>
                    <strong>Analytics:</strong> Track performance
                </div>
            </div>
        </div>
    </div>

    <script>
        let currentNiche = null;

        function selectNiche(niche) {
            currentNiche = niche;
            document.getElementById('selectedNiche').textContent = niche.replace('_', ' ');
            document.getElementById('generateBtn').disabled = false;

            // Highlight selected niche
            document.querySelectorAll('.niche-card').forEach(card => {
                card.style.opacity = '0.5';
            });
            event.target.closest('.niche-card').style.opacity = '1';
        }

        async function generateIdea() {
            const statusDiv = document.getElementById('status');
            const btn = document.getElementById('generateBtn');

            btn.disabled = true;
            statusDiv.className = 'status active';
            statusDiv.innerHTML = '⏳ Generating video idea...';

            try {
                const response = await fetch('/api/generate-idea', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ niche: currentNiche })
                });

                const data = await response.json();

                if (data.success) {
                    statusDiv.className = 'status active success';
                    statusDiv.innerHTML = `
                        <h3>✅ Video Idea Generated!</h3>
                        <p><strong>Niche:</strong> ${data.niche}</p>
                        <p><strong>Topic:</strong> ${data.topic}</p>
                        <hr style="margin: 15px 0; border: none; border-top: 1px solid #c3e6cb;">
                        <p style="font-size: 0.9rem;"><em>Note: Full video creation requires local environment with API keys configured.</em></p>
                    `;
                } else {
                    throw new Error(data.error || 'Unknown error');
                }
            } catch (error) {
                statusDiv.className = 'status active error';
                statusDiv.innerHTML = `❌ Error: ${error.message}`;
            } finally {
                btn.disabled = false;
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    """Main web interface"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'app': 'NOSIKE',
        'version': '1.0.0'
    })

@app.route('/api/niches')
def get_niches():
    """Get available niches"""
    try:
        niches_file = Path(__file__).parent.parent / 'templates' / 'niches.json'
        with open(niches_file) as f:
            niches = json.load(f)

        return jsonify({
            'success': True,
            'niches': list(niches.keys()),
            'details': {k: v['name'] for k, v in niches.items()}
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/generate-idea', methods=['POST'])
def generate_idea_endpoint():
    """Generate a video idea for a specific niche"""
    try:
        data = request.get_json()
        niche = data.get('niche', config.NICHE)

        # Temporarily set the niche
        original_niche = config.NICHE
        config.NICHE = niche

        # Generate idea
        topic = generate_idea()

        # Restore original niche
        config.NICHE = original_niche

        return jsonify({
            'success': True,
            'niche': niche,
            'topic': topic
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats')
def get_stats():
    """Get analytics stats"""
    try:
        stats = get_stats_data()
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Vercel serverless function handler
def handler(request):
    """Vercel serverless handler"""
    return app(request)

if __name__ == '__main__':
    app.run(debug=True)
