from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import pytz

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    scheduled_time = db.Column(db.DateTime, nullable=False)

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        scheduled_time_str = request.form['scheduled_time']

        ist = pytz.timezone('Asia/Kolkata')
        now_ist = datetime.now(ist)

        if scheduled_time_str:
            scheduled_time = datetime.strptime(scheduled_time_str, '%Y-%m-%dT%H:%M')
            scheduled_time = ist.localize(scheduled_time)

        todo = Todo(title=title, description=description, created_at=now_ist, scheduled_time=scheduled_time)

        db.session.add(todo)
        db.session.commit() 
        return redirect(url_for('home'))

    todos = Todo.query.all()
    return render_template('index.html', todos=todos)

@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    if request.method == 'POST':
        todo = Todo.query.get_or_404(id)
        ist = pytz.timezone('Asia/Kolkata')
        todo.title = request.form['title']
        todo.description = request.form['description']
        scheduled_time_str = request.form['scheduled_time']
        if scheduled_time_str:
            scheduled_time = datetime.strptime(scheduled_time_str, '%Y-%m-%dT%H:%M')
            scheduled_time = ist.localize(scheduled_time)
        todo.scheduled_time = scheduled_time
        db.session.commit()
        return redirect(url_for('home'))

    todo = Todo.query.get_or_404(id)
    return render_template('update.html', todo=todo)

@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    todo = Todo.query.get_or_404(id)
    db.session.delete(todo)
    db.session.commit()
    return ('', 204)    

@app.route('/search', methods=['GET'])  # Search route
def search():
   query = request.args.get('query') 
   message = None
    
   if query and query.strip():         
        todos = Todo.query.filter(
            Todo.title.ilike(f'%{query.strip()}%')
        ).all()
        if not todos:
            message = f'No todos found for "{query.strip()}"'
   else:
       todos = Todo.query.all()
   return render_template('index.html', todos=todos, message=message)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
