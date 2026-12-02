from flask import Flask, redirect, render_template_string, request, url_for
from grades import calculate_average, get_highest_grade, get_status, is_valid_grade

app = Flask(__name__)

students = []
next_id = 1

HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Student Grade Manager</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 760px; margin: 40px auto; padding: 0 16px; }
    .stats { display: flex; gap: 16px; margin-bottom: 20px; flex-wrap: wrap; }
    .card { border: 1px solid #ddd; border-radius: 8px; padding: 12px 16px; min-width: 110px; }
    table { width: 100%; border-collapse: collapse; margin-top: 16px; }
    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
    .error { color: #b00020; margin-bottom: 12px; }
  </style>
</head>
<body>
  <h1>Student Grade Manager</h1>
  {% if error %}<p class="error">{{ error }}</p>{% endif %}
  <form method="post" action="/">
    <input type="text" name="name" placeholder="Student name" required>
    <input type="number" name="grade" placeholder="Grade (0-100)" required>
    <button type="submit">Add Student</button>
  </form>

  <div class="stats" style="margin-top: 20px;">
    <div class="card"><strong>Total:</strong> {{ total }}</div>
    <div class="card"><strong>Average:</strong> {{ average }}</div>
    <div class="card"><strong>Highest:</strong> {{ highest }}</div>
    <div class="card"><strong>Passed:</strong> {{ passed }}</div>
    <div class="card"><strong>Failed:</strong> {{ failed }}</div>
  </div>

  <table>
    <thead>
      <tr><th>ID</th><th>Name</th><th>Grade</th><th>Status</th><th>Action</th></tr>
    </thead>
    <tbody>
      {% for s in students %}
      <tr>
        <td>{{ s.id }}</td>
        <td>{{ s.name }}</td>
        <td>{{ s.grade }}</td>
        <td>{{ s.status }}</td>
        <td>
          <form method="post" action="/delete/{{ s.id }}" style="display:inline;">
            <button type="submit">Delete</button>
          </form>
        </td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    global next_id
    error = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        raw_grade = request.form.get("grade", "").strip()
        try:
            grade_val = int(raw_grade)
        except ValueError:
            grade_val = None

        if not name or not is_valid_grade(grade_val):
            error = "Enter a valid name and an integer grade between 0 and 100."
        else:
            students.append({
                "id": next_id,
                "name": name,
                "grade": grade_val,
                "status": get_status(grade_val),
            })
            next_id += 1
            return redirect(url_for("index"))

    grade_values = [s["grade"] for s in students]
    total = len(students)
    passed = sum(1 for s in students if s["status"] == "Passed")
    failed = total - passed

    return render_template_string(
        HTML_TEMPLATE,
        students=students,
        total=total,
        average=round(calculate_average(grade_values), 2),
        highest=get_highest_grade(grade_values),
        passed=passed,
        failed=failed,
        error=error,
    )


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    global students
    students = [s for s in students if s["id"] != student_id]
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)