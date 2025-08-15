from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Required for sessions

quiz = [
    {
        "question": "What is the capital of France?",
        "options": ["Berlin", "London", "Paris", "Madrid"],
        "answer": "Paris",
        "explanation": "Paris is the capital and most populous city of France."
    },
    {
        "question": "Who wrote 'Romeo and Juliet'?",
        "options": ["Shakespeare", "Tolstoy", "Twain", "Dickens"],
        "answer": "Shakespeare",
        "explanation": "'Romeo and Juliet' is a famous tragedy written by William Shakespeare."
    },
    {
        "question": "What is 2 + 2?",
        "options": ["3", "4", "5", "6"],
        "answer": "4",
        "explanation": "2 + 2 equals 4."
    }
]

@app.route('/')
def home():
    session.clear()
    session['current_q'] = 0
    session['score'] = 0
    return redirect(url_for('quiz_page'))

@app.route('/quiz', methods=['GET', 'POST'])
def quiz_page():
    current_q = session.get('current_q', 0)
    score = session.get('score', 0)
    feedback = None
    explanation = None
    show_feedback = False

    if current_q >= len(quiz):
        return redirect(url_for('result'))

    question_data = quiz[current_q]

    if request.method == 'POST':
        selected = request.form.get('answer')
        correct = question_data['answer']

        show_feedback = True  # Show feedback on the same page

        if selected == correct:
            feedback = 'Correct!'
            score += 1
            session['score'] = score
        else:
            feedback = f'Incorrect! The correct answer was: {correct}.'

        explanation = question_data.get('explanation', '')
        # Do not advance question yet; wait for user to click 'Next'
        session['last_answer_correct'] = (selected == correct)

        return render_template('quiz.html',
                               q_num=current_q + 1,
                               total=len(quiz),
                               question=question_data['question'],
                               options=question_data['options'],
                               feedback=feedback,
                               explanation=explanation,
                               show_feedback=show_feedback)

    # GET Request: After feedback page, user clicks Next
    # Move to next question
    if session.get('last_answer_correct') is not None:
        session['current_q'] = current_q + 1
        session.pop('last_answer_correct')

        if session['current_q'] >= len(quiz):
            return redirect(url_for('result'))

        current_q = session['current_q']
        question_data = quiz[current_q]

    return render_template('quiz.html',
                           q_num=current_q + 1,
                           total=len(quiz),
                           question=question_data['question'],
                           options=question_data['options'],
                           show_feedback=False)

@app.route('/result')
def result():
    score = session.get('score', 0)
    total = len(quiz)
    return render_template('result.html', score=score, total=total)

if __name__ == '__main__':
    app.run(debug=True)
