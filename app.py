import os
from datetime import timedelta
from flask_session import Session
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)
app.config["SESSION_TYPE"] = "filesystem"
app.secret_key = 'white_orchid_safe_key_2026_!!'
Session(app)

db = SQL("sqlite:///myfarm.db")
FOLDER_UPLOAD = 'static/photos'
app.config['FOLDER_UPLOAD'] = FOLDER_UPLOAD


@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
def index():
    return render_template("index.html")


@app.route('/dashboard', methods=['GET', 'POST'])
def upload_object():
    if request.method == "POST":
        object_name = request.form.get('name')
        object_type = request.form.get('type')
        object_article = request.form.get('article')
        object_image = request.files.get('image')

        if not (object_image and object_name and object_article and object_type) or object_image.filename == '':
            return "في حاجة ناقصة ❌"

        imagename = secure_filename(object_image.filename)
        object_image.save(os.path.join(app.config['FOLDER_UPLOAD'], imagename))

        db.execute("INSERT INTO farm (name, image_filename, article, type) VALUES (?, ?, ?, ?)",
                   object_name, imagename, object_article, object_type)

        return redirect("/dashboard")

    else:
        types_farm = ["شتلات الفواكه", "شتلات الخضروات", "الدجاج",
                      "البط", "الأرانب", "النعام", "الحمام", "الأغنام"]
        return render_template("dashboard.html", types_farm=types_farm)


@app.route("/category/<name>")
def show(name):
    if name == "المواشي و الطيور":
        livestocks = [
            {"name": "الدجاج", "img": "chicken.avif", "article": 'تعتبر الدواجن الركيزة الأساسية لأي مشروع إنتاج حيواني ناجح، سواء كنت تستهدف الاكتفاء الذاتي أو الاستثمار التجاري. نقدم لكم مجموعة من أجود سلالات الكتاكيت، تشمل سلالات "التسمين" ذات معدلات النمو القياسية، وسلالات "البياض" عالية الإنتاجية. جميع طيورنا تخضع لبرامج تحصين دقيقة لضمان بداية قوية لدورتك الإنتاجية.'},
            {"name": "البط", "img": "duck.avif", "article": 'يتميز البط بقدرته العالية على التكيف مع مختلف الظروف البيئية ومقاومته الطبيعية للأمراض. نوفر لكم العديد من السلالات نقية مثل البط "المسكوفي" المعروف بجودة لحمه، والبط "المولار" الذي يمتاز بسرعة تحويل الغذاء إلى وزن. اختيارك لسلالاتنا يضمن لك قطيعاً متجانساً وإنتاجاً وفيراً.'},
            {"name": "الأرانب", "img": "rabbit.avif",
                "article": 'إذا كنت تبحث عن دورة رأس مال سريعة، فإن تربية الأرانب هي الحل الأمثل بفضل قدرتها الفائقة على التكاثر. تضم قائمتنا سلالات مختارة بعناية (مثل النيوزيلندي والفيولين) التي تمتاز بخصوبة عالية وصفات وراثية ممتازة. نحن نوفر لك كتاكيت أرانب منحدرة من أصول قوية لضمان نجاح مشروعك.'},
            {"name": "الحمام", "img": "pigeon.avif", "article": 'تربية الحمام تجمع بين الهواية الممتعة والربح الوفير. نقدم لكم تشكيلة من الزغاليل والسلالات التي تلبي كافة الأغراض، سواء لإنتاج اللحم الفاخر أو للتربية والزينة. طيورنا تمتاز بالنشاط والحيوية، ومحصنة ضد الأمراض الشائعة لتكون إضافة قيمة لمزرعتك.'},
            {"name": "النعام", "img": "ostriche.avif", "article": 'يُعد النعام من المشاريع الرائدة ذات العوائد الاقتصادية المرتفعة، حيث الاستفادة من اللحوم الحمراء الصحية، الريش، والجلود الفاخرة. نوفر لكم كتاكيت نعام بأعمار مختلفة، تم اختيارها بأعلى معايير الجودة.'},
            {"name": "الأغنام", "img": "lamb.avif",
                "article": 'نقدم لكم نخبة من سلالات الأغنام التي تمتاز بالقدرة العالية على التحويل وجودة اللحم. سواء كنت ترغب في تأسيس قطيع أو التسمين الموسمي، فإن سلالاتنا (مثل البرقي والأوسيمي) هي خيارك الأفضل بفضل مناعتها القوية وقدرتها على تحمل التقلبات الجوية.'}
        ]
        return render_template("livestock.html", livestocks=livestocks)

    else:
        category_items = db.execute("SELECT * FROM farm WHERE type = ?", name)
        if name in ["شتلات الفواكه", "شتلات الخضروات"]:
            word = "الشتلات"
        elif name in ["الدجاج", "البط"]:
            word = "الكتاكيت"
        else:
            word = name
        return render_template("show.html", category_items=category_items, category_name=name, word=word)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        checks = {
            "Username": username,
            "Password": password,
            "Confirmation": confirmation
        }

        for key, value in checks.items():
            if not value:
                return render_template("message.html", message_name="تنبيه!", message=f"{key} ليس مكتوب ❌")

        if password != confirmation:
            return render_template("message.html", message_name="تنبيه!", message="الباسوورد ليس متطابق ❌")
        hashed_password = generate_password_hash(password)
        try:

            new_user_id = db.execute(
                "INSERT INTO users (username, hash) VALUES(?, ?)", username, hashed_password)
            session["user_id"] = new_user_id
            return redirect("/")
        except:
            return render_template("message.html", message_name="تنبيه!", message="عفواً، اسم المستخدم هذا محجوز بالفعل، جرب اسماً آخر❌")

    else:
        return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()

    if request.method == "POST":
        if not request.form.get("username"):
            return render_template("message.html", message_name="تنبيه!", message="الإسم ليس مكتوب❌")

        elif not request.form.get("password"):
            return render_template("message.html", message_name="تنبيه!", message="الباسوورد ليس مكتوب❌")

        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], request.form.get("password")):
            return render_template("message.html", message_name="تنبيه!", message="الحساب غير موجود❌ (تأكد من إدخال البيانات الصحيحة)")

        session["user_id"] = rows[0]["id"]

        return redirect("/")

    else:
        return render_template("login.html")


