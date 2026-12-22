from hashlib import scrypt
import os

def hash(password):
	salt = os.urandom(16)
	pwhash = scrypt(
		password.encode("utf-8"),
		salt=salt,
		n=16384,
		r=8,
		p=1
	)

	return (salt, pwhash)

def validate(password, pwhashed):
	salt = pwhashed[0]
	pwhash = scrypt(
		password.encode("utf-8"),
		salt=salt,
		n=16384,
		r=8,
		p=1
	)
	if pwhashed[1] == pwhash:
		return True
	else:
		return False




