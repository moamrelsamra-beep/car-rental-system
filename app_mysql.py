"""Car Rental System - Flask + MySQL (XAMPP)
Setup:  pip install flask pymysql   |  run: python app.py  ->  http://localhost:5000
Customer login: ahmed@mail.com / pass     Admin: /admin     Reports: /reports"""
import pymysql        
from pymysql.err import IntegrityError
from datetime import date
from flask import Flask, request, redirect, session, render_template_string, g, flash

app = Flask(__name__); app.secret_key = 'anu-db'
DB_CONFIG = dict(host='localhost', user='root', password='', database='rental_car',
                 cursorclass=pymysql.cursors.DictCursor, charset='utf8mb4')

def db():
    if 'db' not in g: g.db = pymysql.connect(**DB_CONFIG)
    return g.db
@app.teardown_appcontext
def close(_):
    d = g.pop('db', None)
    if d: d.close()
def q(sql, a=()):
    with db().cursor() as c:
        c.execute(sql, a); return list(c.fetchall())
def x(sql, a=()):
    with db().cursor() as c:
        c.execute(sql, a)
    db().commit()

BASE = """<!doctype html><title>Car Rental</title><meta name=viewport content="width=device-width,initial-scale=1">
<style>body{font-family:sans-serif;margin:0;background:#f4f5f7}nav{background:#1f3a5f;padding:10px}nav a{color:#fff;margin-right:14px;text-decoration:none}
main{padding:14px;max-width:1000px;margin:auto}table{border-collapse:collapse;width:100%;background:#fff;font-size:14px}th,td{border:1px solid #ccc;padding:5px}th{background:#e3e8ef}
form.f{background:#fff;padding:10px;margin:10px 0;display:flex;flex-wrap:wrap;gap:6px}input,select,button{padding:6px}.m{background:#ffe9a8;padding:8px;margin:8px 0}div.s{overflow-x:auto}</style>
<nav><a href=/>Search Cars</a><a href=/my>My Reservations</a><a href=/admin>Admin</a><a href=/reports>Reports</a>
{% if session.cid %}<a href=/logout>Logout ({{session.cname}})</a>{% else %}<a href=/login>Login</a><a href=/register>Register</a>{% endif %}</nav>
<main>{% for m in get_flashed_messages() %}<div class=m>{{m}}</div>{% endfor %}{{body|safe}}</main>"""

TABLE = """{% macro tbl(rows) %}{% if rows %}<div class=s><table><tr>{% for k in rows[0].keys() %}<th>{{k}}</th>{% endfor %}</tr>
{% for r in rows %}<tr>{% for v in r.values() %}<td>{{v if v is not none else ''}}</td>{% endfor %}</tr>{% endfor %}</table></div>{% else %}<p>No data.</p>{% endif %}{% endmacro %}"""

def page(tpl, **kw):
    body = render_template_string(TABLE + tpl, **kw)
    return render_template_string(BASE, body=body)

def free(plate, s, e):
    c = q("SELECT status FROM car WHERE plate_id=%s", (plate,))
    if not c or c[0]['status'] == 'out_of_service': return False
    return not q("""SELECT 1 FROM reservation WHERE plate_id=%s AND status IN ('reserved','picked_up')
                    AND %s < end_date AND %s > start_date""", (plate, s, e))