@app.route("/logout")
def logout():

    session.clear()
    return redirect("/")


@app.route("/article/<name>")
def showing(name):
    if name == "من نحن":
        return render_template("message.html", message_name="من نحن!", message="و الله المزرعة دي مش موجودة أصلا فمش عارف اقولك اية 🙄🙄")
    elif name == "سياسة الشحن":
        return render_template("message.html", message_name="سياسة الشحن!", message="معنديش حاجة ابيعها عشان اشحنهالك أصلا 🙂🙂")


@app.route("/basket", methods=["GET", "POST"])
def basket():
    if request.method == "POST":
        process = request.form.get("process")
        if process == "add":
            id_item = request.form.get("idofitem")
            num_item = request.form.get("numofitem")
            if not num_item:
                return render_template("message.html", message_name="تنبيه!", message="لم يتم إدخال العدد المطلوب ❌")
            db.execute("INSERT INTO user_orders (user_id, product_id, quantity) VALUES(?, ?, ?)",
                       session["user_id"], id_item, num_item)
            return "OK", 200
        elif process == "delete":
            idoforder = request.form.get("idoforder")
            db.execute("DELETE FROM user_orders WHERE id = ?", idoforder)
            return redirect("/basket")

    else:
        basket = db.execute(
            "SELECT name, image_filename, quantity, user_orders.id AS order_id FROM user_orders JOIN farm ON user_orders.product_id = farm.id WHERE user_orders.user_id = ?", session["user_id"])
        return render_template("basket.html", basket=basket)
