import requests, os

# 1. 从环境变量中读取 API Key
api_key = os.environ["DEEPSEEK_API_KEY"]

# 2. 定义基础请求地址
base_url = "https://api.deepseek.com" 

# 3. 构造请求头
h = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

# 4. 定义调用大模型的函数
def getLlm(question, prompt):
    # 5. 构建请求体参数
    datas = {
        "model": "deepseek-flash",
        "thinking": {"type": "disabled"},
        "temperature": 0.2,
        "max_tokens": 1024,
        "stream": False,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": question}
        ]
    }
    
    # 6. 发送 POST 请求
    response = requests.post(base_url + "/chat/completions", headers=h, json=datas, timeout=30)
    
    # 7. 检查请求状态码并处理异常
    if response.status_code != 200:
        print(f"请求失败，状态码: {response.status_code}，错误信息: {response.text}")
        return "请求出错了"
        
    # 8. 解析并返回 AI 的回答内容
    return response.json()['choices'][0]['message']['content']