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
        return res.json({ status: 'Task removed', removed });
    }
    res.json({ status: 'Invalid index' });
});

app.listen(5000, () => console.log('Backend running on http://localhost:5000'));
