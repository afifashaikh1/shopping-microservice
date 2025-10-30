from flask import Flask, request, redirect, url_for

app = Flask(__name__)

# In-memory "database"
users = {}
products = [
    {"id": 1, "name": "T-shirt", "price": 500},
    {"id": 2, "name": "Shoes", "price": 1200},
    {"id": 3, "name": "Bag", "price": 800},
]
cart = {}

# ---------------- HTML TEMPLATE ----------------
def page_template(title, body):
    return f"""
    <html>
    <head>
        <title>{title}</title>
        <style>
            body {{
                background: linear-gradient(to right, #ffb3ba, #bae1ff);
                font-family: 'Poppins', sans-serif;
                text-align: center;
                margin-top: 80px;
            }}
            .container {{
                background-color: white;
                width: 400px;
                margin: auto;
                padding: 20px;
                border-radius: 20px;
                box-shadow: 0 0 15px rgba(0,0,0,0.1);
            }}
            input {{
                width: 80%;
                padding: 10px;
                margin: 10px;
                border-radius: 10px;
                border: 1px solid #ccc;
            }}
            button {{
                background-color: #007bff;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 10px;
                cursor: pointer;
            }}
            button:hover {{
                background-color: #0056b3;
            }}
            a {{
                color: #007bff;
                text-decoration: none;
            }}
        </style>
    </head>
    <body>
        <div class='container'>
            {body}
        </div>
    </body>
    </html>
    """

# ---------------- Routes ----------------

@app.route('/')
def home():
    return page_template("Welcome", """
        <h2>Welcome to Shopping App</h2>
        <a href='/signup'>Signup</a> | <a href='/login'>Login</a>
    """)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:
            return page_template("Signup Error", "<h3>Please fill all fields!</h3><a href='/signup'>Try Again</a>")

        if username in users:
            return page_template("Signup Failed", "<h3>User already exists!</h3><a href='/signup'>Try Again</a>")
        
        users[username] = {"password": password}
        return page_template("Signup Success", f"<h3>Signup successful for {username}!</h3><a href='/login'>Go to Login</a>")

    return page_template("Signup", """
        <h2>Signup</h2>
        <form method='POST'>
            <input type='text' name='username' placeholder='Username' required><br>
            <input type='password' name='password' placeholder='Password' required><br>
            <button type='submit'>Signup</button>
        </form>
        <p>Already have an account? <a href='/login'>Login</a></p>
    """)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:
            return page_template("Login Error", "<h3>Please fill all fields!</h3><a href='/login'>Try Again</a>")

        if username not in users or users[username]["password"] != password:
            return page_template("Login Failed", "<h3>Invalid credentials!</h3><a href='/login'>Try Again</a>")
        
        # ✅ FIX: add username in redirect safely
        return redirect(url_for('products_page', username=username))

    return page_template("Login", """
        <h2>Login</h2>
        <form method='POST'>
            <input type='text' name='username' placeholder='Username' required><br>
            <input type='password' name='password' placeholder='Password' required><br>
            <button type='submit'>Login</button>
        </form>
        <p>Don't have an account? <a href='/signup'>Signup</a></p>
    """)

@app.route('/products')
def products_page():
    username = request.args.get("username")
    if not username or username not in users:
        return redirect('/login')

    items = ""
    for p in products:
        items += f"""
        <div>
            <p><b>{p['name']}</b> - ₹{p['price']}
            <a href='/add_to_cart?username={username}&id={p["id"]}'>
                <button>Add to Cart</button>
            </a></p>
        </div>
        <hr>
        """
    return page_template("Products", f"""
        <h2>Welcome, {username}</h2>
        <h3>Available Products</h3>
        {items}
        <a href='/cart?username={username}'>🛒 View Cart</a>
    """)

@app.route('/add_to_cart')
def add_to_cart():
    username = request.args.get("username")
    product_id = request.args.get("id")

    if not username or username not in users:
        return redirect('/login')

    if not product_id or not product_id.isdigit():
        return page_template("Error", "<h3>Invalid product ID!</h3>")

    product_id = int(product_id)
    product = next((p for p in products if p["id"] == product_id), None)
    if not product:
        return page_template("Error", "<h3>Product not found!</h3>")

    cart.setdefault(username, []).append(product)
    return redirect(url_for('products_page', username=username))

@app.route('/cart')
def cart_page():
    username = request.args.get("username")
    if not username or username not in users:
        return redirect('/login')

    user_cart = cart.get(username, [])
    if not user_cart:
        return page_template("Cart", f"<h2>{username}'s Cart is empty!</h2><a href='/products?username={username}'>Go Shopping</a>")

    items = "".join([f"<li>{p['name']} - ₹{p['price']}</li>" for p in user_cart])
    return page_template("Cart", f"""
        <h2>{username}'s Cart</h2>
        <ul>{items}</ul>
        <a href='/products?username={username}'>⬅ Back to Products</a>
    """)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
