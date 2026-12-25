from wsgiref.simple_server import make_server
import sys
from parser import parsefle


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
		return (page.replace("{titlesign}", "Course List"), "200 OK")
	elif path[-1] in ["python.html"]: #to be replaced with actual courses.
		name = path[-1].replace(".html","")
		page = getpage(f"{name}.xml", [])
		return (page.replace("{titlesign}",name.capitalize()), "200 OK")
	else:
		return (f"Course '{path[-1]}' not found.", "404 Not Found")

def server(environ, start_response):
	path_info = environ['PATH_INFO']
	path = path_info.split("/")
	request_method = environ['REQUEST_METHOD']
	while "" in path:
		path.remove("")

	CT = "text/html"

	if request_method == "GET":
		if path == [] or path[0] == "home":
			response_body = homepage().encode("utf-8")
			status = "200 OK"
		elif path[0] == "course":
			response_body, status = course(path)
			response_body = response_body.encode("utf-8")
		elif path[-1].endswith(".css"):
			response_body = getcss(path[-1]).encode("utf-8")
			CT = "text/css"
			status = "200 OK"
		elif path[-1].endswith(".svg"):
			response_body = getcss(path[-1]).encode("utf-8")
			CT = "image/svg+xml"
			status = "200 OK"

	headers = [('Content-type', CT)]
	start_response(status, headers)
	return [response_body]

print("Starting server...")
httpd = make_server('', port, server)
print(f"Serving on port {port}...")
httpd.serve_forever()
