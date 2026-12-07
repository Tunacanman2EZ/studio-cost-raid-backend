FROM python:3.12-slim
# explanation: use the official Python 3.12 image with a small Linux system

WORKDIR /app
# explanation: inside the container, use /app as the current working folder for everything next

COPY requirements.txt .
# explanation: copy my requirements.txt file from my computer into the /app folder in the container

RUN pip install --no-cache-dir -r requirements.txt
# explanation: install all Python packages listed in requirements.txt inside the image

COPY . .
# explanation: copy everything from my project folder on my machine into /app inside the container

ENV PORT=8000
# explanation: set a default PORT (8000) that the app will listen on, but allow overriding from outside

CMD gunicorn -b 0.0.0.0:$PORT "studio_cost_raid:create_app()"
# explanation: run gunicorn, binding to all interfaces on $PORT and calling create_app() factory from studio_cost_raid to get the WSGI app