# 🌟 Hildur's English Vocabulary Tutor

A fun, interactive Streamlit app that helps students practice English vocabulary using AI-generated questions. Students fill in missing words in sentences with Swedish translation hints.

## Features

- 🎯 **Adaptive Learning**: Choose from A1, A2, B1, B2 levels (or all)
- 🤖 **AI-Powered**: Uses OpenAI GPT to generate questions and provide feedback
- 📊 **Progress Tracking**: Tracks correct, almost correct, and total answers
- 🇸🇪 **Swedish Support**: Provides Swedish translations as hints
- 🎨 **Kid-Friendly**: Colorful interface with emojis and encouraging feedback

## Setup

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file with your OpenAI API key:
   ```
   OPENAI_API_KEY="your-api-key-here"
   ```
5. Run the app:
   ```bash
   streamlit run hevt_app.py
   ```

## Data

Uses the Oxford 3000 word list (`data/oxford-3000.csv`) with words categorized by CEFR levels.

## How It Works

1. Student enters name and selects levels
2. App picks random word from chosen levels
3. AI generates sentence with missing word + Swedish translation
4. Student fills in the blank
5. AI provides encouraging feedback
6. Progress is tracked and displayed

## Requirements

- Python 3.7+
- OpenAI API key
- Dependencies listed in `requirements.txt`