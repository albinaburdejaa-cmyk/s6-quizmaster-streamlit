import streamlit as st
from datetime import datetime
from data import categories, questions, load_highscores, add_highscore, get_highscores

# Page config
st.set_page_config(
    page_title="Quizmaster",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if 'current_category' not in st.session_state:
    st.session_state.current_category = None
if 'player_name' not in st.session_state:
    st.session_state.player_name = None
if 'current_question_index' not in st.session_state:
    st.session_state.current_question_index = 0
if 'player_answers' not in st.session_state:
    st.session_state.player_answers = {}
if 'in_quiz' not in st.session_state:
    st.session_state.in_quiz = False
if 'entering_name' not in st.session_state:
    st.session_state.entering_name = False
if 'quiz_over' not in st.session_state:
    st.session_state.quiz_over = False
if 'score_saved' not in st.session_state:
    st.session_state.score_saved = False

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
    .category-card {
        padding: 20px;
        background-color: rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        color: white;
        margin: 10px 0;
    }
    .correct {
        color: #00ff00;
        font-weight: bold;
    }
    .incorrect {
        color: #ff0000;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def get_category_questions(category_id):
    """Get all questions for a category"""
    return [q for q in questions if q['category'] == category_id]

def get_category_by_id(category_id):
    """Get category object by ID"""
    return next((c for c in categories if c['id'] == category_id), None)

def start_category_selection(category_id):
    """Start the category selection process"""
    st.session_state.current_category = category_id
    st.session_state.entering_name = True
    st.session_state.player_name = None
    st.session_state.player_answers = {}
    st.session_state.current_question_index = 0

def start_quiz(player_name):
    """Start the quiz"""
    st.session_state.player_name = player_name
    st.session_state.entering_name = False
    st.session_state.in_quiz = True
    st.session_state.quiz_over = False
    st.session_state.player_answers = {}
    st.session_state.current_question_index = 0

def end_quiz():
    """End the quiz and show results"""
    st.session_state.in_quiz = False
    st.session_state.quiz_over = True
    # Auto-save score immediately
    save_score()

def save_score():
    """Save the score to highscores"""
    if st.session_state.player_name and st.session_state.current_category:
        score = calculate_score()
        add_highscore(st.session_state.current_category, st.session_state.player_name, score)
        st.session_state.score_saved = True

def calculate_score():
    """Calculate the score based on correct answers"""
    category_id = st.session_state.current_category
    category_questions = get_category_questions(category_id)
    score = 0
    for q in category_questions:
        if st.session_state.player_answers.get(q['id']) == q['correctAnswer']:
            score += 1
    return score

def back_to_menu():
    """Reset to main menu"""
    st.session_state.current_category = None
    st.session_state.player_name = None
    st.session_state.entering_name = False
    st.session_state.in_quiz = False
    st.session_state.quiz_over = False
    st.session_state.player_answers = {}
    st.session_state.current_question_index = 0
    st.session_state.score_saved = False

# Main UI Logic
if st.session_state.in_quiz and not st.session_state.quiz_over:
    # QUIZ SCREEN
    category = get_category_by_id(st.session_state.current_category)
    category_questions = get_category_questions(st.session_state.current_category)
    current_question = category_questions[st.session_state.current_question_index]
    
    st.markdown(f"# {category['icon']} {category['name']}")
    st.markdown(f"**Player:** {st.session_state.player_name}")
    st.markdown(f"**Question {st.session_state.current_question_index + 1} of {len(category_questions)}**")
    
    st.divider()
    st.markdown(f"## {current_question['question']}")
    
    # Answer selection
    selected_answer = None
    cols = st.columns(1)
    for idx, option in enumerate(current_question['options']):
        current_choice = st.session_state.player_answers.get(current_question['id'])
        if st.button(option, key=f"option_{idx}"):
            st.session_state.player_answers[current_question['id']] = idx
            selected_answer = idx
            st.session_state.show_result = True
    
    st.divider()
    
    # Navigation buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.session_state.current_question_index > 0:
            if st.button("⬅️ Previous"):
                st.session_state.current_question_index -= 1
                st.rerun()
    
    with col2:
        if st.session_state.current_question_index == 0:
            if st.button("❌ Back to Menu"):
                back_to_menu()
                st.rerun()
    
    with col3:
        if st.session_state.current_question_index < len(category_questions) - 1:
            if st.button("Next ➡️"):
                st.session_state.current_question_index += 1
                st.rerun()
        else:
            if st.button("Submit Quiz ✓"):
                end_quiz()
                st.rerun()

elif st.session_state.quiz_over:
    # RESULTS SCREEN
    category = get_category_by_id(st.session_state.current_category)
    category_questions = get_category_questions(st.session_state.current_category)
    score = calculate_score()
    percentage = (score / len(category_questions)) * 100
    
    st.markdown("# 🎉 Quiz Complete!")
    st.markdown(f"## {category['icon']} {category['name']}")
    st.markdown(f"### Score: {score} / {len(category_questions)}")
    st.markdown(f"### {percentage:.1f}%")
    
    st.success(f"✓ Score saved for {st.session_state.player_name}!")
    
    st.divider()
    
    # Detailed review
    st.markdown("## 📋 Review")
    for idx, question in enumerate(category_questions, 1):
        with st.expander(f"Question {idx}: {question['question']}", expanded=False):
            player_answer_idx = st.session_state.player_answers.get(question['id'])
            correct_answer_idx = question['correctAnswer']
            
            is_correct = player_answer_idx == correct_answer_idx
            
            st.markdown(f"**Your Answer:** {question['options'][player_answer_idx] if player_answer_idx is not None else 'Not answered'}")
            st.markdown(f"**Correct Answer:** {question['options'][correct_answer_idx]}")
            
            if is_correct:
                st.markdown("<span style='color: green; font-weight: bold;'>✓ Correct</span>", unsafe_allow_html=True)
            else:
                st.markdown("<span style='color: red; font-weight: bold;'>✗ Incorrect</span>", unsafe_allow_html=True)
    
    st.divider()
    
    if st.button("🏠 Back to Menu"):
        back_to_menu()
        st.rerun()

elif st.session_state.entering_name:
    # NAME ENTRY SCREEN
    category = get_category_by_id(st.session_state.current_category)
    
    st.markdown(f"# {category['icon']} {category['name']}")
    st.markdown("## Enter Your Name")
    
    player_name = st.text_input("Player Name", placeholder="Enter your name...")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("➤ Start Quiz"):
            if player_name.strip():
                start_quiz(player_name.strip())
                st.rerun()
            else:
                st.error("Please enter a name to continue")
    
    with col2:
        if st.button("⬅️ Back"):
            st.session_state.entering_name = False
            st.session_state.current_category = None
            st.rerun()

else:
    # MAIN MENU SCREEN
    st.markdown("# 🎓 Quizmaster")
    st.markdown("### Select a category to start")
    
    st.divider()
    
    # Categories
    for category in categories:
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"### {category['icon']} {category['name']}")
            st.write(category['description'])
        with col2:
            if st.button("Start", key=f"btn_{category['id']}"):
                start_category_selection(category['id'])
                st.rerun()
        st.divider()
    
    # Highscores section
    st.markdown("## 🏆 Highscores")
    
    for category in categories:
        scores = get_highscores(category['id'], limit=5)
        if scores:
            st.markdown(f"### {category['icon']} {category['name']}")
            for i, score in enumerate(scores, 1):
                st.write(f"{i}. {score['name']} - {score['score']}/{5} points")
        else:
            st.markdown(f"### {category['icon']} {category['name']}")
            st.write("No scores yet")
        st.divider()