# ---------- Customer side ----------
@app.route('/')
def search():
    a = request.args; where = ["c.status!='out_of_service'"]; p = []
    for col in ('brand', 'model', 'color', 'transmission', 'fuel', 'year', 'seats', 'office_id'):
        if a.get(col):
            like = col in ('brand', 'model', 'color')
            where.append(f"c.{col} LIKE %s" if like else f"c.{col}=%s")
            p.append(f"%{a[col]}%" if like else a[col])
    if a.get('max_rate'): where.append("c.daily_rate<=%s"); p.append(a['max_rate'])
    s, e = a.get('start', ''), a.get('end', '')
    if s and e:
        where.append("""NOT EXISTS(SELECT 1 FROM reservation r WHERE r.plate_id=c.plate_id
                        AND r.status IN ('reserved','picked_up') AND %s < r.end_date AND %s > r.start_date)""")
        p += [s, e]
    cars = q(f"SELECT c.*, o.name AS office FROM car c JOIN office o USING(office_id) WHERE {' AND '.join(where)}", p)
    return page("""<h2>Search available cars</h2><form class=f>
<input name=brand placeholder=Brand><input name=model placeholder=Model><input name=color placeholder=Color>
<input name=year placeholder=Year size=5><input name=seats placeholder=Seats size=5><input name=max_rate placeholder="Max rate" size=7>
<select name=transmission><option value="">Transmission<option>Manual<option>Automatic</select>
<select name=fuel><option value="">Fuel<option>Petrol<option>Diesel<option>Electric<option>Hybrid</select>
<select name=office_id><option value="">Office{% for o in offices %}<option value={{o.office_id}}>{{o.name}}{% endfor %}</select>
From <input type=date name=start value="{{a.start}}"> To <input type=date name=end value="{{a.end}}"><button>Search</button></form>
<div class=s><table><tr><th>Plate<th>Car<th>Year<th>Color<th>Trans.<th>Fuel<th>Seats<th>Rate/day<th>Office<th>Status<th></tr>
{% for c in cars %}<tr><td>{{c.plate_id}}<td>{{c.brand}} {{c.model}}<td>{{c.year}}<td>{{c.color}}<td>{{c.transmission}}<td>{{c.fuel}}<td>{{c.seats}}<td>{{c.daily_rate}}<td>{{c.office}}<td>{{c.status}}
<td><form method=post action=/reserve/{{c.plate_id}} style="display:flex;gap:3px">
<input type=date name=start value="{{a.start}}" required><input type=date name=end value="{{a.end}}" required>
<select name=pickup_office>{% for o in offices %}<option value={{o.office_id}} {{'selected' if o.office_id==c.office_id}}>{{o.name}}{% endfor %}</select>
<select name=return_office>{% for o in offices %}<option value={{o.office_id}}>{{o.name}}{% endfor %}</select><button>Reserve</button></form></tr>{% endfor %}</table></div>""",
        cars=cars, a=a, offices=q("SELECT * FROM office"))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        f = request.form
        try:
            x("INSERT INTO customer(name,email,password,phone,address,license_no) VALUES(%s,%s,%s,%s,%s,%s)",
              (f['name'], f['email'], f['password'], f['phone'], f['address'], f['license_no']))
            flash('Account created. Please log in.'); return redirect('/login')
        except IntegrityError:
            flash('Email or license number already registered.')
    return page("""<h2>Create account</h2><form class=f method=post><input name=name placeholder="Full name" required>
<input name=email type=email placeholder=Email required><input name=password type=password placeholder=Password required>
<input name=phone placeholder=Phone><input name=address placeholder=Address><input name=license_no placeholder="License no." required><button>Register</button></form>""")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u = q("SELECT * FROM customer WHERE email=%s AND password=%s", (request.form['email'], request.form['password']))
        if u: session['cid'], session['cname'] = u[0]['customer_id'], u[0]['name']; return redirect('/')
        flash('Wrong email or password.')
    return page("""<h2>Login</h2><form class=f method=post><input name=email placeholder=Email><input name=password type=password placeholder=Password><button>Login</button></form>""")

@app.route('/logout')
def logout(): session.clear(); return redirect('/')

@app.route('/reserve/<plate>', methods=['POST'])
def reserve(plate):
    if not session.get('cid'): flash('Please log in first.'); return redirect('/login')
    f = request.form
    if f['end'] < f['start'] or f['start'] < date.today().isoformat():
        flash('Invalid dates.'); return redirect('/')
    if not free(plate, f['start'], f['end']):
        flash('Car is not available for those dates.'); return redirect('/')
    x("INSERT INTO reservation(customer_id,plate_id,pickup_office,return_office,start_date,end_date) VALUES(%s,%s,%s,%s,%s,%s)",
      (session['cid'], plate, f['pickup_office'], f['return_office'], f['start'], f['end']))
    flash('Reservation confirmed.'); return redirect('/my')

@app.route('/my')
def my():
    if not session.get('cid'): return redirect('/login')
    rows = q("""SELECT r.res_id, CONCAT(c.brand,' ',c.model) AS car, c.plate_id, r.start_date, r.end_date, r.status,
                IFNULL((SELECT SUM(amount) FROM payment p WHERE p.res_id=r.res_id),0) AS paid
                FROM reservation r JOIN car c USING(plate_id) WHERE r.customer_id=%s ORDER BY r.start_date DESC""", (session['cid'],))
    return page("<h2>My reservations</h2>{{tbl(rows)}}<form class=f method=post action=/cancel><input name=res_id placeholder='Reservation id'><button>Cancel</button></form>", rows=rows)

