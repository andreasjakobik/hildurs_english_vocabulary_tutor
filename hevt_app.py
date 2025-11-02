import streamlit as st
import pandas as pd
import random
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@st.cache_data
def load_vocabulary():
    return pd.read_csv("data/oxford-3000.csv")

def load_prompt(filename):
    with open(f"prompts/{filename}", "r") as f:
        return f.read()

def get_openai_response(prompt):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    return response.choices[0].message.content

st.title("🌟 Hildur's English Vocabulary Tutor 🌟")

vocab_df = load_vocabulary()

if 'student_name' not in st.session_state:
    st.session_state.student_name = ""
if 'levels' not in st.session_state:
    st.session_state.levels = ["a1", "a2", "b1", "b2"]
if 'current_word' not in st.session_state:
    st.session_state.current_word = None
if 'current_question' not in st.session_state:
    st.session_state.current_question = ""
if 'swedish_translation' not in st.session_state:
    st.session_state.swedish_translation = ""
if 'show_feedback' not in st.session_state:
    st.session_state.show_feedback = False
if 'feedback' not in st.session_state:
    st.session_state.feedback = ""
if 'correct_count' not in st.session_state:
    st.session_state.correct_count = 0
if 'almost_correct_count' not in st.session_state:
    st.session_state.almost_correct_count = 0
if 'total_count' not in st.session_state:
    st.session_state.total_count = 0

if not st.session_state.student_name:
    name = st.text_input("What's your name?")
    levels = st.multiselect("Choose your English levels:", ["A1", "A2", "B1", "B2"], default=["A1", "A2", "B1", "B2"])
    
    if st.button("Start Learning!") and name:
        st.session_state.student_name = name
        if levels:
            st.session_state.levels = [level.lower() for level in levels]
        st.rerun()
else:
    st.header(f"👋 Hello {st.session_state.student_name}! (Levels: {', '.join([l.upper() for l in st.session_state.levels])})")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("✅ Correct", st.session_state.correct_count, delta=None)
    with col2:
        st.metric("🟡 Almost", st.session_state.almost_correct_count, delta=None)
    with col3:
        st.metric("📊 Total", st.session_state.total_count, delta=None)
    
    level_vocab = vocab_df[vocab_df['level'].isin(st.session_state.levels)]
    
    if st.session_state.show_feedback:
        # Color feedback based on reliable keywords
        if st.session_state.feedback.startswith("CORRECT"):
            st.success(f"✅ {st.session_state.feedback}")
        elif st.session_state.feedback.startswith("ALMOST"):
            st.warning(f"🟡 {st.session_state.feedback}")
        else:
            st.error(f"❌ {st.session_state.feedback}")
        
        if st.button("🚀 Next Question"):
            st.session_state.show_feedback = False
            st.rerun()
    else:
        if not st.session_state.current_question or st.button("🎲 Get New Question"):
            random_word = level_vocab.sample(1).iloc[0]
            st.session_state.current_word = random_word['word']
            
            question_prompt = load_prompt("question_prompt.txt").replace("{{word}}", random_word['word'])
            
            with st.spinner("Generating question..."):
                response = get_openai_response(question_prompt)
                lines = response.strip().split('\n')
                sentence = ""
                swedish = ""
                for line in lines:
                    if line.startswith("SENTENCE:"):
                        sentence = line.replace("SENTENCE:", "").strip()
                    elif line.startswith("SWEDISH:"):
                        swedish = line.replace("SWEDISH:", "").strip()
                
                st.session_state.current_question = sentence
                st.session_state.swedish_translation = swedish
        
        st.subheader("❓ Question:")
        st.info(f"Find and spell the missing word ('{st.session_state.swedish_translation}' in Swedish) in the following sentence:")
        st.markdown(f"### {st.session_state.current_question}")
        
        with st.form(key="answer_form"):
            student_answer = st.text_input("✏️ Your answer:", key="answer_input")
            submit_button = st.form_submit_button("📝 Submit Answer")
        
        if submit_button and student_answer:
            check_prompt = load_prompt("check_answer_prompt.txt")
            full_question = f"Find and spell the missing word ('{st.session_state.swedish_translation}' in Swedish) in the following sentence: {st.session_state.current_question}"
            check_prompt = check_prompt.replace("{{question_text}}", full_question)
            check_prompt = check_prompt.replace("{{student_answer}}", student_answer)
            check_prompt = check_prompt.replace("{{correct_answer}}", st.session_state.current_word)
            
            with st.spinner("Checking your answer..."):
                feedback = get_openai_response(check_prompt)
                st.session_state.feedback = feedback
                st.session_state.total_count += 1
                
                # Reliable scoring based on prompt keywords
                if feedback.startswith("CORRECT"):
                    st.session_state.correct_count += 1
                elif feedback.startswith("ALMOST"):
                    st.session_state.almost_correct_count += 1
                
                st.session_state.show_feedback = True
                st.session_state.current_question = ""
            st.rerun()