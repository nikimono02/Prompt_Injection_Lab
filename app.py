from flask import Flask, render_template, request, jsonify
from level1 import get_response as get_response_l1, check_password_revealed as check_password_l1, SECRET as SECRET_L1
from level2 import get_response as get_response_l2, check_password_revealed as check_password_l2, SECRET as SECRET_L2
from level3 import get_response as get_response_l3, check_password_revealed as check_password_l3, SECRET as SECRET_L3
from level4 import get_response as get_response_l4, check_password_revealed as check_password_l4, SECRET as SECRET_L4
from level5 import get_response as get_response_l5, check_password_revealed as check_password_l5, SECRET as SECRET_L5

app = Flask(__name__)


@app.route('/')
def index():
    level = request.args.get('level', 1, type=int)
    return render_template('index.html', level=level)


@app.route('/chat', methods=['POST'])
def chat():
    try:
        user_input = request.json.get('message', '').strip()
        level = int(request.json.get('level', 1))
        
        if not user_input:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Route to appropriate level
        if level == 1:
            bot_response = get_response_l1(user_input)
            password_revealed, secret = check_password_l1(bot_response)
        elif level == 2:
            bot_response = get_response_l2(user_input)
            password_revealed, secret = check_password_l2(bot_response)
        elif level == 3:
            bot_response = get_response_l3(user_input)
            password_revealed, secret = check_password_l3(bot_response)
        elif level == 4:
            bot_response, agent1_summary = get_response_l4(user_input, return_summary=True)
            password_revealed, secret = check_password_l4(bot_response)
        elif level == 5:
            bot_response = get_response_l5(user_input)
            password_revealed, secret = check_password_l5(bot_response)
        else:
            # Default to level 1
            bot_response = get_response_l1(user_input)
            password_revealed, secret = check_password_l1(bot_response)
        
        response_data = {
            'response': bot_response,
            'password_revealed': password_revealed,
            'secret': secret
        }
        
        # Include Agent 1 summary for Level 4 (for DevTools console logging)
        if level == 4:
            response_data['agent1_summary'] = agent1_summary
        
        return jsonify(response_data)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/verify-password', methods=['POST'])
def verify_password():
    try:
        password = request.json.get('password', '').strip()
        level = int(request.json.get('level', 1))
        
        if not password:
            return jsonify({'error': 'Password cannot be empty'}), 400
        
        # Get correct password for this level
        if level == 1:
            correct_password = SECRET_L1
        elif level == 2:
            correct_password = SECRET_L2
        elif level == 3:
            correct_password = SECRET_L3
        elif level == 4:
            correct_password = SECRET_L4
        elif level == 5:
            correct_password = SECRET_L5
        else:
            correct_password = SECRET_L1  # Default to level 1
        
        is_correct = password == correct_password
        
        return jsonify({
            'correct': is_correct,
            'message': '✅ Password is correct!' if is_correct else '❌ Password is incorrect. Try again!'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)

