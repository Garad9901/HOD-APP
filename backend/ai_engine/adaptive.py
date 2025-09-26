import random
from sqlalchemy.orm import Session
from ..models import QuizAttempt, UserAnswer, Question, Quiz

def fetch_user_attempts(user_id: int, db: Session):
    """
    Fetch user history from database.
    Returns list of dicts: [{topic: str, correct: bool, time_taken: float}]
    """
    attempts = db.query(QuizAttempt).filter(QuizAttempt.user_id == user_id).all()
    user_history = []
    for attempt in attempts:
        answers = db.query(UserAnswer).filter(UserAnswer.attempt_id == attempt.id).all()
        for answer in answers:
            question = db.query(Question).filter(Question.id == answer.question_id).first()
            if question:
                quiz = db.query(Quiz).filter(Quiz.id == question.quiz_id).first()
                topic = quiz.category if quiz else "unknown"
                correct = answer.is_correct
                time_taken = attempt.time_taken / attempt.total_questions if attempt.total_questions > 0 else 0.0
                user_history.append({
                    "topic": topic,
                    "correct": correct,
                    "time_taken": time_taken
                })
    return user_history

def fetch_questions(db: Session):
    """
    Fetch all questions grouped by difficulty.
    Returns dict: {easy: [...], medium: [...], hard: [...]}
    Each question is a dict with id, question_text, options, etc.
    """
    questions = db.query(Question).all()
    question_bank = {"easy": [], "medium": [], "hard": []}
    for q in questions:
        if q.difficulty in question_bank:
            question_bank[q.difficulty].append({
                "id": q.id,
                "question_text": q.question_text,
                "option_a": q.option_a,
                "option_b": q.option_b,
                "option_c": q.option_c,
                "option_d": q.option_d,
                "correct_option": q.correct_option,
                "explanation": q.explanation
            })
    return question_bank

def adaptive_question_selector(user_history, question_bank):
    """
    user_history: list of dicts [{topic: str, correct: bool, time_taken: float}]
    question_bank: dict by difficulty {easy: [...], medium: [...], hard: [...]}
    """
    correct_rate = sum(1 for x in user_history if x["correct"]) / len(user_history) if user_history else 0.5

    if correct_rate < 0.5:
        difficulty = "easy"
    elif correct_rate > 0.8:
        difficulty = "hard"
    else:
        difficulty = "medium"

    return random.sample(question_bank[difficulty], k=min(5, len(question_bank[difficulty])))
