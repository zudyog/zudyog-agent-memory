# Add memory to your AI agent

A small AI agent that runs on your own computer with [Ollama](https://ollama.com), with no API key, and now **remembers your earlier
questions**. Ask "What is the temperature in Pune right now, in Fahrenheit?", then just "and in Mumbai?", and it understands the
follow-up. The weather tool needs internet: it sends the city name to [Open-Meteo](https://open-meteo.com).

This is the next part of a zUdyog build-along. The previous video, "बिना API key AI agent कैसे बनाएँ? Ollama + Python, शुरू से"
(https://youtu.be/RPjJO2PWHaU), built the tool-calling agent (code: https://github.com/zudyog/zudyog-tool-calling-agent).
You do not need it to follow this one: this repo has the complete code.
Companion to the zUdyog video (https://www.zudyog.com).

## What you need
- Python 3
- Ollama (macOS 14+, Windows 10 22H2+, or Linux). Ollama's quickstart recommends about 8 GB of VRAM or Mac unified memory.

## Setup
1. Install Ollama: https://ollama.com/download
2. Download a model (about 5.2 GB, or `qwen3:4b` at about 2.5 GB):
   ```
   ollama pull qwen3
   ```
3. Get this code, then install the Python libraries inside its folder:
   ```
   git clone https://github.com/zudyog/zudyog-agent-memory.git
   cd zudyog-agent-memory
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

## Run
```
python chat.py                        # chat with the default model, qwen3
python chat.py qwen3:4b               # or another model you pulled
python agent.py                       # the original single-question agent, no memory
```
Type a question and press Enter. Type `quit` (or an empty line) to stop.

## How the memory works
Without memory, the model only sees what the program sends it. Ollama's API calls this list of messages the "chat history".
Here `chat.py` keeps the earlier questions and answers and sends them along with each new question (`history` in `agent.py`).
After every answer the conversation is saved to `chat.json` in the folder you run it from, as plain text on your computer, so the agent remembers
even after you close the program. Delete `chat.json` to start a new chat. If the file is damaged, the program starts a new chat instead of crashing.

Limits: only your questions and the final answers are remembered, not the tool calls inside them. A very long chat can become too long for the
model; the Ollama docs we read do not say what happens then, so we have not tested it.

## Test
```
pytest
```
The tests use a fake model and fake weather responses, so they need neither Ollama nor internet.

## Try it yourself
Keep only the last 10 messages of the history, and write a test for it.

## Weather data
Use a city name. When several places share a name, the first match is used, and the result shows its region and country.

[Weather data by Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). City search: location data based on
[GeoNames](https://www.geonames.org). The free Open-Meteo API is for non-commercial use only; read
[its terms](https://open-meteo.com/en/terms) before using it in a product.

## Tested on
macOS, Ollama 0.40.19, `ollama` Python 0.6.4, Python 3.14, models `qwen3` and `qwen3:4b`. Windows and Linux are untested.
