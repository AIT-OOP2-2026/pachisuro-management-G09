from flask import Flask, render_template
from models import initialize_database, User, Record
from routes import blueprints
from stats.user_stats import user_ranking
from stats.record_stats import monthly_balance_by_user
from stats.machine_stats import machine_balance

app = Flask(__name__)

# データベースの初期化
initialize_database()

# Blueprintの登録
for bp in blueprints:
    app.register_blueprint(bp)

@app.route('/')
def index():
    return render_template(
        'index.html',
        user_chart=user_ranking(),
        record_chart=monthly_balance_by_user(),
        user_count=User.select().count(),
        record_count=Record.select().count(),
        machine_chart=machine_balance(),
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
