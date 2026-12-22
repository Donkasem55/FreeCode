from wsgiref.simple_server import make_server
import sys
from parser import parsefle

from urllib.parse import parse_qs
import hash
import sqlite3

if sys.argv[1:] == []:
	port = 8000
else:
	port = int(sys.argv[1])

def init_db():
	with sqlite3.connect("login.db") as conn:
		cursor = conn.cursor()
		cursor.execute("""
			CREATE TABLE IF NOT EXISTS users
			( id INTEGER PRIMARY KEY AUTOINCREMENT, 
			  username TEXT UNIQUE NOT NULL,
			  salt TEXT NOT NULL,
			  password TEXT NOT NULL
			)
		""")
		conn.commit()

def register(username, salt, password):
	try:
		with sqlite3.connect("login.db") as conn:
			cursor = conn.cursor()
			cursor.execute(
				"INSERT INTO users (username, salt, password) VALUES (?, ?, ?)",
				(username, salt, password)
			)
			conn.commit()
		return True

	except sqlite3.IntegrityError:
		return False

def login(username, password):
	with sqlite3.connect("login.db") as conn:
		cursor = conn.cursor()
		cursor.execute(
			"SELECT salt, password FROM users WHERE username = ?",
			(username,)
		)
		conn.commit()

		row = cursor.fetchone()
		if row is None:
			return False

		salt, pwhash = row
		return hash.validate(password, (salt, pwhash))



def getpage(filename, path):
	html = parsefle("html/" + filename)

	return html

def getcss(filename):
	with open(f"html/{filename}") as f:
		css = f.read()
	return css

def homepage():
	page = getpage("index.xml", [])
	return page.replace("{titlesign}", "Home")

def course(path):
	if len(path) == 1:
		page = getpage("course.xml", [])
		return (page.replace("{titlesign}", "Course list"), "200 OK")

def server(environ, start_response):
	path_info = environ['PATH_INFO']
	path = path_info.split("/")
	request_method = environ['REQUEST_METHOD']
	while "" in path:
		path.remove("")

	CT = "text/html"

	status = "404 NOT FOUND"

	if request_method == "GET":
		if path == []:
			response_body = homepage().encode("utf-8")
			status = "200 OK"
		elif path[0] == "home":
			response_body = homepage().encode("utf-8")
			status = "200 OK"
		elif path[0] == "course":
			response_body, status = course(path)
			response_body = response_body.encode("utf-8")
			status = "200 OK"
		elif path[0] in ["login", "register"]:
			page = getpage(f"{path[0]}.xml", [])
			response_body = page.replace("{titlesign}", "Login").encode("utf-8")
			status = "200 OK"

		elif path[-1].endswith(".css"):
			response_body = getcss(path[-1]).encode("utf-8")
			CT = "text/css"
			status = "200 OK"
		elif path[-1].endswith(".svg"):
			response_body = getcss(path[-1]).encode("utf-8")
			CT = "image/svg+xml"
			status = "200 OK"

	elif request_method == "POST":
		if path[0] == "userLogin":
			length = int(environ.get('CONTENT_LENGTH', 0))
			body = environ['wsgi.input'].read(length).decode('utf-8')
			form = parse_qs(body)
			username = form.get('username', [''])[0]
			password = form.get('password', [''])[0]

			if login(username, password):
				response_body = f"Successfully logged into {username}.".encode("utf-8")
			else:
				response_body = "Invalid credentials.".encode("utf-8")

			status = "200 OK"

		elif path[0] == "userRegister":
			length = int(environ.get('CONTENT_LENGTH', 0))
			body = environ['wsgi.input'].read(length).decode('utf-8')
			form = parse_qs(body)
			username = form.get('username', [''])[0]
			password = form.get('password', [''])[0]
			password2 = form.get('password2', [''])[0]

			if password == password2:
				salt, pwhash = hash.hash(password)
				res = register(username, salt, pwhash)
				
				if res == True:
					response_body = f"Successfully registered account {username}.".encode("utf-8")
				else:
					response_body = "Account already exists.".encode("utf-8")
			else:
				response_body = "Passwords don't match.".encode("utf-8")

			status = "200 OK"

	headers = [('Content-type', CT)]
	start_response(status, headers)
	return [response_body]

init_db()
print("Starting server...")
httpd = make_server('', port, server)
print(f"Serving on port {port}...")
httpd.serve_forever()
