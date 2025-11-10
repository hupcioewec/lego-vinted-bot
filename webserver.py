from flask import Flask
app = Flask('keepalive')

@app.route('/')
def home():
    return "lego-vinted-bot is alive"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
