# Use an official Python runtime as a parent image
FROM python:3.12-slim
# Set the working directory inside the container
WORKDIR /app
# Make log lines appear immediately in docker logs
ENV PYTHONUNBUFFERED=1
# Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Copy the rest of the application’s code
COPY ./src .
# Embed the source revision in the image for /version and the page footer
ARG GIT_SHA=unknown
ENV GIT_SHA=$GIT_SHA
# Expose the port the app runs on
EXPOSE 5000
# Define the command to run your app
CMD ["python", "app.py"]