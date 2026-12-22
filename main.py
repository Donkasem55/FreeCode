from wsgiref.simple_server import make_server
import sys
from parser import parsefle

from urllib.parse import parse_qs


if sys.argv[1:] == []:
	port = 8000
else:
	port = int(sys.argv[1])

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

def login():
	page = getpage("login.xml", [])
	return page.replace("{titlesign}", "Login")

def server(environ, start_response):
	path_info = environ['PATH_INFO']
	path = path_info.split("/")
	request_method = environ['REQUEST_METHOD']
	while "" in path:
		path.remove("")

	CT = "text/html"

	if request_method == "GET":
		if path == []:
			response_body = homepage().encode("utf-8")
			status = "200 OK"
		elif path[0] == "course":
			response_body, status = course(path)
			response_body = response_body.encode("utf-8")
			status = "200 OK"
		elif path[0] == "login":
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
			print(username, password)
			response_body = username.encode("utf-8")
			status = "200 OK"

	headers = [('Content-type', CT)]
	start_response(status, headers)
	return [response_body]

print("Starting server...")
httpd = make_server('', port, server)
print(f"Serving on port {port}...")
httpd.serve_forever()
