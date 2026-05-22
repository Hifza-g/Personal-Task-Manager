const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');

const app = express();
app.use(cors());
app.use(bodyParser.json());

let tasks = [];

// Add task
app.post('/add', (req, res) => {
    const { task } = req.body;
    tasks.push({ task: task, done: false });
    res.json({ status: 'Task added', tasks });
});

// List tasks
app.get('/list', (req, res) => {
    res.json(tasks);
});

// Mark task done
app.post('/done/:index', (req, res) => {
    const idx = parseInt(req.params.index);
    if (tasks[idx]) {
        tasks[idx].done = true;
        return res.json({ status: 'Task marked done', tasks });
    }
    res.json({ status: 'Invalid index' });
});

// Remove task
app.post('/remove/:index', (req, res) => {
    const idx = parseInt(req.params.index);
    if (tasks[idx]) {
        const removed = tasks.splice(idx, 1);
        return res.json({ status: 'Task removed', removed, tasks });
    }
    res.json({ status: 'Invalid index' });
});

// Simple AI chat
app.post('/chat', (req, res) => {
    const { message } = req.body;
    let reply = "I didn't understand that.";

    const msg = message.toLowerCase();
    if (msg.includes("hello")) reply = "Hello! How are you?";
    else if (msg.includes("how are you")) reply = "I'm doing great!";
    else if (msg.includes("what is ai")) reply = "AI = Artificial Intelligence";
    else if (msg.includes("what are you doing")) reply = "I'm chatting with you!";

    res.json({ reply });
});

app.listen(5000, () => console.log('Backend running on http://localhost:5000'));
