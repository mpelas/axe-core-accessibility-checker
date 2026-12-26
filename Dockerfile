# Use the official Apify Python image
FROM apify/actor-python:3.13

# Switch to root to install system packages
USER root

# Install Chrome, ChromeDriver, and unzip
RUN apt-get update && apt-get install -y wget gnupg unzip

# Add Google Chrome repository using modern method (apt-key is deprecated)
RUN mkdir -p /etc/apt/keyrings && \
    wget -q -O /etc/apt/keyrings/google-chrome.asc https://dl-ssl.google.com/linux/linux_signing_key.pub && \
    echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.asc] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list && \
    apt-get update && apt-get install -y google-chrome-stable

# FIX: Use Chrome for Testing to fetch a compatible ChromeDriver
RUN CHROME_MAJOR_VERSION=$(google-chrome --version | awk '{print $3}' | cut -d '.' -f 1) && \
    CHROME_DRIVER_VERSION=$(wget -qO- https://googlechromelabs.github.io/chrome-for-testing/LATEST_RELEASE_$CHROME_MAJOR_VERSION) && \
    wget -O /tmp/chromedriver.zip https://edgedl.me.gvt1.com/edgedl/chrome/chrome-for-testing/$CHROME_DRIVER_VERSION/linux64/chromedriver-linux64.zip && \
    unzip /tmp/chromedriver.zip -d /usr/bin/ && \
    mv /usr/bin/chromedriver-linux64/chromedriver /usr/bin/ && \
    rm -rf /usr/bin/chromedriver-linux64 && \
    chmod +x /usr/bin/chromedriver

# Switch back to myuser
USER myuser

# Copy requirements.txt first for caching
COPY --chown=myuser:myuser requirements.txt ./

# Install Python packages
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir selenium axe-selenium-python

# Copy the rest of the source code
COPY --chown=myuser:myuser . ./

# Compile Python code for performance
RUN python3 -m compileall -q src/

# Specify how to launch the Actor
CMD ["python3", "-m", "src"]