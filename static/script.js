document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('chat-form');
    const input = document.getElementById('user_input');
    const chatbox = document.getElementById('chatbox');
    if (!form || !input || !chatbox) return;

    const replies = {
        fever: 'Stay hydrated and rest. If your temperature is high, persistent, or accompanied by confusion or breathing trouble, seek urgent medical advice.',
        cold: 'Warm fluids, rest, and keeping track of how symptoms change may help. Contact a clinician if symptoms worsen or last longer than expected.',
        cough: 'Coughs have many causes. Try fluids and rest, and seek care promptly for chest pain, breathing difficulty, or coughing blood.',
        headache: 'Headaches can be linked to stress, dehydration, or many other causes. Rest, drink water, and seek urgent help for a sudden severe headache or neurological changes.',
        tired: 'Fatigue can have many causes, including sleep, stress, or illness. Notice when it happens and speak with a clinician if it is persistent or affecting daily life.',
        pain: 'Pain can have many causes. If it is severe, sudden, or persistent, contact a healthcare professional for personalised advice.'
    };

    const getReply = (message) => {
        const key = Object.keys(replies).find((word) => message.toLowerCase().includes(word));
        return key ? replies[key] : 'I can help you think through common symptoms. Could you share where you feel the issue, when it started, and whether it is getting better or worse?';
    };

    function addMessage(text, type, label) {
        const message = document.createElement('div');
        message.className = `message ${type}`;
        const messageLabel = document.createElement('span');
        messageLabel.className = 'message-label';
        messageLabel.textContent = label;
        message.append(messageLabel, document.createTextNode(text));
        chatbox.appendChild(message);
        chatbox.scrollTop = chatbox.scrollHeight;
    }

    function sendMessage(text) {
        const cleanText = text.trim();
        if (!cleanText) return;
        addMessage(cleanText, 'user', 'YOU');
        input.value = '';
        window.setTimeout(() => addMessage(getReply(cleanText), 'bot', 'PULSECARE ASSISTANT'), 450);
    }

    form.addEventListener('submit', (event) => { event.preventDefault(); sendMessage(input.value); });
    document.querySelectorAll('[data-message]').forEach((button) => button.addEventListener('click', () => sendMessage(button.dataset.message)));
});