@app.route('/cancel', methods=['POST'])
def cancel():
    x("UPDATE reservation SET status='cancelled' WHERE res_id=%s AND customer_id=%s AND status='reserved'",
      (request.form['res_id'], session.get('cid'))); return redirect('/my')

# ---------- Admin / employee side ----------
@app.route('/admin')
def admin():
    cars = q("SELECT c.*, o.city FROM car c JOIN office o USING(office_id) ORDER BY plate_id")
    res = q("""SELECT r.res_id, cu.name AS customer, r.plate_id, r.start_date, r.end_date, r.status,
               ROUND(c.daily_rate*GREATEST(1,DATEDIFF(r.end_date,r.start_date)),2) AS total,
               IFNULL((SELECT SUM(amount) FROM payment p WHERE p.res_id=r.res_id),0) AS paid
               FROM reservation r JOIN customer cu USING(customer_id) JOIN car c USING(plate_id) ORDER BY r.res_id DESC""")
    return page("""<h2>Register new car</h2><form class=f method=post action=/admin/car>
<input name=plate_id placeholder="Plate id" required><input name=brand placeholder=Brand required><input name=model placeholder=Model required>
<input name=year type=number placeholder=Year required><input name=color placeholder=Color>
<select name=transmission><option>Manual<option>Automatic</select><select name=fuel><option>Petrol<option>Diesel<option>Electric<option>Hybrid</select>
<input name=seats type=number placeholder=Seats required><input name=daily_rate type=number step=0.01 placeholder="Rate/day" required>
<select name=office_id>{% for o in offices %}<option value={{o.office_id}}>{{o.name}}{% endfor %}</select><button>Add car</button></form>
<h2>Cars & status</h2><div class=s><table><tr><th>Plate<th>Car<th>Office<th>Status<th>Update</tr>
{% for c in cars %}<tr><td>{{c.plate_id}}<td>{{c.brand}} {{c.model}} {{c.year}}<td>{{c.city}}<td>{{c.status}}
<td><form method=post action=/admin/status style="display:flex;gap:3px"><input type=hidden name=plate_id value={{c.plate_id}}>
<select name=status><option>active<option>out_of_service<option>rented</select><button>Set</button></form></tr>{% endfor %}</table></div>
<h2>Reservations (pick up / return / payment)</h2><div class=s><table><tr><th>#<th>Customer<th>Plate<th>From<th>To<th>Status<th>Total<th>Paid<th>Actions</tr>
{% for r in res %}<tr><td>{{r.res_id}}<td>{{r.customer}}<td>{{r.plate_id}}<td>{{r.start_date}}<td>{{r.end_date}}<td>{{r.status}}<td>{{r.total}}<td>{{r.paid}}<td>
{% if r.status=='reserved' %}<a href=/admin/res/{{r.res_id}}/pickup>Pick up</a>{% elif r.status=='picked_up' %}<a href=/admin/res/{{r.res_id}}/return>Return</a>{% endif %}
{% if r.status in ('picked_up','returned') and r.paid < r.total %}<form method=post action=/admin/pay/{{r.res_id}} style="display:inline">
<select name=method><option>Cash<option>Card<option>Online</select><button>Pay {{r.total-r.paid}}</button></form>{% endif %}</tr>{% endfor %}</table></div>""",
        cars=cars, res=res, offices=q("SELECT * FROM office"))

@app.route('/admin/car', methods=['POST'])
def add_car():
    f = request.form
    try:
        x("INSERT INTO car VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,'active',%s)", (f['plate_id'], f['brand'], f['model'], f['year'], f['color'],
          f['transmission'], f['fuel'], f['seats'], f['daily_rate'], f['office_id'])); flash('Car registered.')
    except IntegrityError: flash('Plate id already exists.')
    return redirect('/admin')

@app.route('/admin/status', methods=['POST'])
def car_status():
    x("UPDATE car SET status=%s WHERE plate_id=%s", (request.form['status'], request.form['plate_id'])); return redirect('/admin')

