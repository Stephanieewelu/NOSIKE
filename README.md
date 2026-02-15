# ⚡ NOSIKE — Automated TikTok Bible Story Content Machine

**Your silent content machine for creating viral Bible story videos on TikTok**

NOSIKE is a fully automated Python application that generates engaging TikTok videos featuring powerful Bible stories. From idea generation to final video assembly and posting, everything runs automatically.

## 🌟 Features

- **AI-Powered Script Writing**: Uses Ollama (local LLM) to generate compelling Bible story scripts
- **Natural Voice-Over**: Free, high-quality text-to-speech using Microsoft Edge-TTS
- **Professional Visuals**: Auto-sources Biblical imagery from Pexels API
- **Viral Captions**: Word-by-word animated captions using Whisper AI
- **Background Music**: Integrates royalty-free music
- **Auto-Posting**: Posts directly to TikTok via their Content API
- **Automated Scheduling**: Set it and forget it — creates 3 videos per day automatically
- **100% Free**: Zero cost to run (uses all free APIs and local AI)

## 🎬 How It Works

```
1. Generate Idea → 2. Write Script → 3. Create Voice-Over →
4. Source Visuals → 5. Add Captions → 6. Mix Music →
7. Assemble Video → 8. Post to TikTok
```

All fully automated.

## 📦 Installation

### Prerequisites

- Python 3.8+
- FFmpeg
- Ollama (for AI script generation)

### Quick Setup

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/NOSIKE.git
cd NOSIKE

# 2. Run the setup script
python setup.py

# 3. Edit .env and add your API keys
nano .env

# 4. Create your first video
python main.py
```

### Manual Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Ollama
# Visit: https://ollama.ai
ollama pull llama3.1

# Install FFmpeg
# macOS:
brew install ffmpeg

# Ubuntu/Debian:
sudo apt install ffmpeg

# Create .env from template
cp .env.example .env
```

## 🔑 API Keys

### Required

- **Pexels API** (Free): Get from [https://www.pexels.com/api/](https://www.pexels.com/api/)
  - Used for sourcing Biblical imagery and stock footage

### Optional

- **TikTok API**: Get from [https://developers.tiktok.com/](https://developers.tiktok.com/)
  - Required only if you want automatic posting
  - Without it, videos are saved locally for manual upload

## 🚀 Usage

### Create One Video Now

```bash
python main.py
```

### Run on Automated Schedule

```bash
python main.py --schedule
```

This will create and post 3 videos per day at the times specified in your `.env` file.

### View Analytics

```bash
python main.py --stats
```

## ⚙️ Configuration

Edit `.env` to customize:

```env
# Content Settings
NICHE=bible_stories           # Content niche
VIDEOS_PER_DAY=3              # Videos to create daily
POST_TIMES=07:00,13:00,19:00  # When to post (24hr format)

# Video Settings
VOICE=en-US-ChristopherNeural # TTS voice
VIDEO_LENGTH_SECONDS=65       # Target video length

# AI Settings
OLLAMA_MODEL=llama3.1         # LLM model to use
```

## 📁 Project Structure

```
nosike/
├── main.py                 # Main entry point
├── config.py               # Configuration
├── setup.py                # Setup script
├── core/                   # Core video creation modules
│   ├── brain.py            # AI idea & script generation
│   ├── voice.py            # Text-to-speech
│   ├── vision.py           # Visual sourcing
│   ├── caption.py          # Caption generation
│   ├── music.py            # Background music
│   ├── forge.py            # Video assembly
│   └── publish.py          # TikTok posting
├── utils/                  # Utilities
│   ├── logger.py           # Beautiful logging
│   ├── helpers.py          # Helper functions
│   ├── analytics.py        # Performance tracking
│   └── scheduler.py        # Automation scheduler
├── templates/              # Content templates
│   ├── niches.json         # Niche configurations
│   ├── hooks.json          # Viral hooks
│   └── hashtags.json       # Trending hashtags
├── output/                 # Generated content
│   ├── videos/             # Final videos
│   ├── scripts/            # Scripts
│   ├── audio/              # Voice-overs
│   └── visuals/            # Downloaded visuals
└── data/                   # Analytics & history
```

## 🎨 Customizing Content

### Adding New Niches

Edit `templates/niches.json`:

```json
{
  "your_niche": {
    "name": "Your Niche",
    "description": "Description",
    "system_prompt": "AI instructions...",
    "idea_prompt": "Idea generation prompt...",
    "script_prompt": "Script writing prompt...",
    "visual_queries": ["keyword1", "keyword2"],
    "hashtags": ["#tag1", "#tag2"],
    "voice": "en-US-GuyNeural"
  }
}
```

### Customizing Hooks

Edit `templates/hooks.json` to add viral video hooks for your niche.

### Changing Voices

Available voices: Run this to see all options:

```python
from core.voice import get_available_voices
voices = get_available_voices()
```

## 📊 Analytics

NOSIKE tracks:

- Total videos created
- Videos per niche
- Performance metrics (when TikTok API is connected)

View with: `python main.py --stats`

## 🔧 Troubleshooting

### Whisper Model Download

On first run, Whisper will download its model (~1GB). This is normal.

### FFmpeg Not Found

Make sure FFmpeg is installed and in your PATH:

```bash
ffmpeg -version
```

### Ollama Connection Error

Ensure Ollama is running:

```bash
ollama serve
```

### Low-Quality Visuals

Get a free Pexels API key for higher quality stock footage.

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📜 License

MIT License - feel free to use for personal or commercial projects.

## 🙏 Credits

Built with:

- [Ollama](https://ollama.ai) - Local LLM
- [Edge-TTS](https://github.com/rany2/edge-tts) - Text-to-speech
- [Whisper](https://github.com/openai/whisper) - Speech recognition
- [MoviePy](https://zulko.github.io/moviepy/) - Video editing
- [Pexels](https://www.pexels.com) - Stock footage

## 💡 Tips for Viral Content

1. **Hooks Matter**: The first 3 seconds determine if viewers keep watching
2. **Captions Are Key**: Word-by-word captions increase retention by 80%
3. **Post Consistently**: 3 videos per day at peak times (7am, 1pm, 7pm)
4. **Engage with Comments**: Build community
5. **Track Analytics**: Double down on what works

## 🚨 Disclaimer

This tool is for educational and content creation purposes. Always:

- Ensure you have rights to all content used
- Follow TikTok's community guidelines
- Verify Biblical accuracy of AI-generated scripts
- Review videos before posting

## 📧 Support

For issues, questions, or feature requests, please open an issue on GitHub.

---

**Made with ⚡ by the NOSIKE team**

*Turn Biblical truth into viral content*
