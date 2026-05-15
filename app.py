from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime, timedelta

app = Flask(__name__)

DATA_FILE = 'entries.json'

def load_entries():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_entries(entries):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)

entries = load_entries()

# Главная страница
@app.route('/')
def index():
    return render_template('index.html', entries=entries)

# Просмотр записи
@app.route('/entry/<int:entry_id>')
def detail(entry_id):
    if 0 <= entry_id < len(entries):
        return render_template('detail.html', entry=entries[entry_id], entry_id=entry_id)
    return "Запись не найдена", 404

# Добавление записи
@app.route('/add', methods=['GET', 'POST'])
def add_entry():
    global entries
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        date = datetime.now().strftime('%Y-%m-%d %H:%M')
        
        entries.append({
            'title': title,
            'content': content,
            'date': date
        })
        save_entries(entries)
        return redirect(url_for('index'))
    
    return render_template('add.html')

# Редактирование записи
@app.route('/edit/<int:entry_id>', methods=['GET', 'POST'])
def edit_entry(entry_id):
    global entries
    if request.method == 'POST':
        if 0 <= entry_id < len(entries):
            entries[entry_id]['title'] = request.form['title']
            entries[entry_id]['content'] = request.form['content']
            save_entries(entries)
        return redirect(url_for('index'))
    
    if 0 <= entry_id < len(entries):
        return render_template('edit.html', entry=entries[entry_id], entry_id=entry_id)
    return "Запись не найдена", 404

# Удаление записи
@app.route('/delete/<int:entry_id>', methods=['POST'])
def delete_entry(entry_id):
    global entries
    if 0 <= entry_id < len(entries):
        entries.pop(entry_id)
        save_entries(entries)
    return redirect(url_for('index'))

# Поиск
@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    if query:
        filtered = [e for e in entries if query in e['title'].lower()]
    else:
        filtered = entries
    return render_template('index.html', entries=filtered)

# Фильтр за неделю
@app.route('/filter/week')
def filter_week():
    week_ago = datetime.now() - timedelta(days=7)
    filtered = []
    for e in entries:
        try:
            entry_date = datetime.strptime(e['date'], '%Y-%m-%d %H:%M')
            if entry_date >= week_ago:
                filtered.append(e)
        except:
            pass
    return render_template('index.html', entries=filtered)

# Запуск приложения
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)