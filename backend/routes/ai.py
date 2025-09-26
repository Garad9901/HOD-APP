from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import User
from ..utils import get_current_user
from ..ai_engine.adaptive import adaptive_question_selector, fetch_user_attempts, fetch_questions
from ..ai_engine.plagiarism import semantic_similarity
from ..ai_engine.insights import generate_feedback

router = APIRouter()

@router.get("/quiz/adaptive")
async def get_adaptive_quiz(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == current_user["email"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_history = fetch_user_attempts(user.id, db)
    question_bank = fetch_questions(db)
    selected = adaptive_question_selector(user_history, question_bank)
    return {"questions": selected}

@router.post("/plagiarism/check")
async def check_plagiarism(submissions: List[str], current_user: dict = Depends(get_current_user)):
    sims = []
    for i in range(len(submissions)):
        for j in range(i+1, len(submissions)):
            score = semantic_similarity(submissions[i], submissions[j])
            if score > 0.8:
                sims.append({"pair": (i, j), "score": score})
    return {"plagiarism": sims}

@router.get("/insights")
async def get_insights(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == current_user["email"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_history = fetch_user_attempts(user.id, db)
    feedback = generate_feedback(user_history)
    return feedback