@app.route('/admin/res/<int:i>/<act>')
def res_action(i, act):
    r = q("SELECT plate_id FROM reservation WHERE res_id=%s", (i,))[0]; today = date.today().isoformat()
    if act == 'pickup':
        x("UPDATE reservation SET status='picked_up', picked_up_on=%s WHERE res_id=%s", (today, i))
        x("UPDATE car SET status='rented' WHERE plate_id=%s", (r['plate_id'],))
    elif act == 'return':
        x("UPDATE reservation SET status='returned', returned_on=%s WHERE res_id=%s", (today, i))
        x("UPDATE car SET status='active' WHERE plate_id=%s", (r['plate_id'],))
    return redirect('/admin')

@app.route('/admin/pay/<int:i>', methods=['POST'])
def pay(i):
    t = q("""SELECT c.daily_rate*GREATEST(1,DATEDIFF(r.end_date,r.start_date)) AS total,
             IFNULL((SELECT SUM(amount) FROM payment WHERE res_id=r.res_id),0) AS paid
             FROM reservation r JOIN car c USING(plate_id) WHERE r.res_id=%s""", (i,))[0]
    x("INSERT INTO payment(res_id,amount,method,pay_date) VALUES(%s,%s,%s,%s)",
      (i, t['total'] - t['paid'], request.form['method'], date.today().isoformat())); flash('Payment recorded.')
    return redirect('/admin')

# ---------- Reports ----------
@app.route('/reports')
def reports():
    a, r, rows = request.args, request.args.get('r'), None
    if r == '1':  # all reservations in a period with car + customer info
        rows = q("""SELECT r.res_id, r.start_date, r.end_date, r.status, cu.customer_id, cu.name, cu.email, cu.phone, cu.license_no,
                    c.plate_id, c.brand, c.model, c.year, c.color, c.daily_rate FROM reservation r
                    JOIN customer cu USING(customer_id) JOIN car c USING(plate_id)
                    WHERE r.start_date<=%s AND r.end_date>=%s ORDER BY r.start_date""", (a['end'], a['start']))
    elif r == '2':  # status of all cars on a day
        rows = q("""SELECT c.plate_id, CONCAT(c.brand,' ',c.model) AS car, o.city AS office,
                    CASE WHEN c.status='out_of_service' THEN 'out_of_service'
                         WHEN EXISTS(SELECT 1 FROM reservation r WHERE r.plate_id=c.plate_id AND r.status!='cancelled'
                              AND %s BETWEEN r.start_date AND r.end_date) THEN 'rented/reserved' ELSE 'available' END AS status_on_day
                    FROM car c JOIN office o USING(office_id)""", (a['day'],))
    elif r == '3':  # all reservations of a customer
        rows = q("""SELECT cu.customer_id, cu.name, cu.email, cu.phone, cu.license_no, r.res_id, c.model, c.plate_id,
                    r.start_date, r.end_date, r.status FROM customer cu JOIN reservation r USING(customer_id)
                    JOIN car c USING(plate_id) WHERE cu.customer_id=%s ORDER BY r.start_date""", (a['customer_id'],))
    elif r == '4':  # daily payments in a period
        rows = q("""SELECT pay_date, COUNT(*) AS num_payments, SUM(amount) AS total FROM payment
                    WHERE pay_date BETWEEN %s AND %s GROUP BY pay_date ORDER BY pay_date""", (a['start'], a['end']))
    return page("""<h2>Reports</h2>
<form class=f><input type=hidden name=r value=1><b>1. Reservations in period</b> <input type=date name=start required><input type=date name=end required><button>Run</button></form>
<form class=f><input type=hidden name=r value=2><b>2. Car status on day</b> <input type=date name=day required><button>Run</button></form>
<form class=f><input type=hidden name=r value=3><b>3. Customer reservations</b> <select name=customer_id>{% for c in custs %}<option value={{c.customer_id}}>{{c.name}}{% endfor %}</select><button>Run</button></form>
<form class=f><input type=hidden name=r value=4><b>4. Daily payments</b> <input type=date name=start required><input type=date name=end required><button>Run</button></form>
{% if rows is not none %}{{tbl(rows)}}{% endif %}""", rows=rows, custs=q("SELECT * FROM customer"))

if __name__ == '__main__':
    app.run(debug=True)
