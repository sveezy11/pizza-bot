from flask import Flask, request, jsonify
import uuid

app = Flask(__name__)

print("🍕 ЗАПУСК ИСПРАВЛЕННОГО БОТА...")

# Меню пиццерии
menu = {
    "пиццы": {
        "маргарита": {"цена": 450, "описание": "Томатный соус, моцарелла, помидоры"},
        "пепперони": {"цена": 550, "описание": "Томатный соус, моцарелла, пепперони"}, 
        "гавайская": {"цена": 500, "описание": "Томатный соус, моцарелла, ветчина, ананасы"}
    }
}

# Для хранения диалогов
sessions = {}

class PizzaBot:
    def __init__(self):
        self.name = "Пицца-бот"
    
    def process(self, message, session_id):
        print(f"🔍 Получено сообщение: '{message}' для сессии {session_id}")
        
        # Создаем сессию если новой
        if session_id not in sessions:
            sessions[session_id] = {
                "step": "start",
                "selected_pizza": None
            }
            print("🆕 Создана новая сессия")
        
        session = sessions[session_id]
        msg = message.lower().strip()
        
        print(f"📊 Текущий шаг: {session['step']}, сообщение: '{msg}'")
        
        # Логика диалога
        if session["step"] == "start":
            response = self.start_dialog(session)
        elif session["step"] == "choose_pizza":
            response = self.choose_pizza(session, msg)
        elif session["step"] == "confirm":
            response = self.confirm_order(session, msg)
        else:
            response = "Давайте начнем сначала!"
        
        print(f"🤖 Ответ бота: {response[:50]}...")
        return response
    
    def start_dialog(self, session):
        session["step"] = "choose_pizza"
        
        response = "🍕 **Привет! Я Пицца-бот!** 🍕\n\n"
        response += "Помогу заказать пиццу!\n\n"
        response += "**Меню:**\n"
        
        for pizza, details in menu["пиццы"].items():
            response += f"• {pizza.capitalize()} - {details['цена']} руб.\n"
        
        response += "\n**Какую пиццу хотите?** (напишите название)"
        return response
    
    def choose_pizza(self, session, message):
        print(f"🔎 Ищем пиццу в сообщении: '{message}'")
        
        # Ищем пиццу в сообщении - БОЛЕЕ ГИБКИЙ ПОИСК
        selected = None
        for pizza in menu["пиццы"]:
            # Проверяем разные варианты написания
            if (pizza in message or 
                pizza[:4] in message or  # первые 4 буквы
                message in pizza):       # сообщение является частью названия пиццы
                selected = pizza
                print(f"✅ Найдена пицца: {selected}")
                break
        
        if selected:
            session["selected_pizza"] = selected
            session["step"] = "confirm"
            
            details = menu["пиццы"][selected]
            response = f"✅ **Отлично! Выбрана пицца '{selected.capitalize()}'!**\n\n"
            response += f"**Описание:** {details['описание']}\n"
            response += f"**Цена:** {details['цена']} руб.\n\n"
            response += "**Подтверждаете заказ?** (напишите ДА или НЕТ)"
            return response
        else:
            response = "❌ **Не понял ваш выбор.**\n\n"
            response += "Пожалуйста, выберите пиццу из меню:\n"
            for pizza in menu["пиццы"]:
                response += f"• {pizza.capitalize()}\n"
            response += "\n**Напишите точное название пиццы**"
            return response
    
    def confirm_order(self, session, message):
        print(f"🔎 Подтверждение заказа: '{message}'")
        
        if message in ["да", "yes", "конечно", "подтверждаю", "ага", "ок", "хочу"]:
            order_id = str(uuid.uuid4())[:8].upper()
            pizza = session["selected_pizza"]
            price = menu["пиццы"][pizza]["цена"]
            
            response = "🎉 **🎉 ЗАКАЗ ПОДТВЕРЖДЕН! 🎉** 🎉\n\n"
            response += f"**Номер заказа:** {order_id}\n"
            response += f"**Пицца:** {pizza.capitalize()}\n"  
            response += f"**Сумма:** {price} руб.\n\n"
            response += "⏰ **Доставка:** 30-40 минут\n"
            response += "📞 **Телефон:** 8-800-123-45-67\n\n"
            response += "**Спасибо за заказ! Приятного аппетита!** 🍕🚗"
            
            session["step"] = "completed"
            return response
            
        elif message in ["нет", "no", "отмена", "передумал", "стоп"]:
            session["step"] = "start"
            session["selected_pizza"] = None
            return "🔄 **Заказ отменен.** Давайте начнем сначала!"
            
        else:
            return "❓ **Пожалуйста, ответьте ДА или НЕТ**\nПодтверждаете заказ пиццы '" + session["selected_pizza"].capitalize() + "'?"

