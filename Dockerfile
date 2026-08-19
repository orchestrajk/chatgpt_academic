FROM python:3.11

RUN echo '[global]' > /etc/pip.conf && \
    echo 'index-url = https://mirrors.aliyun.com/pypi/simple/' >> /etc/pip.conf && \
    echo 'trusted-host = mirrors.aliyun.com' >> /etc/pip.conf

COPY requirements.txt /gpt/requirements.txt
RUN pip3 install --no-cache-dir -r /gpt/requirements.txt

COPY . /gpt
WORKDIR /gpt

# 不要以root身份运行网页服务
RUN useradd --create-home --uid 10001 gptuser && chown -R gptuser:gptuser /gpt
USER gptuser

CMD ["python3", "main.py"]
