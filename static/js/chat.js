let ws = null;
let currentUsername = null;
let currentRoom = null;

function connectToRoom() {
    const username = document.getElementById('usernameInput').value.trim();
    const room = document.getElementById('roomInput').value.trim();

    if (!username) {
        alert('Please enter a username');
        return;
    }

    if (!room) {
        alert('Please enter a room name');
        return;
    }

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;

    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
        currentUsername = username;
        currentRoom = room;
        updateConnectionStatus(true);
        
        ws.send(JSON.stringify({
            type: 'join',
            username: username,
            room_name: room
        }));

        document.getElementById('connectBtn').disabled = true;
        document.getElementById('usernameInput').disabled = true;
        document.getElementById('roomInput').disabled = true;
        document.getElementById('chatArea').style.display = 'flex';
        document.getElementById('roomTitle').textContent = room;
        document.getElementById('messageInput').focus();
    };

    ws.onmessage = (event) => {
        const message = JSON.parse(event.data);
        handleMessage(message);
    };

    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        addSystemMessage('Connection error', 'error');
    };

    ws.onclose = () => {
        updateConnectionStatus(false);
        document.getElementById('connectBtn').disabled = false;
        document.getElementById('usernameInput').disabled = false;
        document.getElementById('roomInput').disabled = false;
        document.getElementById('chatArea').style.display = 'none';
        addSystemMessage('Disconnected from server', 'error');
    };
}

function handleMessage(message) {
    switch (message.type) {
        case 'history':
            handleHistory(message.data);
            break;
        case 'message':
            addMessage(message.data);
            break;
        case 'user_joined':
            addSystemMessage(`${message.data.username} joined the room`);
            updateUserCount();
            break;
        case 'user_left':
            addSystemMessage(`${message.data.username} left the room`);
            updateUserCount();
            break;
        case 'error':
            addSystemMessage(`Error: ${message.data.error}`, 'error');
            break;
        default:
            console.log('Unknown message type:', message.type);
    }
}

function handleHistory(data) {
    const container = document.getElementById('messagesContainer');
    container.innerHTML = '';

    if (data.messages && data.messages.length > 0) {
        data.messages.forEach(msg => {
            addMessage(msg);
        });
    } else {
        addSystemMessage('No message history');
    }
}

function addMessage(data) {
    const container = document.getElementById('messagesContainer');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    const headerDiv = document.createElement('div');
    headerDiv.className = 'message-header';

    const usernameSpan = document.createElement('span');
    usernameSpan.className = 'message-username';
    usernameSpan.textContent = data.username;

    const timeSpan = document.createElement('span');
    timeSpan.className = 'message-timestamp';
    timeSpan.textContent = formatTime(data.timestamp);

    headerDiv.appendChild(usernameSpan);
    headerDiv.appendChild(timeSpan);

    const textDiv = document.createElement('div');
    textDiv.className = 'message-text';
    textDiv.textContent = data.content;

    contentDiv.appendChild(headerDiv);
    contentDiv.appendChild(textDiv);
    messageDiv.appendChild(contentDiv);

    container.appendChild(messageDiv);
    container.scrollTop = container.scrollHeight;
}

function addSystemMessage(text, type = 'system') {
    const container = document.getElementById('messagesContainer');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    const textDiv = document.createElement('div');
    textDiv.className = 'message-text';
    textDiv.textContent = text;

    contentDiv.appendChild(textDiv);
    messageDiv.appendChild(contentDiv);

    container.appendChild(messageDiv);
    container.scrollTop = container.scrollHeight;
}

function sendMessage() {
    const input = document.getElementById('messageInput');
    const message = input.value.trim();

    if (!message) return;

    if (!ws || ws.readyState !== WebSocket.OPEN) {
        alert('Not connected to server');
        return;
    }

    ws.send(JSON.stringify({
        type: 'message',
        content: message,
        room_name: currentRoom
    }));

    input.value = '';
    input.focus();
}

function handleKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

function disconnect() {
    if (ws) {
        ws.close();
    }
}

function updateConnectionStatus(connected) {
    const statusDiv = document.getElementById('connectionStatus');
    const infoText = document.getElementById('infoText');

    if (connected) {
        statusDiv.textContent = 'Connected';
        statusDiv.className = 'status connected';
        infoText.textContent = `Connected as: ${currentUsername}\nRoom: ${currentRoom}`;
    } else {
        statusDiv.textContent = 'Disconnected';
        statusDiv.className = 'status disconnected';
        infoText.textContent = 'Not connected';
        currentUsername = null;
        currentRoom = null;
    }
}

function formatTime(timestamp) {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
}

function updateUserCount() {
    const userCountSpan = document.getElementById('userCount');
    if (userCountSpan) {
        const currentCount = parseInt(userCountSpan.textContent.match(/\d+/)[0]) || 0;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('usernameInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') connectToRoom();
    });
    document.getElementById('roomInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') connectToRoom();
    });
});
