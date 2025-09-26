def generate_feedback(user_history):
    topic_scores = {}
    for h in user_history:
        topic = h["topic"]
        topic_scores.setdefault(topic, []).append(1 if h["correct"] else 0)
    
    weak_topics = [t for t, scores in topic_scores.items() if sum(scores)/len(scores) < 0.5]
    
    feedback = []
    if weak_topics:
        feedback.append(f"You need to focus more on: {', '.join(weak_topics)}.")
    else:
        feedback.append("Great job! Keep practicing harder questions.")
    
    return {"feedback": feedback}
