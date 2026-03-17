import streamlit as st
import json
import os
from datetime import datetime
from data.categories import categories
from data.questions import questions
from data.highscores import load_highscores, save_highscores, add_highscore, get_highscores

# Page config
st.set_page_config(
    page_title="Quizmaster",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if 'current_category' not in st.session_state:
    st.session_state.current_category = None
if 'current_question_index' not in st.session_state:
    st.session_state.current_question_index = 0
if 'score' not in st.session_state:
    st.session_state.score = 0
if 'in_quiz' not in st.session_state:
    st.session_state.in_quiz = False
if 'quiz_over' not in st.session_state:
    st.session_state.quiz_over = False
if 'answered_questions' not in st.session_state:
    st.session_state.answered_questions = 0
if 'show_result' not in st.session_state:
    st.session_state.show_result = False
if 'last_answer_correct' not in st.session_state:
    st.session_state.last_answer_correct = False

# Load highscores
highscores = load_highscores()

# CSS styling
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
    }
    .stButton > button {
        width: 100%;
        background-color: #667eea;
        color: white;
        border-radius: 8px;
        font-size: 16px;
        font-weight: bold;
        padding: 10px;
        border: none;
        margin: 5px 0;
    }
    .stButton > button:hover {
        background-color: #764ba2;
    }
    .category-button {
        background-color: #667eea;
        color: white;
        border-radius: 8px;
        font-size: 18px;
        font-weight: bold;
        padding: 20px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

def start_quiz(category_id):
    st.session_state.current_category = category_id
    st.session_state.current_question_index = 0
    st.session_state.score = 0
    st.session_state.in_quiz = True
    st.session_state.quiz_over = False
    st.session_state.answered_questions = 0
    st.session_state.show_result = False

def end_quiz():
    st.session_state.in_quiz = False
    st.session_state.quiz_over = True

def get_category_questions(category_id):
    return [q for q in questions if q['category'] == category_id]

def next_question():
    st.session_state.current_question_index += 1
    st.session_state.show_result = False
    if st.session_state.current_question_index >= len(get_category_questions(st.session_state.current_category)):
        end_quiz()

def check_answer(answer_index):
    category_questions = get_category_questions(st.session_state.current_category)
    current_question = category_questions[st.session_state.current_question_index]
    if answer_index == current_question['correctAnswer']:
        st.session_state.score += 1
        st.session_state.last_answer_correct = True
    else:
        st.session_state.last_answer_correct = False
    st.session_state.answered_questions += 1
    st.session_state.show_result = True

# Main UI
if st.session_state.in_quiz and not st.session_state.quiz_over:
    # Quiz screen
    category_questions = get_category_questions(st.session_state.current_category)
    category = next((c for c in categories if c['id'] == st.session_state.current_category), None)
    
    st.markdown(f"# {category['name']}")
    st.markdown(f"Question {st.session_state.current_question_index + 1} of {len(category_questions)}")
    
    current_question = category_questions[st.session_state.current_question_index]
    
    st.markdown(f"## {current_question['question']}")
    
    if not st.session_state.show_result:
        for idx, option in enumerate(current_question['options']):
            if st.button(option, key=f"option_{idx}"):
                check_answer(idx)
    else:
        correct_answer = current_question['correctAnswer']
        for idx, option in enumerate(current_question['options']):
            if idx == correct_answer:
                st.success(f"✓ {option} (Correct Answer)")
            elif idx == (st.session_state.answered_questions - 1):
                if not st.session_state.last_answer_correct:
                    st.error(f"✗ {option}")
            else:
                st.write(option)
        
        st.markdown(f"**Score: {st.session_state.score}/{st.session_state.answered_questions}**")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Next Question"):
                next_question()
                st.rerun()
        with col2:
            if st.button("End Quiz"):
                end_quiz()
                st.rerun()

elif st.session_state.quiz_over:
    # Quiz over screen
    category = next((c for c in categories if c['id'] == st.session_state.current_category), None)
    category_questions = get_category_questions(st.session_state.current_category)
    
    st.markdown("# 🎉 Quiz Completed!")
    st.markdown(f"## Category: {category['name']}")
    st.markdown(f"## Final Score: {st.session_state.score}/{len(category_questions)}")
    
    percentage = (st.session_state.score / len(category_questions)) * 100
    st.markdown(f"### {percentage:.1f}%")
    
    # Save highscore
    player_name = st.text_input("Enter your name to save your score:")
    if st.button("Save Score"):
        if player_name:
            add_highscore(st.session_state.current_category, player_name, st.session_state.score)
            st.success(f"Score saved! {player_name}: {st.session_state.score}/{len(category_questions)}")
    
    if st.button("Back to Categories"):
        st.session_state.in_quiz = False
        st.session_state.quiz_over = False
        st.session_state.current_category = None
        st.rerun()

else:
    # Main menu screen
    st.markdown("# 🎓 Quizmaster")
    st.markdown("### Select a category to start")
    
    # Categories
    for category in categories:
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write(f"**{category['name']}**")
            st.write(category['description'])
        with col2:
            if st.button("Start", key=f"btn_{category['id']}"):
                start_quiz(category['id'])
                st.rerun()
        st.divider()
    
    # Highscores section
    st.markdown("## 🏆 Highscores")
    for category in categories:
        scores = get_highscores(category['id'], limit=5)
        if scores:
            st.markdown(f"### {category['name']}")
            for i, score in enumerate(scores, 1):
                st.write(f"{i}. {score['name']} - {score['score']} points")
