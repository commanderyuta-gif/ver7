from flask import Flask, render_template, request, redirect, url_for, jsonify
import time

app = Flask(__name__)

# ===== グローバル状態（研究用・メモリ管理） =====
participants = {i: None for i in range(1, 6)}   # 入力値
input_history = {i: [] for i in range(1, 6)}
trial_count = 0
result = "待機中"
experiment_active = False

# ===== 共通 =====
@app.route("/")
def join():
    return render_template("join.html")

# ===== 参加者 =====
@app.route("/participant/<int:pid>")
def participant(pid):
    return render_template("participants.html", pid=pid)

@app.route("/submit/<int:pid>", methods=["POST"])
def submit(pid):
    if not experiment_active:
        return "", 204
    value = int(request.form["value"])
    participants[pid] = value
    input_history[pid].append(value)
    return redirect(url_for("participant", pid=pid))

# ===== 管理者 =====
@app.route("/admin")
def admin():
    return render_template("admin.html")

@app.route("/start", methods=["POST"])
def start_experiment():
    global experiment_active, trial_count, result, participants
    experiment_active = True
    trial_count = 1
    result = "試行中"
    participants = {i: None for i in range(1, 6)}
    return "", 204

@app.route("/check", methods=["POST"])
def check():
    global trial_count, result
    values = list(participants.values())
    if None in values:
        return "", 204

    if len(set(values)) == 5:
        result = "成功"
        return "", 204
    else:
        result = "失敗"
        trial_count += 1
        for k in participants:
            participants[k] = None
        return "", 204

@app.route("/next", methods=["POST"])
def next_experiment():
    global experiment_active, trial_count, result, participants, input_history
    experiment_active = False
    trial_count = 0
    result = "待機中"
    participants = {i: None for i in range(1, 6)}
    input_history = {i: [] for i in range(1, 6)}
    return "", 204

# ===== 状態取得（自動更新用） =====
@app.route("/status")
def status():
    return jsonify({
        "participants": participants,
        "history": input_history,
        "trial": trial_count,
        "result": result,
        "active": experiment_active
    })

if __name__ == "__main__":
    app.run(debug=True)