# Создаем бота
bot = PizzaBot()

# HTML страница с чатом
CHAT_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Чат с Пицца-ботом</title>
    <meta charset="utf-8">
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .chat-container {
            background: white;
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        h1 {
            color: #e74c3c;
            text-align: center;
            margin-bottom: 20px;
        }
        .messages {
            height: 400px;
            overflow-y: auto;
            border: 2px solid #e0e0e0;
            padding: 15px;
            margin-bottom: 15px;
            background: #f9f9f9;
            border-radius: 10px;
        }
        .message {
            margin: 12px 0;
            padding: 10px 15px;
            border-radius: 10px;
            max-width: 80%;
            line-height: 1.4;
        }
        .user {
            background: #007bff;
            color: white;
            margin-left: auto;
            text-align: right;
        }
        .bot {
            background: #e9ecef;
            margin-right: auto;
            border: 1px solid #ddd;
        }
        .input-area {
            display: flex;
            gap: 10px;
        }
        input {
            flex: 1;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
        }
        input:focus {
            border-color: #007bff;
            outline: none;
        }
        button {
            background: #28a745;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
        }
        button:hover {
            background: #218838;
        }
    </style>
</head>
<body>
    <div class="chat-container">
        <h1>💬 Чат с Пицца-ботом 🍕</h1>
        <div class="messages" id="messages">
            <div class="message bot">
                <strong>Бот:</strong> Привет! Я помогу заказать пиццу! 🍕<br>
                Просто напишите "привет" чтобы начать!
            </div>
        </div>
        <div class="input-area">
            <input type="text" id="userInput" placeholder="Введите сообщение..." autocomplete="off">
            <button onclick="sendMessage()">Отправить</button>
        </div>
    </div>

    <script>
        let sessionId = Date.now().toString();
        
        function handleEnter(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
        
        function sendMessage() {
            const input = document.getElementById('userInput');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Показываем сообщение пользователя
            addMessage('Вы', message, 'user');
            input.value = '';
            
            // Отправляем боту
            fetch('/api/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    message: message,
                    session_id: sessionId
                })
            })
            .then(response => response.json())
            .then(data => {
                addMessage('Бот', data.response, 'bot');
            })
            .catch(error => {
                addMessage('Бот', 'Ошибка соединения 😞', 'bot');
            });
        }
        
        function addMessage(sender, text, type) {
            const messages = document.getElementById('messages');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            
            // Сохраняем переносы строк
            text = text.replace(/\\n/g, '<br>');
            
            messageDiv.innerHTML = `<strong>${sender}:</strong> ${text}`;
            messages.appendChild(messageDiv);
            messages.scrollTop = messages.scrollHeight;
        }
        
        // Обработка Enter
        document.getElementById('userInput').addEventListener('keypress', handleEnter);
        
        // Фокус на поле ввода
        document.getElementById('userInput').focus();
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return CHAT_HTML

@app.route('/api/chat', methods=['POST'])
def api_chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        session_id = data.get('session_id', str(uuid.uuid4()))
        
        if not user_message:
            return jsonify({
                'response': 'Пожалуйста, введите сообщение.',
                'session_id': session_id
            })
        
        bot_response = bot.process(user_message, session_id)
        
        return jsonify({
            'response': bot_response,
            'session_id': session_id
        })
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return jsonify({
            'response': 'Извините, произошла ошибка. Попробуйте еще раз.',
            'session_id': session_id
        })

@app.route('/menu')
def show_menu():
    return jsonify(menu)

if __name__ == '__main__':
    print("=" * 50)
    print("🤖 ИСПРАВЛЕННЫЙ ЧАТ-БОТ ЗАПУЩЕН!")
    print("💬 Откройте: http://localhost:5000")
    print("🔧 Добавлена отладка и улучшено распознавание")
    print("🛑 Стоп: Ctrl+C")
    print("=" * 50)
    app.run(debug=True, port=5000)