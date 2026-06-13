from flask import Flask, Response
import random
import sys

app = Flask(__name__)

colors = {
    'reset': '\033[0m',
    'red': '\033[31m',
    'green': '\033[32m',
    'yellow': '\033[33m',
    'blue': '\033[34m',
    'magenta': '\033[35m',
    'cyan': '\033[36m'
}

@app.route('/weather/<city>')
def weather(city):
    icons = ['☀️', '⛅', '🌧️', '⛈️', '❄️']
    icon = random.choice(icons)
    temp = random.randint(-10, 40)
    
    color = colors['yellow'] if icon == '☀️' else colors['blue']
    return Response(f"{color}{icon} {temp}°C{colors['reset']}", mimetype='text/plain')

@app.route('/joke')
def joke():
    jokes_data = [
        ("What do you call fake spaghetti?", "An impasta!"),
        ("Why don't skeletons fight?", "They don't have the guts")
    ]
    setup, punch = random.choice(jokes_data)
    return Response(f"{colors['magenta']}[JOKE]{colors['reset']} {setup}\n{colors['green']}[PUNCH]{colors['reset']} {punch}", 
                   mimetype='text/plain')

@app.route('/crypto/<coin>')
def crypto(coin):
    fear = random.randint(0, 99)
    if fear < 25: mood, color, emoji = 'EXTREME FEAR', colors['red'], '🔻'
    elif fear < 45: mood, color, emoji = 'FEAR', colors['yellow'], '😟'
    elif fear < 55: mood, color, emoji = 'NEUTRAL', colors['reset'], '😐'
    elif fear < 75: mood, color, emoji = 'GREED', colors['green'], '🟢'
    else: mood, color, emoji = 'EXTREME GREED', colors['green'], '🚀'
    
    return Response(f"{emoji} {color}{mood}{colors['reset']} ({fear}%) - {coin.upper()}",
                   mimetype='text/plain')

if __name__ == '__main__':
    app.run(port=3000)
