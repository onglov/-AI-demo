import os
import uvicorn
import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from openai import OpenAI

# ================= 配置区域 =================
DASHSCOPE_API_KEY = "sk-8ca44078d9754a3fabf5e6e75823a310"
# ===========================================

app = FastAPI()

# 允许跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

class ChatRequest(BaseModel):
    message: str          # 当前用户输入
    history: list = []    # 历史对话记录 (核心：多轮对话的关键)
    enable_thinking: bool = False
    enable_search: bool = False

def generate_stream(request: ChatRequest):
    client = OpenAI(
        api_key=DASHSCOPE_API_KEY,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    # ================= 多轮对话核心逻辑 =================
    # 1. 提取历史记录 (由前端维护并发送过来)
    # 2. 拼接当前用户的新消息
    # 这就实现了你示例代码中的 messages.append 效果
    messages = request.history + [{'role': 'user', 'content': request.message}]
    # ===================================================

    extra_body = {}
    if request.enable_thinking: extra_body["enable_thinking"] = True
    if request.enable_search: extra_body["enable_search"] = True

    try:
        completion = client.chat.completions.create(
            model="qwen-plus",  # 或 qwen-max
            messages=messages,
            stream=True,
            extra_body=extra_body,
            stream_options={"include_usage": True}
        )

        for chunk in completion:
            if not chunk.choices: continue
            delta = chunk.choices[0].delta

            # 1. 处理思考过程
            if hasattr(delta, "reasoning_content") and delta.reasoning_content:
                data = json.dumps({
                    "type": "reasoning",
                    "content": delta.reasoning_content
                }, ensure_ascii=False)
                yield data + "\n"

            # 2. 处理正式回复
            if hasattr(delta, "content") and delta.content:
                data = json.dumps({
                    "type": "answer",
                    "content": delta.content
                }, ensure_ascii=False)
                yield data + "\n"

    except Exception as e:
        yield json.dumps({"type": "error", "content": str(e)}) + "\n"

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    return StreamingResponse(generate_stream(request), media_type="text/plain")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)